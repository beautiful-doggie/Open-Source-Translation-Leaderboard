# K3 hardware runs

The hosted validation and Pages jobs build the leaderboard. The separate [K3 job](../.github/workflows/k3.yml) only collects artifacts. It is disabled until a board and protected runner are provisioned.

## Provision the board

1. Use a dedicated, resettable SpacemiT K3 running Linux with the board model in the device tree. Install a RISC-V compatible Actions runner and action runtime, Python 3.11+ and pinned versions of the dependencies in `requirements.txt`. Verify checkout and artifact upload on the runner before enabling schedules. Label it `self-hosted`, `linux`, `spacemit-k3`.
2. Restrict the runner group to the reviewed K3 workflow on main. Require reviewers and a main-only deployment policy on the `k3-hardware` environment. Do not expose an unrestricted self-hosted runner to public PRs. Run without repository write access or board credentials.
3. Register a real [environment](../data/environments/_template.yaml) including board revision, firmware, boot mode, chip, image, kernel, CPU extensions, memory, GPU/driver and pinned toolchain. Record the image digest, fixed CPU policy and thermal limits. Use a new ID for changed conditions.
4. Install the translator built from the pinned commit, dependencies, inputs and reviewed adapters outside the checkout. Keep the build receipt linking the binary digest to that commit. Keep the administrator-owned configuration at `/etc/spacemit/k3.json`. The job selects a profile by name. Commands never come from the request.

The following is a configuration example. Replace all sample paths, versions, limits and checksums with the installed values. The repeat settings here illustrate the format.

```json
{
  "environment_id": "k3-lab-01",
  "profiles": {
    "coremark": {
      "project_id": "craft64",
      "project_version": "c5f00583259f782a2a4b86e96718df333f25b247",
      "guest_isa": "aarch64",
      "suite_id": "craft64-aarch64-upstream",
      "suite_version": "c5f00583",
      "workload_id": "craft64-coremark",
      "software": "CoreMark",
      "software_version": "REPLACE",
      "run_mode": "jit",
      "input": "/opt/k3/seeds",
      "input_sha256": "REPLACE",
      "assets": {
        "/opt/k3/translated": "REPLACE",
        "/opt/k3/native": "REPLACE",
        "/opt/k3/bin/craft64": "REPLACE",
        "/opt/k3/guest/coremark": "REPLACE",
        "/opt/k3/rv64/coremark": "REPLACE"
      },
      "reset": ["/opt/k3/reset"],
      "translated": ["/opt/k3/translated", "/opt/k3/seeds"],
      "native": ["/opt/k3/native", "/opt/k3/seeds"],
      "warmup_count": 1,
      "repeat_count": 3,
      "aggregation": "median",
      "governor": "performance",
      "max_start_millicelsius": 50000,
      "timeout_s": 300
    }
  }
}
```

The reset adapter must restore the clean test state, set the frequency policy, quiesce background jobs and check dependencies. Each command runs in a separate empty directory with a minimal PATH. Use absolute executable paths. Adapters must preserve raw samples, screenshots or other products there, exit nonzero on errors, and write a nonempty JSON object to `metrics.json` for each performance sample including warmups. Use a native adapter when the manifest requires it. Keep the same inputs for both modes. Preserve per-sample files to assess variation and avoid inferring long-term reliability from short runs.

## Run and publish

Set repository variables `K3_WEEKLY_PROFILE` and `K3_WEEKLY_REQUEST` (a tracking issue URL), then set `K3_ENABLED=true`. The weekly job runs Monday at 02:17 in Shanghai. For an approved request, dispatch on main with the installed profile and its issue or PR URL. The request URL provides provenance only.

The collector verifies the active manifest and input hashes, runs serial warmups and measurements, records CPU frequency, governor, temperatures, elapsed time, load, exit status, stdout and stderr, and writes `SHA256SUMS`. A failed sample stops execution and preserves prior evidence. Investigate failures before interpreting results. Do not count unfinished repeats as completed.

Download the workflow artifact and verify it with `sha256sum -c SHA256SUMS`. Review the command, pinned assets, image, runner, job and request in `run.json` and the sample logs. Remove sensitive data before publishing, regenerate checksums if needed and use a durable evidence URL. Submit a [result PR](../CONTRIBUTING.md#submit-test-results) with the observed outcome, actual repeat count, aggregation method, measured metrics, evidence and `result_source: contributor`. Only merged records appear on the published page.
