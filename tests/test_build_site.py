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
        self.assertIn("上游公开资料", html)
        self.assertIn("非进迭时空复测", html)
        self.assertIn('rel="icon"', html)

    def test_shows_contribution_task_for_projects_without_platform_data(self):
        with tempfile.TemporaryDirectory() as directory:
            html = self.build(Path(directory))

        self.assertIn("issues/1", html)
        self.assertIn("issues/2", html)
        self.assertIn("issues/3", html)
        self.assertIn("待贡献", html)
        self.assertIn('data-platform="k1"', html)
        self.assertIn('data-platform="k3"', html)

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
                "last_checked: '2026-12-21'\nk1_stage: 未开始\nk3_stage: 未开始\n"
                "sources: [https://example.com/demo]\n",
                encoding="utf-8",
            )

            html = build_site(root, root / "output").read_text(encoding="utf-8")

        self.assertNotIn("<script>alert(1)</script>", html)
        self.assertIn("&lt;script&gt;alert(1)&lt;/script&gt;", html)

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
                "last_checked: '2026-12-21'\nk1_stage: 未开始\nk3_stage: 未开始\n"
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
