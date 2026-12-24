# Contributing

Thank you for contributing to the SpacemiT Open-Source Translation Leaderboard. You can add project information, submit an application run or test result, or correct a result without changing translator source code.

## Open contribution tasks

- [Box64: add K1/K3 RV64 smoke and ctest results](https://github.com/beautiful-doggie/Open-Source-Translation-Leaderboard/issues/1)
- [Felix86: add K1/K3 RVV smoke and FEX/Unit results](https://github.com/beautiful-doggie/Open-Source-Translation-Leaderboard/issues/2)
- [CRaft64: complete K1 environment and reproduce K3 evidence](https://github.com/beautiful-doggie/Open-Source-Translation-Leaderboard/issues/3)

## What you can contribute

- New project profiles or corrections to existing profiles
- References to shared test cases or project-specific upstream test suites, regression tests, and benchmarks
- Application runs on real K1/K3 hardware: which software you ran through a translator, how it behaved, and supporting logs or metrics
- Smoke, compatibility, performance, or stability results from real K1/K3 hardware
- Reproductions, corrections, and additional evidence
- Data validation, documentation, and leaderboard generation tools

## Principles

1. **Real hardware:** Test results must run on a SpacemiT K1 or K3. QEMU or another emulated environment cannot substitute for board testing.
2. **Upstream first:** Prefer existing upstream tests at a pinned version. Do not maintain a parallel copy of upstream test code.
3. **Complete environment:** Record project version, board, firmware, OS, kernel, CPU extensions, command, and dependencies.
4. **Traceable evidence:** Provide stable links and SHA-256 checksums. Publish large logs through GitHub Releases or object storage.
5. **Keep comparisons fair:** Do not combine data across different K1/K3 platforms, guest ISAs, runtime modes, or workloads.
6. **Result source:** Use `upstream-repository` for results recorded from an upstream repository's documentation, releases, or published data, and `contributor` for results merged from a developer pull request.

## Submission process

### Add a project

For projects not yet listed, SpacemiT may contact upstream maintainers; project developers are also welcome to submit a pull request. Existing data gaps can be picked up from the tasks above.

1. Add or update a project YAML file in `data/projects/`.
2. Provide the official repository, license, guest ISA, runtime model, maintenance status, and date last checked.
3. Use `Unknown` when upstream sources do not provide a value; do not guess.

### Test suite layers

Test suites in `data/suites/` declare a `layer`:

- `shared`: common suite for the same platform, track, and guest ISA; used for cross-tool compatibility and performance comparisons.
- `project`: project-specific upstream tests, self-tests, and benchmarks; used for adaptation status and regression tracking, not cross-tool ranking.

When adding a suite file, set `layer` to `shared` or `project`. Results reference the suite through `suite_id` and `suite_version`.

### Submit test results

1. Copy `data/environments/_template.yaml` and `data/results/_template.yaml`.
2. Save environment and result records under `data/environments/` and `data/results/`.
3. Choose a path in the [result guide](data/results/README.md). For a tool-driven application outside a suite, omit the binding. For a suite-driven run, identify the published suite, version and workload or compatibility case. Use the [suite guide](data/suites/README.md) for measurement requirements.
4. Record what software was run in `software`, the observed behavior in `outcome` and `summary`, supporting data in `metrics` and `evidence`, and the attribution in `result_source`.
5. Give each result a unique ID. Link corrections to the current record with `supersedes` and preserve the old file.
6. Publish large files through GitHub Releases or object storage and provide a stable URL and SHA-256.
7. Run local checks:

```bash
python3 -m pip install -r requirements.txt
python3 scripts/validate_data.py
python3 -m unittest discover -s tests -v
```

## Pull request checks

- Data files pass schema and reference validation.
- No restricted software, credentials, personal data, or unlicensed large files are included.
- Result source is correct.
- Each result is traceable to a version, environment, command, software run, and evidence.

Hosted CI validates data, runs tests and builds the page. The separate [K3 workflow](workloads/k3-ci.md) collects evidence on a dedicated board. Publish its results through the same contributor PR and review process.

For a new project, open a project submission issue or propose a profile. Ask upstream maintainers to check recommended revisions, builds and acceptance criteria. Link reproducible defects to the upstream issue tracker and obtain permission before attributing a confirmation to a maintainer.
