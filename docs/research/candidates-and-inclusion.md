# 候选项目调研与榜单纳入规则

调研基准日期：2026-12-17  
状态：公开仓库初步调研；不是完整普查，正式纳入前需重新核对上游信息。

## 1. 调研口径

本榜核心对象是：**在 RISC-V Linux 或 RISC-V 平台上，运行/翻译其他指令集客体程序的开源软件**。重点是客体 ISA → RISC-V 主机的方向，尤其用户态动态二进制转译；通用模拟器、完整系统/UEFI 运行方案和研究原型可列为独立类别。


## 2. 候选项目长名单

### A. Linux 用户态转译候选

| 项目 | 官方仓库 | 转译方向/运行形态 | 公开维护迹象 | K1/K3 可测性初判 | 建议状态 |
|---|---|---|---|---|---|
| Box64 | [ptitSeb/box64](https://github.com/ptitSeb/box64) | x86-64 Linux 用户态 → RV64 等主机；支持动态重编译 | 上游 README 明确列出 RV64；仓库有持续维护活动 | 高：先核实版本、ISA/ABI 和板端依赖；公开出现的 K1/K3 对比需独立复测 | 首批正式实测候选 |
| Felix86 | [OFFTKP/felix86](https://github.com/OFFTKP/felix86) | x86 / x86-64 Linux 用户态 → RISC-V；JIT | 上游持续维护；README 描述 RISC-V、向量扩展和 RVA23 支持；存在[兼容性列表](https://github.com/felix86-emu/compatibility-list) | 中高但需分板核实：K3 可优先验证；K1 必须先检查真实扩展需求，不能由“RISC-V 支持”直接推断 | 首批正式实测候选；按 x86 与 x86-64 分项 |
| CRaft64 | [Kingfish404/craft64](https://github.com/Kingfish404/craft64) | AArch64 Linux 用户态 → RV64；JIT/解释器运行方式 | README 有较完整能力说明和 K1/K3 测试表；仓库近期有维护活动 | 高：存在上游公开 K1/K3 数据线索；数据仍需确认提交、脚本、环境并复测 | 首批复核和实测候选；单独 ARM64 赛道 |
| SW Rosetta | [abadr99/sw_rosseta](https://github.com/abadr99/sw_rosseta) | README 描述 x86 → RV 的静态/动态二进制翻译，并有回归测试 | GitHub 页面显示 2026 年仍有提交；须进一步核实发布与维护计划 | 未知至中：可先尝试构建和最小转换；关键是确认输出物是否能在 K1/K3 上运行、支持何种 guest 和 ABI | 观察候选；完成运行闭环前不排名 |
| xtor | [chrinovicmu/xtor](https://github.com/chrinovicmu/xtor) | x86-64 → RISC-V 动态二进制转译 | 页面显示 2026-12-03 有提交；当前未见公开 Release，规模较小 | 未知至中：先核实最低 ISA、构建方式、guest 样例和板端运行闭环 | 观察候选；Smoke 通过后再评估 |
| oxtra | [oxtra/oxtra](https://github.com/oxtra/oxtra) | x86-64 → RV64；实验性动态二进制翻译 | README 明确写明当前不再积极维护；只支持有限 x86 指令和静态链接程序，不支持常见 glibc | 低至中：可用项目自带静态样例/回归测试做有限验证；不能据此声称通用应用兼容 | 历史/研究观察项，不进常规综合榜 |

### B. 独立系统类别

| 项目 | 官方仓库/资料 | 转译方向/运行形态 | 维护迹象 | K1/K3 可测性初判 | 榜单处理 |
|---|---|---|---|---|---|
| Bifrost | [MobtgZhang/Bifrost](https://github.com/MobtgZhang/Bifrost) | README 描述 Windows x86-64 运行环境和 RISC-V64 后端，采用 UEFI/系统启动路径；不同于普通 Linux 用户态转译 | 页面显示 2026-03 有提交；README 路线图仍列有进行中/计划中阶段 | 低/未知：需验证 K1/K3 的固件、UEFI 启动链、宿主系统和后端实现，不能仅凭架构表认定可启动 | 独立 Windows/UEFI 观察赛道，不进 Linux 用户态榜 |

本清单不把 GitHub Star 或搜索排序当作项目质量。维护状态是按调研日期的公开迹象作出的暂定标签；应在纳入或每次更新时复核 Release、提交、Issue 和文档。

## 3. 方向相反或不符合核心范围的项目

| 项目 | 为什么不进本榜核心赛道 |
|---|---|
| [lmcad-unicamp/riscv-sbt](https://github.com/lmcad-unicamp/riscv-sbt) | README 描述将 RISC-V 程序翻译到 x86/ARM，方向是 RISC-V → 其他主机 |
| [larkmjc/rv8](https://github.com/larkmjc/rv8) | 在 x86-64 上模拟 RISC-V，方向相反 |
| [ria-jit/ria-jit](https://github.com/ria-jit/ria-jit) | 描述为 RISC-V 代码在 x86-64 上动态翻译，方向相反 |
| [FEX-Emu/FEX](https://github.com/FEX-Emu/FEX) | 主要方向是 x86/x86-64 → ARM64；不是 RISC-V 主机方案 |

若新证据显示这些项目增加了客体/主机后端，应按实际版本和运行路径重新分类，而不是永久排除。

## 4. 纳入规则

### 4.1 项目目录门槛

进入候选项目目录须满足或明确标记以下信息：

1. 有公开代码仓库或明确的开源发布来源；记录许可证。许可证不明时列为待核实，不标作已确认开源。
2. 项目确实执行、转换或模拟其他 ISA 的程序；只做反汇编、编译后端、源代码转换或 RISC-V ISA 自测不算。
3. 记录输入 ISA → 输出/宿主 ISA、位宽、操作系统 ABI 和运行形态（Linux 用户态、完整系统、Windows/UEFI、静态翻译等）。
4. 记录官方仓库、文档来源、最近核查日期、维护状态依据和当前证据等级。
5. 维护状态可以是活跃、低频、停止维护、研究原型、未知；项目停止维护不自动从历史目录删除。

### 4.2 K1/K3 实测榜门槛

某个“项目 × 设备 × 运行模式”的结果进入对应实测榜，必须满足：

1. 在真实 K1 或 K3 设备上运行；
2. 项目版本/commit、板卡/芯片、固件、系统/内核、关键扩展、依赖、配置和运行方式可追溯。
3. 有可复现 guest 程序、固定输入和明确通过标准；兼容性结果提供逐项状态，性能结果提供原始样本与统计方法。
4. 测试日志/结果文件与提交记录对应；对闭源或授权测试遵守许可，不能分发受限软件文件。
5. 结果标记来源和审核状态；上游/社区自报可在独立栏目展示，但未复核数据不混入 SpacemiT 实测排序。


## 6. 排名与比较资格

- **兼容性**：相同测试集版本和判定规则才汇总。分别报告 `pass / tested`、partial/fail/untested 和覆盖范围。
- **性能**：只有同设备、同 workload/输入/应用版本、同运行模式、可比系统条件才进入同一排序组。显示原始单位和重复样本；必要时还可显示相对 native 的倍率，但必须明确基线版本。
- **适配状态**：构建、安装、依赖和启动阶段独立展示，不与运行性能打分合并。
- **维护活动/PR/Star**：仅为项目目录元信息。榜单仓库的 PR 是社区贡献路径；上游 PR 可作为协作链接，均不作为技术成绩。
- **总分**：首期不设综合分。未来如提出综合分，必须有公开提案、可复现公式、权重理由、版本变更记录和社区反馈周期。

## 8. 主要来源链接

- [Box64 README](https://github.com/ptitSeb/box64)
- [Felix86 README](https://github.com/OFFTKP/felix86)；[Felix86 compatibility-list](https://github.com/felix86-emu/compatibility-list)
- [CRaft64 README](https://github.com/Kingfish404/craft64)
- [SW Rosetta](https://github.com/abadr99/sw_rosseta)
- [xtor](https://github.com/chrinovicmu/xtor)
- [oxtra README](https://github.com/oxtra/oxtra)
- [Bifrost](https://github.com/MobtgZhang/Bifrost)
- [反向方向示例：riscv-sbt](https://github.com/lmcad-unicamp/riscv-sbt)、[rv8](https://github.com/larkmjc/rv8)、[ria-jit](https://github.com/ria-jit/ria-jit)
