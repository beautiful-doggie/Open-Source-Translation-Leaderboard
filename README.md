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

Every project card has a **Submit result** link. [Tool-driven submissions](data/results/README.md) can document an extra application without changing suite coverage. [Suite-driven submissions](data/suites/README.md) use a fixed list of cases. The page shows compatibility, performance, stability, adaptation and application coverage separately. Only comparable shared workloads receive metric ranks. There is no overall score.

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

## Validate and preview locally

```bash
python3 -m pip install -r requirements.txt
python3 scripts/validate_data.py
python3 -m unittest discover -s tests -v
python3 scripts/build_site.py --output-dir _site
python3 -m http.server 8000 --directory _site
```

See [CONTRIBUTING.md](CONTRIBUTING.md) to add project records and test results.
