# SpacemiT Open-Source Translation Leaderboard

[中文](README.zh-CN.md)

SpacemiT maintains this repository to catalogue open-source software that translates non-RISC-V programs for RISC-V hosts, and to track test environments, suites, results, and evidence on SpacemiT K1 and K3. Upstream projects continue to maintain their own software and tests; this repository keeps project records and traceable test data.

View the [K1/K3 performance leaderboard](https://beautiful-doggie.github.io/Open-Source-Translation-Leaderboard/). The page is generated from repository YAML. Projects without results show their corresponding contribution task.

## Included projects

| Project | Guest ISA → Host ISA | Runtime model | Upstream maintenance | Upstream |
| --- | --- | --- | --- | --- |
| [Felix86](https://github.com/felix86-emu/felix86) | x86, x86-64 → RV64 | Linux userspace JIT | Active | [Repository](https://github.com/felix86-emu/felix86) · [Compatibility list](https://github.com/felix86-emu/compatibility-list) |
| [Box64](https://github.com/ptitSeb/box64) | x86-64 → RV64 | Linux userspace dynamic translation | Active | [Repository](https://github.com/ptitSeb/box64) |
| [CRaft64](https://github.com/Kingfish404/craft64) | AArch64 → RV64 | Linux userspace JIT and interpreter | Active | [Repository](https://github.com/Kingfish404/craft64) |

Project names, ISAs, runtime models, upstream maintenance information, and links are maintained in [`data/projects/`](data/projects/). Upstream-published results are recorded directly as results, and each result is marked either `Verified` (verified by SpacemiT) or `Unverified`. The CRaft64 K3 results currently recorded come from upstream documentation and are `Unverified`; independent SpacemiT K1/K3 board tests are still pending.

## Recorded results

CRaft64 has published CoreMark, Embench-IoT, and UnixBench data for SpacemiT K3. The records are in [`data/results/`](data/results/) and link to benchmark documents pinned to an upstream commit. They are recorded as actual results with `Unverified` status until SpacemiT verifies them.

## Repository contents

- [`data/projects/`](data/projects/): project profiles, guest ISAs, runtime models, and upstream sources.
- [`data/platforms/`](data/platforms/): K1 and K3 platform definitions.
- [`data/environments/`](data/environments/): board, OS, kernel, and toolchain records. The upstream-published CRaft64 K3 environment is recorded; complete K1 details remain to be contributed.
- [`data/suites/`](data/suites/): versioned test-suite definitions and upstream test entry points.
- [`data/results/`](data/results/): structured test results, currently including CRaft64's upstream-published K3 data. Independent SpacemiT results can be contributed later.
- [`data/evidence/`](data/evidence/): evidence indexes, stable links, and SHA-256 checksums.
- [`workloads/`](workloads/): upstream test references, run configurations, and minimal adapters by guest ISA.
- [`schemas/`](schemas/): data schemas for projects, platforms, environments, suites, and results.
- [`scripts/validate_data.py`](scripts/validate_data.py): validates structured data and references.
- [`scripts/build_site.py`](scripts/build_site.py): generates the static performance leaderboard.

## Validate and preview locally

```bash
python3 -m pip install -r requirements.txt
python3 scripts/validate_data.py
python3 -m unittest discover -s tests -v
python3 scripts/build_site.py --output-dir _site
python3 -m http.server 8000 --directory _site
```

See [CONTRIBUTING.md](CONTRIBUTING.md) to add project records and test results.
