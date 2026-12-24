#!/usr/bin/env python3
"""Build the static GitHub Pages leaderboard from repository YAML data."""

from __future__ import annotations

import argparse
import html
import shutil
from pathlib import Path
from typing import Any

import yaml

if __package__:
    from .leaderboard import case_id, current_results, performance_ranks, snapshots
else:
    from leaderboard import case_id, current_results, performance_ranks, snapshots


METRIC_LABELS = {
    "translated_iter_per_s": "CoreMark",
    "translated_ms": "Embench-IoT",
    "common9_index": "Common9",
    "binary10_index": "Binary10",
    "system12_index": "System12",
}

OUTCOME_LABELS = {
    "pass": "Pass",
    "partial": "Partial",
    "fail": "Fail",
    "blocked": "Blocked",
    "untested": "Untested",
}

EVIDENCE_LABELS = {
    "log": "Log",
    "results": "Results",
    "screenshot": "Screenshot",
    "artifact": "Artifact",
    "upstream-link": "Upstream link",
}

RESULT_SOURCE_LABELS = {
    "upstream-repository": ("Upstream repository", "source-upstream-repository"),
    "contributor": ("Contributor", "source-contributor"),
}


def load_documents(directory: Path) -> list[dict[str, Any]]:
    documents = []
    if not directory.exists():
        return documents
    for path in sorted(directory.glob("*.yaml")):
        if path.name.startswith("_"):
            continue
        with path.open(encoding="utf-8") as stream:
            document = yaml.safe_load(stream)
        if isinstance(document, dict):
            documents.append(document)
    return documents


def esc(value: Any) -> str:
    return html.escape(str(value), quote=True)


def format_number(value: Any) -> str:
    if isinstance(value, float):
        return f"{value:,}"
    if isinstance(value, int):
        return f"{value:,}"
    return esc(value)


def result_source_label(result_source: str) -> tuple[str, str]:
    return RESULT_SOURCE_LABELS.get(
        result_source,
        (result_source or "Unknown", "source-unknown"),
    )


def supporting_data_items(result, workload, ranks):
    metrics = result.get("metrics", {})
    specs = workload.get("required_metrics", {})
    items = []
    for key, spec in specs.items():
        value = metrics.get(key)
        if value is None:
            items.append(f"{esc(key)} unavailable")
            continue
        label = METRIC_LABELS.get(key, key)
        item = f"{esc(label)} {format_number(value)} {esc(spec['unit'])}"
        if key in ranks:
            rank, size = ranks[key]
            item += f' <strong>#{rank}/{size}</strong>'
        native = metrics.get(spec.get("native_key"))
        if isinstance(native, (int, float)):
            item += f" · native {format_number(native)}"
            relative = metrics.get("percent_native") if len(specs) == 1 else None
            if relative is None and isinstance(value, (int, float)) and value > 0 and native > 0:
                relative = 100 * (value / native if spec["direction"] == "higher" else native / value)
            if isinstance(relative, (int, float)):
                item += f" · {relative:.1f}% native"
        items.append(item)
    if not specs:
        items.extend(f"{esc(k)}: {format_number(v)}" for k, v in metrics.items()
                     if k not in ("board", "details"))
    return items


def supporting_data_cell(row, workload, ranks):
    items = supporting_data_items(row, workload, ranks)
    links = []
    for item in row.get("evidence", []):
        label = EVIDENCE_LABELS.get(item["kind"], "Evidence")
        links.append(f'<a href="{esc(item["url"])}" target="_blank" rel="noreferrer">{label} ↗</a>')
    return ('<div class="data-items">' + "<br>".join(items) + "</div>"
            + '<div class="evidence-links">' + " · ".join(links) + "</div>")


