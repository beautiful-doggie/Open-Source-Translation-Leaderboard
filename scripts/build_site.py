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
    "translated_ms": ("Embench-IoT（reused 几何均值）", "ms", "lower"),
    "common9_index": ("UnixBench Common9（1 copy）", "index", "higher"),
    "binary10_index": ("UnixBench Binary10（1 copy）", "index", "higher"),
    "system12_index": ("UnixBench System12（1 copy）", "index", "higher"),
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
        "A": ("进迭时空实测", "source-a"),
        "B": ("社区提交", "source-b"),
        "C": ("上游维护者确认", "source-c"),
        "D": ("上游公开资料", "source-d"),
    }
    return labels.get(source_level, ("来源待核", "source-unknown"))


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
                f"<td><span class=\"source-badge {source_class}\">{source}</span>"
                f"<small class=\"source-note\">{'非进迭时空复测' if result.get('source_level') == 'D' else ''}</small></td>"
                f"<td>{esc(result.get('review_status', '待核验'))}</td>"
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
    upstream = esc((project.get("upstream") or {}).get("repository", "#"))
    issue_url = project.get("contribution_issue")

    if project_results:
        table_rows = result_metric_rows(project_results)
        if not table_rows:
            content = (
                '<div class="empty-state compact"><span class="status-dot"></span>'
                "该平台已有记录，但暂无可展示的性能指标。</div>"
            )
        else:
            content = (
                '<div class="table-wrap"><table><thead><tr>'
                "<th>测试项目</th><th>转译结果</th><th>相对原生</th><th>来源</th><th>核验</th>"
                f"</tr></thead><tbody>{table_rows}</tbody></table></div>"
            )
            details = [result for result in project_results if (result.get("metrics") or {}).get("details")]
            content += "".join(
                f'<p class="result-note">{esc(result["metrics"]["details"])}</p>'
                for result in details
            )
    else:
        link = (
            f'<a class="task-link" href="{esc(issue_url)}" target="_blank" rel="noreferrer">'
            "认领数据补充任务 <span aria-hidden=\"true\">↗</span></a>"
            if issue_url
            else '<a class="task-link" href="https://github.com/beautiful-doggie/Open-Source-Translation-Leaderboard/blob/main/CONTRIBUTING.md">提交测试数据 ↗</a>'
        )
        content = (
            '<div class="empty-state">'
            '<div class="empty-icon" aria-hidden="true">＋</div>'
            '<div><strong>待贡献</strong><p>此项目在该平台暂无已登记结果。欢迎补充真实板端性能数据。</p>'
            f"{link}</div></div>"
        )

    return (
        '<article class="project-card">'
        '<div class="project-heading">'
        f'<div><h3>{name}</h3><p>{esc(guest)} <span class="arrow">→</span> RV64</p></div>'
        f'<a class="upstream-link" href="{upstream}" target="_blank" rel="noreferrer">上游项目 ↗</a>'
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
            f'<div class="section-intro"><span class="eyebrow">{esc(platform.get("name", platform_id))}</span>'
            '<p>性能数据按上游测试集和原始单位展示，不同工作负载之间不合并成总分。</p></div>'
            f"{cards}</section>"
        )

    generated_at = "由仓库 YAML 自动生成"
    page = f'''<!doctype html>
<html lang="zh-CN">
<head>
  <meta charset="utf-8">
  <meta name="viewport" content="width=device-width, initial-scale=1">
  <meta name="theme-color" content="#101c2e">
  <meta name="description" content="进迭时空开源转译天梯榜：基于仓库结构化数据展示开源转译软件在 K1、K3 上的性能结果。">
  <title>开源转译天梯榜 · 进迭时空</title>
  <link rel="icon" href="data:image/svg+xml,%3Csvg xmlns='http://www.w3.org/2000/svg' viewBox='0 0 32 32'%3E%3Crect width='32' height='32' rx='5' fill='%23101c2e'/%3E%3Ctext x='16' y='23' text-anchor='middle' font-family='sans-serif' font-weight='700' font-size='22' fill='%2348c7dc'%3EJ%3C/text%3E%3C/svg%3E">
  <link rel="stylesheet" href="assets/styles.css">
  <script src="assets/site.js" defer></script>
</head>
<body>
  <header class="topbar"><a class="brand" href="#top"><span class="brand-mark">J</span><span>进迭时空 <small>SPACEMIT</small></span></a><a class="repo-link" href="https://github.com/beautiful-doggie/Open-Source-Translation-Leaderboard">数据与源码 ↗</a></header>
  <main id="top">
    <section class="hero">
      <div class="hero-grid"></div>
      <div class="hero-content"><p class="eyebrow">RISC-V SOFTWARE ECOSYSTEM</p><h1>开源转译<br><span>性能天梯榜</span></h1><p class="hero-copy">以真实板端数据，记录开源转译软件在进迭时空 K1、K3 上的运行表现。</p><div class="hero-meta"><span><i></i> 数据由仓库 YAML 自动生成</span><span>结果按工作负载分别展示</span></div></div>
      <div class="hero-chip" aria-hidden="true"><span>K1</span><b>×</b><span>K3</span><em>RV64</em></div>
    </section>
    <section class="board-section" aria-labelledby="platform-title">
      <div class="board-header"><div><p class="eyebrow">BENCHMARK OVERVIEW</p><h2 id="platform-title">平台性能结果</h2></div><div class="platform-switch" role="tablist" aria-label="选择平台"><button type="button" role="tab" id="tab-k1" aria-controls="panel-k1" aria-selected="false" data-platform-button="k1">K1</button><button type="button" role="tab" id="tab-k3" aria-controls="panel-k3" aria-selected="true" data-platform-button="k3">K3</button></div></div>
      <div class="legend"><span><i class="legend-dot official"></i>进迭时空实测</span><span><i class="legend-dot upstream"></i>上游公开资料</span><span><i class="legend-dot community"></i>社区提交</span><span class="legend-note">来源与核验状态逐项标注</span></div>
      {''.join(platform_sections)}
    </section>
    <section class="method-note"><div class="note-symbol">i</div><div><strong>数据说明</strong><p>上游公开结果不等同于进迭时空复测；只有相同平台、工作负载、输入和条件下的数据才适合横向比较。没有结果的项目会显示为待贡献，不以缺失数据代替性能结论。</p></div></section>
    <section class="contribute"><div><p class="eyebrow">BUILD WITH THE COMMUNITY</p><h2>让每一条结果<br>都经得起复现。</h2></div><a class="contribute-button" href="https://github.com/beautiful-doggie/Open-Source-Translation-Leaderboard/blob/main/CONTRIBUTING.md">参与贡献 <span aria-hidden="true">↗</span></a></section>
  </main>
  <footer><span>进迭时空开源转译天梯榜</span><span>{generated_at}</span></footer>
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
