import shutil
import tempfile
import unittest
from pathlib import Path

import yaml

from scripts.build_site import build_site
from scripts.validate_data import validate_repository


REPO_ROOT = Path(__file__).resolve().parents[1]


class BuildSiteTests(unittest.TestCase):
    def build(self, output_dir: Path) -> str:
        generated = build_site(REPO_ROOT, output_dir)
        self.assertEqual(generated, output_dir / "index.html")
        return generated.read_text(encoding="utf-8")

    def test_renders_k3_upstream_metrics_and_source_label(self):
        with tempfile.TemporaryDirectory() as directory:
            html = self.build(Path(directory))

        self.assertEqual(html.count("Submit result"), html.count('class="project-card"'))
        self.assertIn("3/3 measured · 3/3 passed", html)
        self.assertIn("Run a test suite", html)
        self.assertIn("craft64-aarch64-upstream @ c5f00583", html)
        self.assertIn("native 13,731.02", html)
        self.assertIn("10,304.45", html)
        self.assertIn("95.85", html)
        self.assertIn("75.0%", html)
        self.assertIn("<th>Software</th>", html)
        self.assertIn("CoreMark", html)
        self.assertIn("<th>Source</th>", html)
        self.assertIn("Upstream repository", html)
        self.assertIn("https://github.com/Kingfish404/craft64/blob/", html)
        self.assertNotIn("raw.githubusercontent.com", html)
        self.assertNotIn("<th>Verification</th>", html)
        self.assertNotIn("Unverified", html)
        self.assertNotIn("<th>Review</th>", html)
        self.assertNotIn("Upstream-reported", html)
        self.assertNotIn("Not independently tested by SpacemiT", html)
        self.assertNotIn("tested_at", html)
        self.assertIn('lang="en"', html)

    def test_shows_contribution_task_for_projects_without_platform_data(self):
        with tempfile.TemporaryDirectory() as directory:
            html = self.build(Path(directory))

        self.assertIn("issues/1", html)
        self.assertIn("issues/2", html)
        self.assertIn("issues/3", html)
        self.assertIn("No results yet.", html)
        self.assertIn("Claim the data task", html)
        self.assertIn('data-platform="k1"', html)
        self.assertIn('data-platform="k3"', html)

    def test_omits_nonessential_branding_and_explanatory_copy(self):
        with tempfile.TemporaryDirectory() as directory:
            html = self.build(Path(directory))

        for removed in (
            "<header",
            "BENCHMARK OVERVIEW",
            "Results retain upstream workloads and units",
            "About these results",
            "BUILD WITH THE COMMUNITY",
            "Every result should",
            "<footer",
            "Upstream project ↗",
            "Fixed 2K seeds",
            "19 workloads at GSF=100",
            "UnixBench v6.0.1; one copy",
        ):
            self.assertNotIn(removed, html)
        self.assertIn("Platform results", html)
        self.assertIn("Select platform", html)

    def test_renders_non_performance_application_result(self):
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            for folder in ("projects", "platforms", "environments", "suites", "results"):
                (root / "data" / folder).mkdir(parents=True)
            (root / "data/platforms/k3.yaml").write_text(
                "schema_version: 1\nid: k3\nname: SpacemiT K3\n"
                "chip_family: K3\nhost_isa: rv64\nstatus: active\n",
                encoding="utf-8",
            )
            (root / "data/projects/demo.yaml").write_text(
                "schema_version: 1\nid: demo\nname: Demo\n"
                "category: linux-user-translation\ninclusion_status: first-wave\n"
                "maintenance_status: active\nguest_isa: [x86-64]\nhost_isa: rv64\n"
                "runtime_modes: [linux-user-dynamic-translation]\nlicense: MIT\n"
                "upstream:\n  repository: https://example.com/demo\n"
                "last_checked: '2026-12-21'\nk1_stage: not-started\nk3_stage: not-started\n"
                "sources: [https://example.com/demo]\n",
                encoding="utf-8",
            )
            (root / "data/results/demo-firefox.yaml").write_text(
                "schema_version: 1\nid: demo-firefox\nproject_id: demo\n"
                "platform_id: k3\nenvironment_id: k3-demo\ncontribution_path: app-run\n"
                "software_version: '128'\nproject_version: abc1234\nsoftware: Firefox\n"
                "test_type: compatibility\nguest_isa: x86-64\noutcome: partial\n"
                "command: box64 firefox\ntested_at: '2026-12-22'\ntester: community\n"
                "repeat_count: 1\nresult_source: contributor\n"
                "summary: Renders pages and opens menus; video playback fails.\n"
                "metrics:\n  load_time_s: 4.2\n"
                "evidence:\n  - kind: log\n    url: https://example.com/firefox.log\n"
                f"    sha256: {'a' * 64}\n",
                encoding="utf-8",
            )

            html = build_site(root, root / "output").read_text(encoding="utf-8")

        self.assertIn("Applications tested · 1", html)
        self.assertIn("Firefox", html)
        self.assertIn("Share an app run", html)
        self.assertIn("Compatibility", html)
        self.assertIn("Partial", html)
        self.assertIn("Renders pages and opens menus; video playback fails.", html)
        self.assertIn("load_time_s: 4.2", html)
        self.assertIn("https://example.com/firefox.log", html)
        self.assertIn("Contributor", html)
        self.assertNotIn("Unverified", html)
        self.assertIn("Log ↗", html)

    def test_escapes_yaml_text_before_inserting_into_html(self):
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            for folder in ("projects", "platforms", "environments", "suites", "results"):
                (root / "data" / folder).mkdir(parents=True)
            (root / "data/platforms/k3.yaml").write_text(
                "schema_version: 1\nid: k3\nname: SpacemiT K3\n"
                "chip_family: K3\nhost_isa: rv64\nstatus: active\n",
                encoding="utf-8",
            )
            (root / "data/projects/demo.yaml").write_text(
                "schema_version: 1\nid: demo\nname: '<script>alert(1)</script>'\n"
                "category: linux-user-translation\ninclusion_status: first-wave\n"
                "maintenance_status: active\nguest_isa: [x86-64]\nhost_isa: rv64\n"
                "runtime_modes: [linux-user-dynamic-translation]\nlicense: MIT\n"
                "upstream:\n  repository: https://example.com/demo\n"
                "last_checked: '2026-12-21'\nk1_stage: not-started\nk3_stage: not-started\n"
                "sources: [https://example.com/demo]\n",
                encoding="utf-8",
            )
            (root / "data/results/demo-result.yaml").write_text(
                "schema_version: 1\nid: demo-result\nproject_id: demo\n"
                "platform_id: k3\nenvironment_id: k3-demo\nsuite_id: demo\n"
                "suite_version: '1.0.0'\nproject_version: abc1234\n"
                "software: '<script>alert(2)</script>'\n"
                "test_type: compatibility\nguest_isa: x86-64\noutcome: pass\n"
                "command: demo\ntested_at: '2026-12-22'\ntester: demo\n"
                "repeat_count: 1\nresult_source: upstream-repository\n"
                "summary: '<b>works</b>'\n"
                "evidence:\n  - kind: log\n    url: https://example.com/log?a=1&b=2\n"
                f"    sha256: {'a' * 64}\n",
                encoding="utf-8",
            )

            html = build_site(root, root / "output").read_text(encoding="utf-8")

        self.assertNotIn("<script>alert(1)</script>", html)
        self.assertIn("&lt;script&gt;alert(1)&lt;/script&gt;", html)
        self.assertNotIn("<script>alert(2)</script>", html)
        self.assertIn("&lt;script&gt;alert(2)&lt;/script&gt;", html)
        self.assertNotIn("<b>works</b>", html)
        self.assertIn("&lt;b&gt;works&lt;/b&gt;", html)
        self.assertIn("https://example.com/log?a=1&amp;b=2", html)

    def test_reads_contribution_task_from_project_yaml(self):
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            for folder in ("projects", "platforms", "environments", "suites", "results"):
                (root / "data" / folder).mkdir(parents=True)
            (root / "data/platforms/k1.yaml").write_text(
                "schema_version: 1\nid: k1\nname: SpacemiT K1\n"
                "chip_family: K1\nhost_isa: rv64\nstatus: active\n",
                encoding="utf-8",
            )
            (root / "data/projects/demo.yaml").write_text(
                "schema_version: 1\nid: demo\nname: Demo\n"
                "category: linux-user-translation\ninclusion_status: first-wave\n"
                "maintenance_status: active\nguest_isa: [x86-64]\nhost_isa: rv64\n"
                "runtime_modes: [linux-user-dynamic-translation]\nlicense: MIT\n"
                "upstream:\n  repository: https://example.com/demo\n"
                "contribution_issue: https://example.com/issues/99\n"
                "last_checked: '2026-12-21'\nk1_stage: not-started\nk3_stage: not-started\n"
                "sources: [https://example.com/demo]\n",
                encoding="utf-8",
            )

            html = build_site(root, root / "output").read_text(encoding="utf-8")

        self.assertIn("https://example.com/issues/99", html)

    def test_shared_ranks_and_corrections_reach_the_page(self):
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            for folder in ("schemas", "data"):
                shutil.copytree(REPO_ROOT / folder, root / folder)
            suite = yaml.safe_load((root / "data/suites/box64-rv64-upstream.yaml").read_text())
            del suite["project_id"]
            suite.update(id="comparison", layer="shared", version="1")
            case = suite["workloads"][0]
            case.update(id="app", software="Demo", software_version="1", application=True,
                        command="run", input_sha256="a" * 64)
            suite["workloads"].append(dict(case, id="second"))
            suite["workloads"].append(dict(case, id="speed", test_type="performance",
                                           warmup_count=1, repeat_count=3, aggregation="median",
                                           required_metrics={"time": {"unit": "ms", "direction": "lower"}}))
            (root / "data/suites/comparison.yaml").write_text(yaml.safe_dump(suite))
            row = yaml.safe_load((root / "data/results/craft64-k3-coremark-upstream.yaml").read_text())
            row.update(project_id="box64", guest_isa="x86-64", project_version="example",
                       suite_id="comparison", suite_version="1", workload_id="speed",
                       contribution_path="test-suite", software="Demo", software_version="1", command="run",
                       input_sha256="a" * 64, warmup_count=1, aggregation="median", run_mode="jit",
                       metrics={"time": 4}, id="old", summary="Old measurement")
            records = [row, dict(row, id="corrected", supersedes="old", metrics={"time": 9},
                                 summary="Corrected measurement", result_source="contributor"),
                       dict(row, id="other", project_id="felix86", metrics={"time": 6},
                            summary="Another tool"),
                       dict(row, id="case", workload_id="app", test_type="compatibility",
                            summary="Application opens", outcome="partial")]
            for record in records:
                (root / f"data/results/{record['id']}.yaml").write_text(yaml.safe_dump(record))
            self.assertEqual(validate_repository(root), [])
            page = build_site(root, root / "output").read_text()
            self.assertNotIn("Old measurement", page)
            self.assertIn("Run a test suite", page)
            self.assertIn("time 9 ms <strong>#2/2", page)
            self.assertIn("time 6 ms <strong>#1/2", page)
            self.assertIn("0/2 passed · 1/2 tested · 0/1 passed among tested", page)
            self.assertIn("Untested · second", page)
            self.assertIn("Applications tested · 1", page)

    def test_writes_assets_to_requested_output_directory(self):
        with tempfile.TemporaryDirectory() as directory:
            output_dir = Path(directory)
            self.build(output_dir)
            self.assertTrue((output_dir / "assets" / "styles.css").is_file())
            self.assertTrue((output_dir / "assets" / "site.js").is_file())


if __name__ == "__main__":
    unittest.main()