def result_rows(results, suites, ranks):
    rows = []
    for result in results:
        kind = result["test_type"]
        status = result["outcome"]
        source, source_class = result_source_label(result["result_source"])
        path_label = "Run a test suite" if result.get("contribution_path") == "test-suite" else "Share an app run"
        workload = {}
        binding = ""
        if case_id(result):
            suite = suites[result["suite_id"], result["suite_version"]]
            workload = next(w for w in suite["workloads"] if w["id"] == case_id(result))
            binding = (f'<small>{esc(suite["layer"])} · {esc(suite["id"])} '
                       f'@ {esc(suite["version"])}<br>{esc(case_id(result))}</small>')
        details = [
            f'{esc(result["guest_isa"])} · {esc(result["project_version"])}',
            f'{esc(result["environment_id"])} · {esc(result["tested_at"])} · {esc(result["tester"])}',
            f'<code>{esc(result["command"])}</code>',
        ]
        for field in ("run_mode", "input_sha256", "warmup_count", "aggregation"):
            if field in result:
                details.append(f'{field} = {esc(result[field])}')
        for key, value in result.get("metrics", {}).items():
            if key != "details":
                details.append(f"{esc(key)} = {esc(value)}")
        rows.append(
            "<tr>"
            f'<th scope="row">{esc(result["software"])}<small>Version {esc(result.get("software_version", "unknown"))}</small></th>'
            f'<td>{esc(kind.title())}<small>{path_label}</small>{binding}</td>'
            f'<td class="result-cell"><span class="outcome-badge outcome-{esc(status)}">'
            f'{esc(OUTCOME_LABELS[status])}</span> · Runs {esc(result["repeat_count"])}'
            f'<p class="result-summary">{esc(result["summary"])}</p>'
            f'<details><summary>Run details</summary>{"<br>".join(details)}</details></td>'
            f'<td class="supporting-data">{supporting_data_cell(result, workload, ranks.get(result["id"], {}))}</td>'
            f'<td><span class="source-badge {source_class}">{esc(source)}</span></td>'
            "</tr>"
        )
    return "\n".join(rows)


def dimension_summary(snapshot):
    cells = []
    for dimension, count in snapshot["counts"].items():
        p, m, n = count["planned"], count["measured"], count["passed"]
        value = "—"
        if p:
            if dimension == "compatibility":
                tested = f"{n}/{m}" if m else "—"
                value = f"{n}/{p} passed · {m}/{p} tested · {tested} passed among tested"
            else:
                value = f"{m}/{p} measured · {n}/{p} passed"
        cells.append(f'<div><dt>{dimension.title()}</dt><dd>{value}</dd></div>')
    missing = ""
    if snapshot["missing"]:
        missing = '<small>Untested · ' + esc(", ".join(snapshot["missing"])) + "</small>"
    return (
        f'<div class="snapshot"><small>{esc(snapshot["guest_isa"])} · '
        f'{esc(snapshot["layer"])} · {esc(snapshot["suite_id"])} @ {esc(snapshot["suite_version"])}'
        f' · Project version {esc(snapshot["project_version"])}</small>'
        f'<dl>{"".join(cells)}</dl>{missing}</div>'
    )


REPOSITORY = "https://github.com/beautiful-doggie/Open-Source-Translation-Leaderboard"


