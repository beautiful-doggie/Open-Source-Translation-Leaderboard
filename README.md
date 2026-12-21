# SpacemiT 开源转译天梯榜

本仓库持续记录开源转译软件在 SpacemiT K1、K3 等真实 RISC-V 硬件上的兼容性、性能、稳定性和平台适配进展。各转译软件代码继续由其上游仓库维护；本仓库只维护项目档案、测试规则、测试资产引用、结构化结果和证据。

当前处于阶段一：规范、候选项目目录、数据模板、校验工具和社区贡献入口已建立，尚未发布任何 K1/K3 实测排名。

## 核心原则

- 结果必须来自真实 K1/K3 硬件，模拟 RISC-V 硬件不能代替板端测试。
- 兼容性、性能和稳定性分别展示，首期不发布跨 guest ISA 综合分。
- 优先级使用上游已有回归测试、自测程序和 benchmark，不重复维护核心测试程序。
- K1 与 K3 分别建档和比较；不同环境、版本或运行模式不混排。
- 来源等级与审核状态分离；审核状态只使用 `待核验`、`已核验`。
- 每条结果都保留版本、环境、命令、重复次数、原始证据和校验值。

## 项目文档

- [项目策划](docs/project-plan.md)：定位、合作机制、数据规则、仓库结构和路线图。
- [项目范围](docs/scope.md)：首期项目、评价维度、测试来源和排除项。
- [测试方法](docs/methodology.md)：上游优先原则、阶段推进和比较资格。
- [数据治理](docs/data-governance.md)：来源等级、审核状态、证据与更正规则。
- [维护者协作](docs/maintainer-collaboration.md)：低负担协作方式。
- [候选项目调研](docs/research/candidates-and-inclusion.md)：最终候选清单和纳入规则。
- [K1/K3 验证清单](docs/validation/k1-k3-checklists.md)：首批项目的逐项测试准备。

## 仓库结构

```text
docs/                     项目策划、规则和调研
data/projects/            项目和上游仓库档案
data/platforms/           K1/K3 平台定义
data/environments/        板卡、系统、内核和工具链环境记录
data/suites/              版本化测试集定义
data/results/             每条测试结果一个 YAML 文件
data/evidence/            证据清单、下载地址和 SHA-256
schemas/                  数据结构定义
workloads/                上游测试引用、执行配置和必要适配
scripts/                  数据校验与后续汇总/站点构建工具
tests/                    校验器与 Schema 自动化测试
.github/                  Issue、PR 模板和 CI 工作流
```

## 本地校验

```bash
python3 -m pip install -r requirements.txt
python3 scripts/validate_data.py
python3 -m unittest discover -s tests -v
```

贡献方式和提交要求见 [CONTRIBUTING.md](CONTRIBUTING.md)。
