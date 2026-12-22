# Test environment records

SpacemiT stores each test environment in a YAML file whose filename matches its `id`. Copy `_template.yaml` and fill it with observed values. Do not overwrite or reuse a published environment ID.

Each record must distinguish K1 from K3 and include the board, firmware, OS, kernel, CPU extensions, memory, and toolchain.

`k3-craft64-upstream.yaml` records the environment described in CRaft64's public benchmark documentation. Complete K1 environment details remain an [open contribution task](../../CONTRIBUTING.md).
