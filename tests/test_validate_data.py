import shutil
import tempfile
import unittest
from pathlib import Path

import yaml

from scripts.validate_data import validate_repository


REPO_ROOT = Path(__file__).resolve().parents[1]


def valid_result(**overrides):
    result = {
        "schema_version": 1,
        "id": "box64-k1-smoke-001",
        "project_id": "box64",
        "platform_id": "k1",
        "environment_id": "k1-example-001",
        "contribution_path": "app-run",
        "software_version": "1",
        "project_version": "test-commit",
        "software": "Box64 version check",
        "test_type": "smoke",
        "guest_isa": "x86-64",
        "outcome": "pass",
        "command": "box64 --version",
        "tested_at": "2026-12-19",
        "tester": "example",
        "repeat_count": 1,
        "result_source": "upstream-repository",
        "summary": "Example smoke result",
        "evidence": [
            {
                "kind": "log",
                "url": "https://example.com/evidence.log",
                "sha256": "a" * 64,
            }
        ],
    }
    result.update(overrides)
    return result


class ValidateRepositoryTests(unittest.TestCase):
    def copy_repository_skeleton(self, destination: Path) -> None:
        shutil.copytree(REPO_ROOT / "schemas", destination / "schemas")
        shutil.copytree(REPO_ROOT / "data", destination / "data")
        environments = destination / "data/environments"
        shutil.copyfile(environments / "_template.yaml", environments / "k1-example-001.yaml")

    def write_result(self, root: Path, result: dict) -> None:
        result_path = root / "data" / "results" / f"{result['id']}.yaml"
        result_path.write_text(
            yaml.safe_dump(result, allow_unicode=True, sort_keys=False),
            encoding="utf-8",
        )

    def test_app_run_and_versioned_suite_case_are_both_valid(self):
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            self.copy_repository_skeleton(root)
            self.write_result(root, valid_result(software="Firefox", test_type="compatibility"))
            result = valid_result(id="ctest", contribution_path="test-suite", test_type="compatibility",
                                  suite_id="box64-rv64-upstream", suite_version="b954f7d9",
                                  case_id="box64-ctest", outcome="blocked", repeat_count=0)
            self.write_result(root, result)
            self.assertEqual(validate_repository(root), [])
            self.write_result(root, dict(result, id="new-ctest", supersedes="ctest"))
            self.assertEqual(validate_repository(root), [])
            self.write_result(root, dict(result, id="fork", supersedes="ctest"))
            self.assertTrue(any("supersedes" in e for e in validate_repository(root)))

    def test_rejects_broken_bindings_and_cross_snapshot_edits(self):
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            self.copy_repository_skeleton(root)
            result = valid_result(contribution_path="test-suite", test_type="compatibility",
                                  suite_id="box64-rv64-upstream", suite_version="b954f7d9",
                                  workload_id="box64-ctest")
            for change, message in [
                (dict(environment_id="missing"), "unknown environment"),
                (dict(environment_id="k3-craft64-upstream"), "platform mismatch"),
                (dict(guest_isa="x86"), "guest_isa"),
                (dict(project_id="felix86"), "different project"),
                (dict(suite_version="2"), "suite_version"),
                (dict(workload_id="missing"), "workload_id"),
                (dict(test_type="performance"), "test_type"),
                (dict(supersedes="craft64-k3-coremark-upstream"), "supersedes"),
            ]:
                with self.subTest(change=change):
                    self.write_result(root, {**result, **change})
                    self.assertTrue(any(message in e for e in validate_repository(root)))
            for change in (dict(contribution_path="test-suite"), dict(case_id="orphan"),
                           dict(suite_id="missing"), dict(test_type="stability")):
                self.write_result(root, valid_result(**change))
                self.assertTrue(validate_repository(root))

    def test_multiple_versions_allowed_draft_and_duplicate_cases_rejected(self):
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            self.copy_repository_skeleton(root)
            suites = root / "data/suites"
            manifest = yaml.safe_load((suites / "box64-rv64-upstream.yaml").read_text())
            manifest["version"] = "2"
            path = suites / "new.yaml"
            path.write_text(yaml.safe_dump(manifest))
            self.write_result(root, valid_result(test_type="compatibility", suite_id=manifest["id"],
                                                suite_version="2", workload_id="box64-ctest"))
            self.assertEqual(validate_repository(root), [])
            manifest["status"] = "draft"
            manifest["workloads"] *= 2
            path.write_text(yaml.safe_dump(manifest))
            errors = validate_repository(root)
            self.assertTrue(any("draft" in e for e in errors))
            self.assertTrue(any("duplicate workload" in e for e in errors))

    def test_shipped_repository_is_valid(self):
        self.assertEqual(validate_repository(REPO_ROOT), [])

    def test_requires_contribution_path(self):
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            self.copy_repository_skeleton(root)
            result = valid_result()
            del result["contribution_path"]
            self.write_result(root, result)
            self.assertTrue(any("contribution_path" in error for error in validate_repository(root)))

    def test_rejects_unsupported_result_source(self):
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            self.copy_repository_skeleton(root)
            self.write_result(root, valid_result(result_source="SpacemiT"))

            errors = validate_repository(root)

            self.assertTrue(any("result_source" in error for error in errors))

    def test_requires_software_field(self):
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            self.copy_repository_skeleton(root)
            result = valid_result()
            del result["software"]
            self.write_result(root, result)

            errors = validate_repository(root)

            self.assertTrue(any("software" in error for error in errors))

    def test_requires_result_source_field(self):
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            self.copy_repository_skeleton(root)
            result = valid_result()
            del result["result_source"]
            self.write_result(root, result)

            errors = validate_repository(root)

            self.assertTrue(any("result_source" in error for error in errors))

    def test_rejects_removed_source_level(self):
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            self.copy_repository_skeleton(root)
            self.write_result(
                root,
                valid_result(source_level="D"),
            )

            errors = validate_repository(root)

            self.assertTrue(any("source_level" in error for error in errors))

    def test_accepts_shared_and_project_suite_layers(self):
        for layer in ("shared", "project"):
            with self.subTest(layer=layer), tempfile.TemporaryDirectory() as directory:
                root = Path(directory)
                self.copy_repository_skeleton(root)
                suite_path = root / "data" / "suites" / "box64-rv64-upstream.yaml"
                suite = yaml.safe_load(suite_path.read_text(encoding="utf-8"))
                suite["layer"] = layer
                if layer == "shared":
                    del suite["project_id"]
                    suite["workloads"][0].update(software="demo", software_version="1",
                                                 command="./demo", input_sha256="a" * 64)
                suite_path.write_text(
                    yaml.safe_dump(suite, allow_unicode=True, sort_keys=False),
                    encoding="utf-8",
                )

                self.assertEqual(validate_repository(root), [])

    def test_rejects_unknown_suite_layer(self):
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            self.copy_repository_skeleton(root)
            suite_path = root / "data" / "suites" / "box64-rv64-upstream.yaml"
            suite = yaml.safe_load(suite_path.read_text(encoding="utf-8"))
            suite["layer"] = "baseline"
            suite_path.write_text(
                yaml.safe_dump(suite, allow_unicode=True, sort_keys=False),
                encoding="utf-8",
            )

            errors = validate_repository(root)

            self.assertTrue(any("layer" in error for error in errors))

    def test_rejects_result_for_unknown_project(self):
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            self.copy_repository_skeleton(root)
            self.write_result(root, valid_result(project_id="unknown-project"))

            errors = validate_repository(root)

            self.assertTrue(any("unknown project" in error for error in errors))

    def test_reports_malformed_result_yaml_without_raising(self):
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            self.copy_repository_skeleton(root)
            malformed = root / "data" / "results" / "malformed.yaml"
            malformed.write_text("id: [unterminated", encoding="utf-8")

            errors = validate_repository(root)

            self.assertTrue(any("unable to parse YAML" in error for error in errors))


if __name__ == "__main__":
    unittest.main()
