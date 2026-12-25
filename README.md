# SpacemiT Open-Source Translation Leaderboard

[中文](README.zh-CN.md)

SpacemiT maintains this repository to catalogue open-source software that translates non-RISC-V programs for RISC-V hosts, and to track test environments, suites, results, and evidence on SpacemiT K1 and K3. Upstream projects continue to maintain their own software and tests; this repository keeps project records and traceable test data.

View the [K1/K3 leaderboard](https://beautiful-doggie.github.io/Open-Source-Translation-Leaderboard/). The page is generated from repository YAML. Projects without results show their corresponding contribution task.

## Included projects

| Project | Guest ISA → Host ISA | Runtime model | Upstream maintenance | Upstream |
| --- | --- | --- | --- | --- |
| [Felix86](https://github.com/felix86-emu/felix86) | x86, x86-64 → RV64 | Linux userspace JIT | Active | [Repository](https://github.com/felix86-emu/felix86) · [Compatibility list](https://github.com/felix86-emu/compatibility-list) |
| [Box64](https://github.com/ptitSeb/box64) | x86-64 → RV64 | Linux userspace dynamic translation | Active | [Repository](https://github.com/ptitSeb/box64) |
| [CRaft64](https://github.com/Kingfish404/craft64) | AArch64 → RV64 | Linux userspace JIT and interpreter | Active | [Repository](https://github.com/Kingfish404/craft64) |

## Test results

CRaft64 has published CoreMark, Embench-IoT, and UnixBench data for SpacemiT K3. The records are in [`data/results/`](data/results/) and link to benchmark documents pinned to an upstream commit.

Current active suites are `project` layer baselines. `shared` suites will be added once a common, versioned case list is approved for cross-tool comparison.

Every project card has a **Submit result** link. Choose the path that matches what you have ready. [Share an app run](data/results/README.md) to report software you have run on K1 or K3, with observed behavior and evidence. [Run a test suite](data/suites/README.md) to follow a published, versioned case list and contribute comparable results. Complete performance measurements receive a medal and metric rank within matching records. UnixBench uses its System12 index as the primary rank, while Common9 and Binary10 remain supporting data. A single eligible record receives the gold medal and first place; the page has no overall score.

Hosted checks build the site. The optional [K3 hardware workflow](workloads/k3-ci.md) collects evidence for review. K1 board results are still pending.

## Repository contents

- [`data/projects/`](data/projects/): project profiles, guest ISAs, runtime models, and upstream sources.
- [`data/platforms/`](data/platforms/): K1 and K3 platform definitions.
- [`data/environments/`](data/environments/): board, OS, kernel, and toolchain records.
- [`data/suites/`](data/suites/): versioned test-suite definitions separated into `shared` and `project` layers.
- [`data/results/`](data/results/): structured test results.
- [`data/evidence/`](data/evidence/): evidence indexes, stable links, and SHA-256 checksums.
- [`workloads/`](workloads/): upstream test references, run configurations, and minimal adapters by guest ISA.
- [`schemas/`](schemas/): data schemas for projects, platforms, environments, suites, and results.
- [`scripts/validate_data.py`](scripts/validate_data.py): validates structured data and references.
- [`scripts/build_site.py`](scripts/build_site.py): generates the static leaderboard.

## Contribute a result

Have a K1 or K3 result to share? [Open a result submission](https://github.com/beautiful-doggie/Open-Source-Translation-Leaderboard/issues/new?template=result-submission.yml) and choose one of these paths:

- **[Share an app run](data/results/README.md)** — report an application or software you ran, what worked, what did not, and link evidence.
- **[Run a test suite](data/suites/README.md)** — follow a published suite version and report its workload or compatibility case.

See the [contribution guide](CONTRIBUTING.md) for the result format and evidence requirements. To add or correct a project, [open a project submission](https://github.com/beautiful-doggie/Open-Source-Translation-Leaderboard/issues/new?template=project-submission.yml).
