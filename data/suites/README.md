# Test suite definitions

SpacemiT stores each versioned test suite as a YAML file. Prefer existing upstream tests pinned to a fixed revision. Add a minimal `supplemental` test only when upstream coverage is insufficient.

Unused `_template.yaml` templates are excluded from data validation.

Upstream test entry points are recorded for Box64, Felix86, and CRaft64. Submit board results through the corresponding [contribution tasks](../../CONTRIBUTING.md).
