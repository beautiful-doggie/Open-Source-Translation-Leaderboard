# Test results

SpacemiT stores each test result in a YAML file whose filename matches its `id`. Copy `_template.yaml` and replace every placeholder with observed values.

- Each result records the `software` that was run, its `test_type`, `outcome`, and a `summary` describing the observed behavior.
- Performance benchmarks are optional. A contribution can be an application run on K1/K3 with an effect description and supporting logs, metrics, or other evidence.
- Put quantitative supporting data in `metrics` and stable evidence links with SHA-256 checksums in `evidence`.
- Results have two verification states only: `Verified` (verified by SpacemiT) and `Unverified` (not yet verified by SpacemiT).
- Upstream-published results from READMEs, benchmark documents, or releases are recorded directly as results and default to `Unverified`.
- External developer submissions default to `Unverified`; SpacemiT sets `Verified` after verification.
- Results produced by SpacemiT or an authorized tester are marked `Verified` after verification.
- Do not commit large logs. Provide a stable link and SHA-256 checksum.

Do not overwrite historical results. Submit corrections as new records and preserve the differences.
