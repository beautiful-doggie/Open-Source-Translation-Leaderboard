#!/usr/bin/env python3
"""Build the static GitHub Pages leaderboard from repository YAML data."""

from __future__ import annotations

import argparse
import html
import shutil
from pathlib import Path
from typing import Any

import yaml


METRIC_FIELDS = {
    "translated_iter_per_s": ("CoreMark", "iter/s"),
    "translated_ms": ("Embench-IoT", "ms"),
    "common9_index": ("Common9", "index"),
    "binary10_index": ("Binary10", "index"),
    "system12_index": ("System12", "index"),
}

TEST_TYPE_LABELS = {
    "smoke": "Smoke",
    "compatibility": "Compatibility",
    "performance": "Performance",
    "stability": "Stability",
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
        return f"{value:,.2f}".rstrip("0").rstrip(".")
    if isinstance(value, int):
        return f"{value:,}"
    return esc(value)


def result_source_label(result_source: str) -> tuple[str, str]:
    return RESULT_SOURCE_LABELS.get(
        result_source,
        (result_source or "Unknown", "source-unknown"),
    )


def supporting_data_items(result: dict[str, Any]) -> list[str]:
    metrics = result.get("metrics") or {}
    software = str(result.get("software", ""))
    known_fields = [field for field in METRIC_FIELDS if field in metrics]
    items: list[str] = []

    if known_fields:
        for field in known_fields:
            label, unit = METRIC_FIELDS[field]
            value = format_number(metrics[field])
            unit_text = f" {esc(unit)}" if unit else ""
            if label.lower() == software.lower():
                items.append(f"{value}{unit_text}")
            else:
                items.append(f"{esc(label)} {value}{unit_text}")
        relative = metrics.get("percent_native")
        if isinstance(relative, (int, float)):
            items.append(f"{relative:.1f}% native")
        return items

    for key, value in metrics.items():
        if key in {"details", "board"}:
            continue
        if key == "percent_native" and isinstance(value, (int, float)):
            items.append(f"{value:.1f}% native")
        elif isinstance(value, (int, float)) and not isinstance(value, bool):
            items.append(f"{esc(key)}: {format_number(value)}")
        elif isinstance(value, str):
            items.append(f"{esc(key)}: {esc(value)}")
    return items


def evidence_links(result: dict[str, Any]) -> str:
    links = []
    for item in result.get("evidence") or []:
        url = item.get("url")
        if not url:
            continue
        kind = item.get("kind", "")
        label = EVIDENCE_LABELS.get(kind, "Evidence")
        links.append(
            f'<a href="{esc(url)}" target="_blank" rel="noreferrer">{esc(label)} ↗</a>'
        )
    return " · ".join(links)


def supporting_data_cell(result: dict[str, Any]) -> str:
    items = supporting_data_items(result)
    links = evidence_links(result)
    parts = []
    if items:
        parts.append(f'<div class="data-items">{" · ".join(items)}</div>')
    if links:
        parts.append(f'<div class="evidence-links">{links}</div>')
    return "".join(parts) or "—"


def result_rows(results: list[dict[str, Any]]) -> str:
    rows = []
    for result in results:
        software = result.get("software") or result.get("suite_id") or result.get("id", "")
        test_type_key = str(result.get("test_type", ""))
        test_type = TEST_TYPE_LABELS.get(test_type_key, test_type_key)
        outcome_key = str(result.get("outcome", "untested"))
        outcome = OUTCOME_LABELS.get(outcome_key, outcome_key)
        source, source_class = result_source_label(
            str(result.get("result_source", ""))
        )
        summary = str(result.get("summary", ""))
        rows.append(
            "<tr>"
            f"<th scope=\"row\">{esc(software)}</th>"
            f"<td>{esc(test_type)}</td>"
            f"<td class=\"result-cell\"><span class=\"outcome-badge outcome-{esc(outcome_key)}\">{esc(outcome)}</span>"
            f"<p class=\"result-summary\">{esc(summary)}</p></td>"
            f"<td class=\"supporting-data\">{supporting_data_cell(result)}</td>"
            f"<td><span class=\"source-badge {source_class}\">{esc(source)}</span></td>"
            "</tr>"
        )
    return "\n".join(rows)


def project_panel(project: dict[str, Any], platform_id: str, results: list[dict[str, Any]]) -> str:
    project_id = project.get("id", "")
    project_results = [
        result
        for result in results
        if result.get("project_id") == project_id and result.get("platform_id") == platform_id
    ]
    name = esc(project.get("name", project_id))
    guest = ", ".join(project.get("guest_isa", []))
    issue_url = project.get("contribution_issue")

    if project_results:
        content = (
            '<div class="table-wrap"><table><thead><tr>'
            "<th>Software</th><th>Type</th><th>Result</th><th>Supporting data</th><th>Source</th>"
            f"</tr></thead><tbody>{result_rows(project_results)}</tbody></table></div>"
        )
    else:
        link = (
            f'<a class="task-link" href="{esc(issue_url)}" target="_blank" rel="noreferrer">'
            "Claim the data task <span aria-hidden=\"true\">↗</span></a>"
            if issue_url
            else '<a class="task-link" href="https://github.com/beautiful-doggie/Open-Source-Translation-Leaderboard/blob/main/CONTRIBUTING.md">Submit test data ↗</a>'
        )
        content = (
            '<div class="empty-state"><span>No results yet.</span> '
            f"{link}</div>"
        )

    return (
        '<article class="project-card">'
        '<div class="project-heading">'
        f'<div><h3>{name}</h3><p>{esc(guest)} <span class="arrow">→</span> RV64</p></div>'
        "</div>"
        f"{content}</article>"
    )


def build_site(root: Path, output_dir: Path) -> Path:
    root = root.resolve()
    output_dir = output_dir.resolve()
    projects = load_documents(root / "data" / "projects")
    platforms = load_documents(root / "data" / "platforms")
    results = load_documents(root / "data" / "results")
    platform_sections = []

    for platform in platforms:
        platform_id = platform.get("id", "")
        cards = "\n".join(project_panel(project, platform_id, results) for project in projects)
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
