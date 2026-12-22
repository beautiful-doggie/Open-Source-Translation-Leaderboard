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
    "translated_iter_per_s": ("CoreMark", "iter/s", "higher"),
    "translated_ms": ("Embench-IoT (reused geometric mean)", "ms", "lower"),
    "common9_index": ("UnixBench Common9 (1 copy)", "index", "higher"),
    "binary10_index": ("UnixBench Binary10 (1 copy)", "index", "higher"),
    "system12_index": ("UnixBench System12 (1 copy)", "index", "higher"),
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


def source_label(source_level: str) -> tuple[str, str]:
    labels = {
        "A": ("SpacemiT tested", "source-a"),
        "B": ("Community submitted", "source-b"),
        "C": ("Upstream maintainer confirmed", "source-c"),
        "D": ("Upstream-reported", "source-d"),
    }
    return labels.get(source_level, ("Source unverified", "source-unknown"))


def result_metric_rows(results: list[dict[str, Any]]) -> str:
    rows = []
    for result in results:
        metrics = result.get("metrics") or {}
        for field, (label, unit, direction) in METRIC_FIELDS.items():
            if field not in metrics:
                continue
            source, source_class = source_label(result.get("source_level", ""))
            relative = metrics.get("percent_native")
            relative_text = f"{relative:.1f}% native" if isinstance(relative, (int, float)) else "—"
            rows.append(
                "<tr>"
                f"<th scope=\"row\">{esc(label)}</th>"
                f"<td class=\"metric-value\">{format_number(metrics[field])} <span>{esc(unit)}</span></td>"
                f"<td>{relative_text}</td>"
                f"<td><span class=\"source-badge {source_class}\">{source}</span></td>"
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
        table_rows = result_metric_rows(project_results)
        if not table_rows:
            content = (
                '<div class="empty-state compact"><span class="status-dot"></span>'
                "A record exists for this platform, but it has no displayable performance metrics.</div>"
            )
        else:
            content = (
                '<div class="table-wrap"><table><thead><tr>'
                "<th>Benchmark</th><th>Translated result</th><th>vs. native</th><th>Source</th>"
                f"</tr></thead><tbody>{table_rows}</tbody></table></div>"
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
  <title>Translation performance</title>
  <link rel="stylesheet" href="assets/styles.css">
  <script src="assets/site.js" defer></script>
</head>
<body>
  <main>
    <h1>Platform performance</h1>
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
