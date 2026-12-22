# 进迭时空开源转译天梯榜

[English](README.md)

进迭时空建设并维护本仓库，收录面向 RISC-V 的开源转译软件档案，以及它们在进迭时空 K1、K3 上的测试环境、测试集、结果和证据。软件源码和上游测试由各自项目维护；本仓库负责整理项目资料与可追溯的测试记录。

查看 [K1/K3 性能榜单](https://beautiful-doggie.github.io/Open-Source-Translation-Leaderboard/)。页面由本仓库 YAML 数据自动生成；无结果的项目会列出对应的数据贡献任务。

## 收录的软件

| 软件 | 来宾 ISA → 主机 ISA | 运行形态 | 上游维护状态 | 上游 |
| --- | --- | --- | --- | --- |
| [Felix86](https://github.com/felix86-emu/felix86) | x86、x86-64 → RV64 | Linux 用户态 JIT | 活跃 | [仓库](https://github.com/felix86-emu/felix86) · [兼容性列表](https://github.com/felix86-emu/compatibility-list) |
| [Box64](https://github.com/ptitSeb/box64) | x86-64 → RV64 | Linux 用户态动态转译 | 活跃 | [仓库](https://github.com/ptitSeb/box64) |
| [CRaft64](https://github.com/Kingfish404/craft64) | AArch64 → RV64 | Linux 用户态 JIT 与解释器 | 活跃 | [仓库](https://github.com/Kingfish404/craft64) |

## 测试结果

CRaft64 上游在 SpacemiT K3 上公开了 CoreMark、Embench-IoT 和 UnixBench 数据。对应记录位于 [`data/results/`](data/results/)，并链接到固定 commit 的上游 benchmark 文档。

## 仓库内容

- [`data/projects/`](data/projects/)：进迭时空维护的软件档案、支持的来宾 ISA、运行形态及上游来源。
- [`data/platforms/`](data/platforms/)：K1、K3 平台定义。
- [`data/environments/`](data/environments/)：板卡、系统、内核和工具链环境记录。
- [`data/suites/`](data/suites/)：版本化测试集定义。
- [`data/results/`](data/results/)：逐条保存的结构化测试结果。
- [`data/evidence/`](data/evidence/)：测试证据索引、稳定链接和 SHA-256 校验信息。
- [`workloads/`](workloads/)：按来宾 ISA 整理的上游测试引用、执行配置和必要适配说明。
- [`schemas/`](schemas/)：项目、平台、环境、测试集和结果的数据格式定义。
- [`scripts/validate_data.py`](scripts/validate_data.py)：检查仓库结构化数据和引用关系。
- [`scripts/build_site.py`](scripts/build_site.py)：生成静态性能榜单页面。

## 数据校验与本地预览

```bash
python3 -m pip install -r requirements.txt
python3 scripts/validate_data.py
python3 -m unittest discover -s tests -v
python3 scripts/build_site.py --output-dir _site
python3 -m http.server 8000 --directory _site
```

欢迎通过 [贡献指南](CONTRIBUTING.md) 了解如何补充档案和提交测试记录。
