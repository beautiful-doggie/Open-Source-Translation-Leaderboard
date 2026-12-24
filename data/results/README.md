# Share an app run

SpacemiT stores each test result in a YAML file whose filename matches its `id`. If you ran an application or guest software on a real K1/K3 board, share what happened. Open a [result submission](https://github.com/beautiful-doggie/Open-Source-Translation-Leaderboard/issues/new?template=result-submission.yml), then copy `_template.yaml` and replace every placeholder with observed values.

- Each result records the `software` that was run, its `test_type`, `outcome`, and a `summary` describing the observed behavior.
- Performance benchmarks are optional. A contribution can be an application run on K1/K3 with an effect description and supporting logs, metrics, or other evidence.
- Put quantitative supporting data in `metrics` and stable evidence links with SHA-256 checksums in `evidence`.
- `result_source` has two values: `upstream-repository` and `contributor`.
- Upstream-published results from READMEs, benchmark documents, or releases are recorded directly with `result_source: upstream-repository`.
- Developer pull request results are recorded with `result_source: contributor` once the pull request is accepted and merged.
- Do not commit large logs. Provide a stable link and SHA-256 checksum.

Do not overwrite historical results. Submit corrections as new records and preserve the differences.

## How results are counted

- Set `contribution_path: app-run` to share an application run outside a published suite. Leave the suite fields out.
- Set `contribution_path: test-suite` to run a published test suite. Include `suite_id`, `suite_version` and exactly one of `workload_id` or `case_id` (compatibility only). Either ID refers to an entry's `id` in the manifest.
- Record `software_version` separately from the translator's `project_version`. Use `"unknown"` for an unpublished upstream version. Quote dates, versions and checksums. Use a registered environment on the same platform.
- Record build, installation, launch and smoke observations with `build`, `install`, `launch` and `smoke`. Update the project's board-specific local stage independently. An upstream result does not imply local testing.
- For stability, record `metrics.crashes`, `metrics.hangs` and `metrics.exceptions` as counts, including zeros, and explain anomalies in the summary. Preserve per-run evidence. Short tests describe only the observed runs.
- For shared performance runs, include `run_mode`, the fixed `input_sha256`, `warmup_count`, `repeat_count`, `aggregation`, numeric metrics and any required same-round native baseline. Publish raw samples, scripts and input references alongside the logs. Record CPU policy, thermal state and dependency versions in evidence and use a different environment ID if conditions change.

### Corrections and snapshots

Keep the previous file and add a new ID with `supersedes: previous-result-id` pointing to the current record for that case. Reviewers must check that this is still the current head before merge. Forks, cycles and references across snapshots fail validation. Test dates and scores never select the winner.

Each snapshot fixes the translator, project version, board platform, guest ISA, suite and suite version. Within it, each manifest ID counts once. Extra applications use software, software version and test type as their key outside suites. The application count lists distinct tested software/version/guest combinations on the project and board. It has no inferred denominator.

| Dimension | Planned | Measured | Passed |
| --- | --- | --- | --- |
| Compatibility | All compatibility cases | pass, partial, fail | pass |
| Performance | All performance workloads | pass or partial with all required numeric metrics | pass with all required numeric metrics |
| Stability | All stability workloads | pass, partial, fail | pass |

Blocked, untested and absent cases remain planned. Use zero repeats when no run was attempted. The page separates passed/planned, tested/planned and passed/tested for compatibility. A dash means no denominator. Repeats and multiple metrics do not increase workload counts.

Only shared performance results from at least two tools receive ranks. Each metric is ordered separately within the same platform, guest ISA, suite version, workload, environment, software version, input and mode. Equal values share a rank. The contribution path and attribution do not affect ranking.
