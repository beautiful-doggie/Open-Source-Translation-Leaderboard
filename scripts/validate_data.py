#!/usr/bin/env python3
"""Validate leaderboard YAML data against its JSON Schemas."""

from __future__ import annotations

import argparse
from collections import defaultdict
import json
import sys
from pathlib import Path
from typing import Any

import yaml
from jsonschema import Draft202012Validator


if __package__:
    from .leaderboard import case_id, current_results, result_key
else:
    from leaderboard import case_id, current_results, result_key


SCHEMA_DIRECTORIES = {
    "projects": "project.schema.json",
    "platforms": "platform.schema.json",
    "environments": "environment.schema.json",
    "suites": "suite.schema.json",
    "results": "result.schema.json",
}


def load_yaml(path: Path) -> Any:
    with path.open(encoding="utf-8") as stream:
        return yaml.safe_load(stream)


def load_schema(root: Path, schema_name: str) -> dict[str, Any]:
    with (root / "schemas" / schema_name).open(encoding="utf-8") as stream:
        return json.load(stream)


def format_validation_error(path: Path, error: Any) -> str:
    location = ".".join(str(part) for part in error.absolute_path)
    prefix = f"{path}: {location}: " if location else f"{path}: "
    return f"{prefix}{error.message}"


def yaml_documents(directory: Path) -> list[Path]:
    return sorted(
        path
        for path in directory.glob("*.yaml")
        if not path.name.startswith("_")
    )


def validate_repository(root: Path) -> list[str]:
    root = root.resolve()
    errors = []
    records = {key: {} for key in SCHEMA_DIRECTORIES}
    paths = {}
    for directory, schema_name in SCHEMA_DIRECTORIES.items():
        validator = Draft202012Validator(load_schema(root, schema_name))
        for path in yaml_documents(root / "data" / directory):
            try:
                doc = load_yaml(path)
            except (OSError, yaml.YAMLError) as error:
                errors.append(f"{path}: unable to parse YAML: {error}")
                continue
            if not isinstance(doc, dict):
                errors.append(f"{path}: YAML document must be a mapping")
                continue
            invalid = list(validator.iter_errors(doc))
            if invalid:
                errors.extend(format_validation_error(path, e) for e in invalid)
                continue
            key = (doc["id"], doc["version"]) if directory == "suites" else doc["id"]
            if key in records[directory]:
                errors.append(f"{path}: duplicate id '{key}'")
            records[directory][key] = doc
            paths[directory, key] = path

    projects, platforms = records["projects"], records["platforms"]
    environments, suites, results = records["environments"], records["suites"], records["results"]
    for key, env in environments.items():
        if env["platform_id"] not in platforms:
            errors.append(f"{paths['environments', key]}: unknown platform '{env['platform_id']}'")

    for key, suite in suites.items():
        path = paths["suites", key]
        if suite["layer"] == "project" and suite["project_id"] not in projects:
            errors.append(f"{path}: unknown project '{suite['project_id']}'")
        ids = [w["id"] for w in suite["workloads"]]
        for workload in suite["workloads"]:
            rank_metric = workload.get("rank_metric")
            if rank_metric and rank_metric not in workload.get("required_metrics", {}):
                errors.append(f"{paths['suites', key]}: workload {workload['id']} rank_metric is not required")
        if len(set(ids)) != len(ids):
            errors.append(f"{path}: duplicate workload id")

    groups = defaultdict(list)
    for key, row in results.items():
        path = paths["results", key]
        groups[result_key(row)].append(row)
        project = projects.get(row["project_id"])
        if not project:
            errors.append(f"{path}: unknown project '{row['project_id']}'")
        elif row["guest_isa"] not in project["guest_isa"]:
            errors.append(f"{path}: project does not support guest_isa")
        if row["platform_id"] not in platforms:
            errors.append(f"{path}: unknown platform '{row['platform_id']}'")
        env = environments.get(row["environment_id"])
        if not env:
            errors.append(f"{path}: unknown environment '{row['environment_id']}'")
        elif row["platform_id"] != env["platform_id"]:
            errors.append(f"{path}: environment platform mismatch")
        if case_id(row):
            suite = suites.get((row["suite_id"], row["suite_version"]))
            if not suite or suite["status"] == "draft":
                errors.append(f"{path}: unknown or draft suite_id / suite_version")
            else:
                errors.extend(f"{path}: {message}" for message in suite_errors(row, suite))

    for group in groups.values():
        # Exactly one linear chain per case. Reject forks, loops and cross-snapshot edits.
        remaining = {row["id"]: row for row in group}
        heads = current_results(group)
        if len(heads) == 1:
            record = heads[0]
            while record and record["id"] in remaining:
                del remaining[record["id"]]
                if "supersedes" not in record:
                    break
                record = remaining.get(record["supersedes"])
            if record and "supersedes" not in record and not remaining:
                continue
        errors.append(f"{paths['results', group[0]['id']]}: expected one supersedes chain "
                      f"within this snapshot and case: {[row['id'] for row in group]}")
    return errors


def suite_errors(row, suite):
    if suite["layer"] == "project" and suite["project_id"] != row["project_id"]:
        yield "suite belongs to a different project"
    if suite["guest_isa"] not in ("multi", row["guest_isa"]):
        yield "suite guest_isa mismatch"
    workload = next((w for w in suite["workloads"] if w["id"] == case_id(row)), None)
    if not workload:
        yield "unknown workload_id / case_id"
        return
    if "case_id" in row and row["test_type"] != "compatibility":
        yield "case_id is only for compatibility"
    for field in ("test_type", "software", "software_version"):
        if field in workload and row[field] != workload[field]:
            yield f"workload {field} mismatch"
    if row["outcome"] in ("blocked", "untested"):
        return
    if "input_sha256" in workload and row.get("input_sha256") != workload["input_sha256"]:
        yield "workload input_sha256 mismatch"
    if row["outcome"] in ("pass", "partial"):
        for field in ("repeat_count", "warmup_count", "aggregation"):
            if field in workload and row.get(field) != workload[field]:
                yield f"workload {field} mismatch"
        if suite["layer"] == "shared" and row["test_type"] == "performance":
            if not row.get("run_mode"):
                yield "shared performance requires run_mode"
            if workload.get("native_required"):
                for spec in workload["required_metrics"].values():
                    if type(row.get("metrics", {}).get(spec.get("native_key"))) not in (int, float):
                        yield "required native baseline missing"


def main() -> int:
    parser = argparse.ArgumentParser(
        description="Validate leaderboard YAML data against JSON Schemas."
    )
    parser.add_argument(
        "root",
        nargs="?",
        type=Path,
        default=Path(__file__).resolve().parents[1],
        help="Repository root (defaults to the current repository)",
    )
    arguments = parser.parse_args()

    errors = validate_repository(arguments.root)
    if errors:
        for error in errors:
            print(error, file=sys.stderr)
        return 1

    print("All leaderboard data files are valid.")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
