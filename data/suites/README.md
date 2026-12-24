# Run a test suite

Use a published, versioned test suite to produce results that can be compared under the same cases and rules. Start by browsing the [suite definitions](./). When you have a K1/K3 run, [submit the result](https://github.com/beautiful-doggie/Open-Source-Translation-Leaderboard/issues/new?template=result-submission.yml) with its suite ID, version and workload or case ID.

## Test suite definitions

SpacemiT stores each versioned test suite as a YAML file. Every suite declares a `layer`:

- `shared`: a common suite for translators in the same platform, track, and guest ISA, used for cross-tool compatibility and performance comparisons. All translators in the comparison group use the same `suite_id` and `suite_version`; cases that cannot be run remain in the denominator as `blocked` or `untested`.
- `project`: a project-specific suite built from upstream regression tests, self-tests, or benchmarks. It records adaptation status, regressions, and version changes. Results are not used for cross-tool ranking unless the cases are explicitly included in a new `shared` suite version.

All active suites currently use the `project` layer; `shared` suites are added when a common, versioned case list is approved. Prefer existing upstream tests pinned to a fixed revision. Add a minimal `supplemental` test only when upstream coverage is insufficient.

Unused `_template.yaml` templates are excluded from data validation.

## Publishing a version

Give each file a unique `(id, version)` pair. Keep published definitions available for historical snapshots. Issue a new version when changing the list, inputs, metrics or acceptance criteria. A draft cannot receive results. Retired versions remain readable.

Set `project_id` only on project suites. Each workload has a unique `id` and a single `test_type`. Use separate IDs to test the same program in multiple dimensions. Mark fixed application cases with `application: true`. Shared workloads must pin software, software version, command and an input digest. Describe the expected outcome, partial and blocking criteria, dependencies and licensing. Stability requires a fixed repeat count. Shared performance also fixes warmups, repeats and aggregation.

A performance workload declares every metric needed to count a measurement. For example, a latency benchmark with a same-round baseline could use

```yaml
test_type: performance
warmup_count: 1
repeat_count: 5
aggregation: median
native_required: true
required_metrics:
  elapsed_ms: {unit: ms, direction: lower, native_key: native_ms}
  throughput: {unit: iter/s, direction: higher, native_key: native_throughput}
```

Use one workload for a benchmark that reports several indices. Each required metric has its own unit and direction. Keep the native measurements in the indicated keys alongside the translated values.
