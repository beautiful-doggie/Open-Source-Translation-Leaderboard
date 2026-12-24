# Test workloads

Workloads can include applications run through a translator as well as upstream regression tests, self-tests, and benchmarks. SpacemiT does not reimplement complete upstream test suites.

Workloads used by `shared` suites must be runnable by every translator in the same platform, track, and guest ISA. Project-specific upstream tests and benchmarks belong to `project` suites and are not directly compared across projects.

This directory contains the upstream references and run configuration used by SpacemiT:

- Upstream test repository and pinned version or commit
- Standard commands and environment-variable configuration
- Minimal adapters when required
- Minimal supplemental tests for gaps in upstream coverage

Mark supplemental tests as `supplemental` and record the reason, source, license, and checksum. Do not copy test files unless their license permits it.