def project_panel(project, platform_id, results, suites, ranks):
    project_id = project["id"]
    rows = [row for row in results
            if row["project_id"] == project_id and row["platform_id"] == platform_id]
    name = esc(project["name"])
    guest = ", ".join(project["guest_isa"])
    stage = project[f"{platform_id}_stage"].replace("-", " ").capitalize()
    applications = set()
    for row in rows:
        if row["outcome"] in ("blocked", "untested"):
            continue
        if case_id(row):
            suite = suites[row["suite_id"], row["suite_version"]]
            workload = next(w for w in suite["workloads"] if w["id"] == case_id(row))
            if not workload.get("application"):
                continue
        elif row["test_type"] in ("build", "install", "smoke"):
            continue
        applications.add((row["software"], row.get("software_version"), row["guest_isa"]))
    summaries = "".join(dimension_summary(s) for s in snapshots(rows, suites))
    if not summaries:
        summaries = '<dl>' + "".join(
            f"<div><dt>{label}</dt><dd>—</dd></div>"
            for label in ("Compatibility", "Performance", "Stability")) + '</dl>'

    if rows:
        content = (
            '<div class="table-wrap"><table><thead><tr>'
            "<th>Software</th><th>Type</th><th>Result</th><th>Supporting data</th><th>Source</th>"
            f"</tr></thead><tbody>{result_rows(rows, suites, ranks)}</tbody></table></div>"
        )
    else:
        issue_url = project.get("contribution_issue")
        link = (f'<a class="task-link" href="{esc(issue_url)}">Claim the data task ↗</a>'
                if issue_url else "")
        content = f'<div class="empty-state">No results yet. {link}</div>'

    return (
        '<article class="project-card"><div class="project-heading">'
        f'<div><h3><a href="{esc(project["upstream"]["repository"])}">{name}</a></h3>'
        f'<p>{esc(guest)} → RV64 · {esc(project["maintenance_status"])} upstream</p></div>'
        f'<a class="submit" href="{REPOSITORY}/blob/main/CONTRIBUTING.md#submit-test-results">'
        'Submit result ↗</a></div>'
        f'<p class="stage">Local adaptation · {esc(stage)} <span>Applications tested · {len(applications)}</span></p>'
        f'{summaries}{content}</article>'
    )


def build_site(root: Path, output_dir: Path) -> Path:
    root = root.resolve()
    output_dir = output_dir.resolve()
    projects = load_documents(root / "data" / "projects")
    platforms = load_documents(root / "data" / "platforms")
    suites = {(s["id"], s["version"]): s for s in load_documents(root / "data" / "suites")}
    results = current_results(load_documents(root / "data" / "results"))
    ranks = performance_ranks(results, suites)
    platform_sections = []

    for platform in platforms:
        platform_id = platform.get("id", "")
        cards = "\n".join(project_panel(project, platform_id, results, suites, ranks) for project in projects)
        active = " is-active" if platform_id == "k3" else ""
        hidden = "" if platform_id == "k3" else " hidden"
        platform_sections.append(
            f'<section class="platform-panel{active}" id="panel-{esc(platform_id)}" role="tabpanel" aria-labelledby="tab-{esc(platform_id)}" data-platform="{esc(platform_id)}"{hidden}>'
            f"{cards}</section>"
        )

    page = f'''<!doctype html>
<html lang="en">
<head>
  <meta charset="utf-8">
  <meta name="viewport" content="width=device-width, initial-scale=1">
  <title>Translation results</title>
  <link rel="stylesheet" href="assets/styles.css">
  <script src="assets/site.js" defer></script>
</head>
<body>
  <main>
    <h1>Platform results</h1>
    <p class="intro">SpacemiT · RISC-V translation leaderboard</p>
    <div class="platform-switch" role="tablist" aria-label="Select platform"><button type="button" role="tab" id="tab-k1" aria-controls="panel-k1" aria-selected="false" data-platform-button="k1">K1</button><button type="button" role="tab" id="tab-k3" aria-controls="panel-k3" aria-selected="true" data-platform-button="k3">K3</button></div>
    {''.join(platform_sections)}
  </main>
</body>
</html>
'''

    assets_source = Path(__file__).resolve().parents[1] / "site-assets"
    assets_target = output_dir / "assets"
    assets_target.mkdir(parents=True, exist_ok=True)
    for asset in ("styles.css", "site.js"):
        shutil.copyfile(assets_source / asset, assets_target / asset)

    output_dir.mkdir(parents=True, exist_ok=True)
    index_path = output_dir / "index.html"
    index_path.write_text(page, encoding="utf-8")
    return index_path


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--root", type=Path, default=Path(__file__).resolve().parents[1])
    parser.add_argument("--output-dir", type=Path, default=Path("public-site"))
    args = parser.parse_args()
    output = build_site(args.root, args.output_dir)
    print(f"Generated {output}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
