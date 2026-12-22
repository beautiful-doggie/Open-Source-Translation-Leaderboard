import tempfile
import unittest
from pathlib import Path

from scripts.build_site import build_site


REPO_ROOT = Path(__file__).resolve().parents[1]


class BuildSiteTests(unittest.TestCase):
    def build(self, output_dir: Path) -> str:
        generated = build_site(REPO_ROOT, output_dir)
        self.assertEqual(generated, output_dir / "index.html")
        return generated.read_text(encoding="utf-8")

    def test_renders_k3_upstream_metrics_and_source_label(self):
        with tempfile.TemporaryDirectory() as directory:
            html = self.build(Path(directory))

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
                "platform_id: k3\nenvironment_id: k3-demo\nsuite_id: desktop-apps\n"
                "suite_version: '1.0.0'\nproject_version: abc1234\nsoftware: Firefox\n"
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

        self.assertIn("Firefox", html)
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

    def test_writes_assets_to_requested_output_directory(self):
        with tempfile.TemporaryDirectory() as directory:
            output_dir = Path(directory)
            self.build(output_dir)
            self.assertTrue((output_dir / "assets" / "styles.css").is_file())
            self.assertTrue((output_dir / "assets" / "site.js").is_file())


if __name__ == "__main__":
    unittest.main()
