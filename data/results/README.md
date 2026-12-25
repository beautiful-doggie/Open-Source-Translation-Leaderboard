# Share an app run

SpacemiT stores each test result in a YAML file whose filename matches its `id`. If you ran an application or guest software on a real K1/K3 board, share what happened. Open a [result submission](https://github.com/beautiful-doggie/Open-Source-Translation-Leaderboard/issues/new?template=result-submission.yml), then copy `_template.yaml` and replace every placeholder with observed values.

- Each result records the `software` that was run, its `test_type`, `outcome`, and a `summary` describing the observed behavior.
- Performance benchmarks are optional. A contribution can be an application run on K1/K3 with an effect description and supporting logs, metrics, or other evidence.
- Put quantitative supporting data in `metrics` and stable evidence links with SHA-256 checksums in `evidence`.
- `result_source` has two values: `upstream-repository` and `contributor`.
- Upstream-published results from READMEs, benchmark documents, or releases are recorded directly with `result_source: upstream-repository`.
- Do not commit large logs. Provide a stable link and SHA-256 checksum.

Do not overwrite historical results. Submit corrections as new records and preserve the differences.



