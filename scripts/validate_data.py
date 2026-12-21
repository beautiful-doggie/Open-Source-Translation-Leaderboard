#!/usr/bin/env python3
"""Validate leaderboard YAML data against its JSON Schemas."""

from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path
from typing import Any

import yaml
from jsonschema import Draft202012Validator


SCHEMA_DIRECTORIES = {
    "projects": "project.schema.json",
    "platforms": "platform.schema.json",
    "environments": "environment.schema.json",
    "suites": "suite.schema.json",
    "results": "result.schema.json",
}


def load_yaml(path: Path) -> Any:
    with path.open(encoding="utf-8") as stream:
        return yaml.safe_load(stream)


def load_schema(root: Path, schema_name: str) -> dict[str, Any]:
    with (root / "schemas" / schema_name).open(encoding="utf-8") as stream:
        return json.load(stream)


def format_validation_error(path: Path, error: Any) -> str:
    location = ".".join(str(part) for part in error.absolute_path)
    prefix = f"{path}: {location}: " if location else f"{path}: "
    return f"{prefix}{error.message}"


def yaml_documents(directory: Path) -> list[Path]:
    return sorted(
        path
        for path in directory.glob("*.yaml")
        if not path.name.startswith("_")
    )


def validate_repository(root: Path) -> list[str]:
    root = root.resolve()
    errors: list[str] = []
    document_ids: dict[str, set[str]] = {key: set() for key in SCHEMA_DIRECTORIES}

    for directory_name, schema_name in SCHEMA_DIRECTORIES.items():
        schema = load_schema(root, schema_name)
        validator = Draft202012Validator(schema)
        directory = root / "data" / directory_name

        for path in yaml_documents(directory):
            try:
                document = load_yaml(path)
            except (OSError, yaml.YAMLError) as error:
                errors.append(f"{path}: unable to parse YAML: {error}")
                continue

            if not isinstance(document, dict):
                errors.append(f"{path}: YAML document must be a mapping")
                continue

            validation_errors = sorted(
                validator.iter_errors(document),
                key=lambda item: list(item.absolute_path),
            )
            errors.extend(
                format_validation_error(path, error)
                for error in validation_errors
            )

            document_id = document.get("id")
            if isinstance(document_id, str):
                if document_id in document_ids[directory_name]:
                    errors.append(f"{path}: duplicate id '{document_id}'")
                document_ids[directory_name].add(document_id)

    for path in yaml_documents(root / "data" / "environments"):
        try:
            document = load_yaml(path)
        except (OSError, yaml.YAMLError):
            continue
        if isinstance(document, dict):
            platform_id = document.get("platform_id")
            if platform_id not in document_ids["platforms"]:
                errors.append(f"{path}: unknown platform '{platform_id}'")

    for path in yaml_documents(root / "data" / "results"):
        try:
            document = load_yaml(path)
        except (OSError, yaml.YAMLError):
            continue
        if not isinstance(document, dict):
            continue

        project_id = document.get("project_id")
        if project_id not in document_ids["projects"]:
            errors.append(f"{path}: unknown project '{project_id}'")

        platform_id = document.get("platform_id")
        if platform_id not in document_ids["platforms"]:
            errors.append(f"{path}: unknown platform '{platform_id}'")

    return errors


def main() -> int:
    parser = argparse.ArgumentParser(
        description="Validate leaderboard YAML data against JSON Schemas."
    )
    parser.add_argument(
        "root",
        nargs="?",
        type=Path,
        default=Path(__file__).resolve().parents[1],
        help="Repository root (defaults to the current repository)",
    )
    arguments = parser.parse_args()

    errors = validate_repository(arguments.root)
    if errors:
        for error in errors:
            print(error, file=sys.stderr)
        return 1

    print("All leaderboard data files are valid.")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
