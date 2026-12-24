#!/usr/bin/env python3
"""Run an administrator-installed profile on a dedicated, resettable K3 runner."""

import hashlib
import json
import os
import platform
import re
import subprocess
import time
from pathlib import Path

if __package__:
    from .validate_data import load_yaml, yaml_documents
else:
    from validate_data import load_yaml, yaml_documents

ROOT = Path(__file__).resolve().parents[1]
CONFIG = Path("/etc/spacemit/k3.json")


def digest(path):
    with path.open("rb") as stream:
        return hashlib.file_digest(stream, "sha256").hexdigest()


def lookup(directory, **fields):
    for path in yaml_documents(ROOT / "data" / directory):
        doc = load_yaml(path)
        if all(doc[k] == v for k, v in fields.items()):
            return doc
    raise ValueError(f"Unknown {directory} record {fields}")


def check_profile(profile, environment):
    if environment["platform_id"] != "k3" or not all(
        environment.get(k) for k in ("board_revision", "gpu", "gpu_driver")
    ):
        raise ValueError("Expected a complete K3 environment")
    project = lookup("projects", id=profile["project_id"])
    suite = lookup("suites", id=profile["suite_id"], version=profile["suite_version"],
                   status="active")
    guest = profile["guest_isa"]
    if (guest not in project["guest_isa"] or suite["guest_isa"] not in (guest, "multi")
            or suite.get("project_id", project["id"]) != project["id"]):
        raise ValueError("Incompatible project, suite or guest")
    workload = next(w for w in suite["workloads"] if w["id"] == profile["workload_id"])
    if not re.fullmatch("[a-f0-9]{40}", profile["project_version"]):
        raise ValueError("Pin the exact tested commit")
    for field in ("repeat_count", "warmup_count", "input_sha256", "software",
                  "software_version", "aggregation"):
        if field in workload and workload[field] != profile.get(field):
            raise ValueError(f"Profile differs from manifest for {field}")
    for key in ("software", "software_version", "input", "assets", "reset", "translated"):
        if not profile.get(key):
            raise ValueError(f"Missing profile field {key}")
    for key in ("translated", "native"):
        if profile.get(key) and profile[key][0] not in profile["assets"]:
            raise ValueError(f"Pin the {key} adapter in assets")
    if profile["repeat_count"] < 1 or profile["warmup_count"] < 0:
        raise ValueError("Invalid profile counts")
    if workload.get("native_required") and not profile.get("native"):
        raise ValueError("Missing native command")
    if workload["test_type"] == "performance":
        for key in ("governor", "max_start_millicelsius", "aggregation", "run_mode"):
            if not profile.get(key):
                raise ValueError(f"Missing performance setting {key}")
    return workload


def telemetry():
    def read(pattern):
        return {str(p): p.read_text().strip() for p in Path("/sys").glob(pattern)}
    return dict(temperature=read("class/thermal/thermal_zone*/temp"),
                frequency=read("devices/system/cpu/cpufreq/policy*/scaling_cur_freq"),
                governor=read("devices/system/cpu/cpufreq/policy*/scaling_governor"),
                load=os.getloadavg())


def sample(profile, name, command, output, performance=False):
    if not isinstance(command, list) or not Path(command[0]).is_absolute():
        raise ValueError("Commands must be argument lists with absolute program paths")
    folder = output / name
    folder.mkdir()
    before = telemetry()
    info = dict(command=command, before=before)
    start = time.monotonic()
    try:
        if performance and (
            set(before["governor"].values()) != {profile["governor"]}
            or not before["frequency"] or not before["temperature"]
            or max(map(int, before["temperature"].values())) > profile["max_start_millicelsius"]
        ):
            raise RuntimeError("Check CPU governor, frequency sensors and board temperature")
        with (folder / "stdout").open("wb") as stdout, (folder / "stderr").open("wb") as stderr:
            result = subprocess.run(command, cwd=folder, stdout=stdout, stderr=stderr,
                                    timeout=profile["timeout_s"], env={"PATH": "/usr/bin:/bin"})
        info["exit_code"] = result.returncode
        result.check_returncode()
        if performance:
            metrics = json.loads((folder / "metrics.json").read_text())
            if not isinstance(metrics, dict) or not metrics:
                raise ValueError("Benchmark adapter must produce metrics.json")
    except Exception as error:
        info["error"] = str(error)
        raise
    finally:
        info.update(elapsed_s=time.monotonic() - start, after=telemetry())
        (folder / "sample.json").write_text(json.dumps(info, indent=2))


def collect(profile, environment, metadata, output):
    workload = check_profile(profile, environment)
    output.mkdir()
    try:
        (output / "run.json").write_text(json.dumps(
            dict(metadata, profile=profile, environment=environment, workload=workload,
                 kernel=platform.release()), indent=2))
        sample(profile, "reset", profile["reset"], output)
        if digest(Path(profile["input"])) != profile["input_sha256"]:
            raise ValueError("Input checksum mismatch")
        for path, checksum in profile["assets"].items():
            if digest(Path(path)) != checksum:
                raise ValueError(f"Asset checksum mismatch: {path}")
        performance = workload["test_type"] == "performance"
        for phase in ("warmup", "repeat"):
            for index in range(profile[phase + "_count"]):
                for mode in ("translated", "native"):
                    if mode == "translated" or profile.get(mode):
                        sample(profile, f"{phase}-{index + 1}-{mode}", profile[mode],
                               output, performance)
    finally:
        files = sorted(p for p in output.rglob("*") if p.is_file())
        (output / "SHA256SUMS").write_text("".join(
            f"{digest(p)}  {p.relative_to(output)}\n" for p in files))


def main():
    model = Path("/proc/device-tree/model").read_text().strip("\0")
    if platform.machine() != "riscv64" or "k3" not in model.lower():
        raise SystemExit("A physical K3 runner is required")
    config = json.loads(CONFIG.read_text())
    profile = config["profiles"][os.environ["PROFILE"]]
    environment = lookup("environments", id=config["environment_id"])
    request = os.environ["REQUEST_URL"]
    if not re.fullmatch(r"https://github.com/[\w.-]+/[\w.-]+/(issues|pull)/\d+", request):
        raise SystemExit("A GitHub issue or PR link is required")
    metadata = {k: os.environ[k] for k in ("GITHUB_SHA", "GITHUB_RUN_ID", "GITHUB_JOB",
                                            "GITHUB_RUN_ATTEMPT", "RUNNER_NAME")}
    metadata.update(request=request, model=model, started_at=time.time())
    collect(profile, environment, metadata, ROOT / "k3-evidence")


if __name__ == "__main__":
    main()
