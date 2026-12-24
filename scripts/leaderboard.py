"""Pure aggregation of validated records. Source attribution never affects selection."""

from collections import defaultdict
from math import isfinite

SNAPSHOT_FIELDS = ("project_id", "platform_id", "guest_isa", "suite_id",
                   "suite_version", "project_version")
DIMENSIONS = ("compatibility", "performance", "stability")


def case_id(row):
    return row.get("workload_id") or row.get("case_id")


def snapshot_key(row):
    return tuple(row.get(field) for field in SNAPSHOT_FIELDS)


def result_key(row):
    if case_id(row):
        return (*snapshot_key(row), case_id(row))
    return (*snapshot_key(row), row["software"], row["software_version"], row["test_type"])


def current_results(rows):
    """A later merge must reference the previous record, regardless of test date."""
    replaced = {r.get("supersedes") for r in rows}
    return [r for r in rows if r["id"] not in replaced]


def has_measurement(row, workload):
    if row["test_type"] != "performance":
        return row["outcome"] in ("pass", "partial", "fail")
    if row["outcome"] not in ("pass", "partial"):
        return False
    metrics = row.get("metrics", {})
    for key in workload["required_metrics"]:
        value = metrics.get(key)
        if type(value) not in (int, float) or not isfinite(value):
            return False
    return True


def snapshots(rows, suites):
    groups = defaultdict(dict)
    for row in rows:
        if case_id(row):
            groups[snapshot_key(row)][case_id(row)] = row

    summaries = []
    for key, runs in sorted(groups.items()):
        info = dict(zip(SNAPSHOT_FIELDS, key))
        suite = suites[info["suite_id"], info["suite_version"]]
        counts = {d: dict(planned=0, measured=0, passed=0) for d in DIMENSIONS}
        missing = []
        for workload in suite["workloads"]:
            row = runs.get(workload["id"])
            if not row:
                missing.append(workload["id"])
            dimension = workload["test_type"]
            if dimension not in counts:
                continue
            count = counts[dimension]
            count["planned"] += 1
            if row and has_measurement(row, workload):
                count["measured"] += 1
                count["passed"] += int(row["outcome"] == "pass")
        summaries.append(dict(info, layer=suite["layer"], counts=counts, missing=missing))
    return summaries


def performance_ranks(rows, suites):
    """Competition ranks for complete measurements, one comparison per metric."""
    groups = defaultdict(list)
    for row in rows:
        if row["test_type"] != "performance" or not case_id(row):
            continue
        suite = suites[row["suite_id"], row["suite_version"]]
        if suite["layer"] != "shared":
            continue
        workload = next(w for w in suite["workloads"] if w["id"] == case_id(row))
        if not has_measurement(row, workload):
            continue
        group = tuple(row[k] for k in (
            "platform_id", "guest_isa", "suite_id", "suite_version", "environment_id",
            "software", "software_version", "run_mode", "input_sha256"))
        for metric, spec in workload["required_metrics"].items():
            groups[group, case_id(row), metric, spec["direction"]].append(row)

    ranks = {}
    for (_, _, metric, direction), entries in groups.items():
        if len({r["project_id"] for r in entries}) < 2:
            continue
        entries.sort(key=lambda r: r["metrics"][metric], reverse=direction == "higher")
        previous = None
        for position, row in enumerate(entries, 1):
            value = row["metrics"][metric]
            if value != previous:
                rank = position
            ranks.setdefault(row["id"], {})[metric] = (rank, len(entries))
            previous = value
    return ranks
