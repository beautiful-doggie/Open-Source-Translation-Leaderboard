# 进迭时空开源转译天梯榜

[English](README.md)

进迭时空建设并维护本仓库，收录面向 RISC-V 的开源转译软件档案，以及它们在进迭时空 K1、K3 上的测试环境、测试集、结果和证据。软件源码和上游测试由各自项目维护；本仓库负责整理项目资料与可追溯的测试记录。

查看 [K1/K3 榜单](https://beautiful-doggie.github.io/Open-Source-Translation-Leaderboard/)。页面由本仓库 YAML 数据自动生成；无结果的项目会列出对应的数据贡献任务。

## 收录的软件

| 软件 | 来宾 ISA → 主机 ISA | 运行形态 | 上游维护状态 | 上游 |
| --- | --- | --- | --- | --- |
| [Felix86](https://github.com/felix86-emu/felix86) | x86、x86-64 → RV64 | Linux 用户态 JIT | 活跃 | [仓库](https://github.com/felix86-emu/felix86) · [兼容性列表](https://github.com/felix86-emu/compatibility-list) |
| [Box64](https://github.com/ptitSeb/box64) | x86-64 → RV64 | Linux 用户态动态转译 | 活跃 | [仓库](https://github.com/ptitSeb/box64) |
| [CRaft64](https://github.com/Kingfish404/craft64) | AArch64 → RV64 | Linux 用户态 JIT 与解释器 | 活跃 | [仓库](https://github.com/Kingfish404/craft64) |

## 测试结果

CRaft64 上游在 SpacemiT K3 上公开了 CoreMark、Embench-IoT 和 UnixBench 数据。对应记录位于 [`data/results/`](data/results/)，并链接到固定 commit 的上游 benchmark 文档。

当前启用的测试集均为 `project` 层基线；`shared` 共享测试集将在同一赛道的公共用例清单确认后加入。

每个项目卡片都有 **Submit result** 入口。根据手头已有的测试选择参与方式。[分享应用运行结果（Share an app run）](data/results/README.md)可记录在 K1/K3 上运行过的软件、实际效果和证据。[运行测试集（Run a test suite）](data/suites/README.md)则按已发布的固定版本用例提交可比较的结果。页面分别展示兼容性、性能、稳定性、适配进度和应用覆盖。兼容性区分通过数/计划数、已测数/计划数和通过数/已测数。完整的性能测试会在条件一致的记录中显示奖牌和名次。UnixBench 使用 System12 指数作为主排名，Common9 和 Binary10 保留为辅助数据。只有一条符合条件的记录时获得金牌并列为第一名，不设综合分。

上游公开数据标记为 Upstream repository，开发者实测与真机 CI 结果经 PR 合并后标记为 Contributor。仓库校验与 [K3 真机采集](workloads/k3-ci.md)独立运行。K1 板端实测仍待开展。

## 仓库内容

- [`data/projects/`](data/projects/)：进迭时空维护的软件档案、支持的来宾 ISA、运行形态及上游来源。
- [`data/platforms/`](data/platforms/)：K1、K3 平台定义。
- [`data/environments/`](data/environments/)：板卡、系统、内核和工具链环境记录。
- [`data/suites/`](data/suites/)：版本化测试集定义，分为 `shared` 共享测试集和 `project` 项目自测集两层。
- [`data/results/`](data/results/)：逐条保存的结构化测试结果。
- [`data/evidence/`](data/evidence/)：测试证据索引、稳定链接和 SHA-256 校验信息。
- [`workloads/`](workloads/)：按来宾 ISA 整理的上游测试引用、执行配置和必要适配说明。
- [`schemas/`](schemas/)：项目、平台、环境、测试集和结果的数据格式定义。
- [`scripts/validate_data.py`](scripts/validate_data.py)：检查仓库结构化数据和引用关系。
- [`scripts/build_site.py`](scripts/build_site.py)：生成静态榜单页面。

## 贡献测试结果

手上有 K1/K3 的测试结果？[提交一条结果](https://github.com/beautiful-doggie/Open-Source-Translation-Leaderboard/issues/new?template=result-submission.yml)，然后选择适合的参与方式：

- **[分享应用运行结果（Share an app run）](data/results/README.md)**：记录运行了什么软件、哪些功能正常或异常，并附上证据。
- **[运行测试集（Run a test suite）](data/suites/README.md)**：按已发布的测试集版本运行指定 workload 或兼容性用例，提交可比较的数据。

数据格式和证据要求见[贡献指南](CONTRIBUTING.md)。要新增或更正项目资料，可[提交项目档案](https://github.com/beautiful-doggie/Open-Source-Translation-Leaderboard/issues/new?template=project-submission.yml)。
