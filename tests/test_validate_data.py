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
        "environment_id": "k1-dev-001",
        "suite_id": "smoke-baseline",
        "suite_version": "1.0.0",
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

    def write_result(self, root: Path, result: dict) -> None:
        result_path = root / "data" / "results" / f"{result['id']}.yaml"
        result_path.write_text(
            yaml.safe_dump(result, allow_unicode=True, sort_keys=False),
            encoding="utf-8",
        )

    def test_shipped_repository_is_valid(self):
        self.assertEqual(validate_repository(REPO_ROOT), [])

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
