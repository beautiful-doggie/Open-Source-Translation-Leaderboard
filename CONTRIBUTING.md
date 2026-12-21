# 进迭时空开源转译天梯榜贡献指南

感谢关注并参与进迭时空开源转译天梯榜。您可以补充项目资料、复跑上游用例或修正测试结果，无需修改转译软件源码。

## 当前待贡献任务

- [Box64：补充 K1/K3 RV64 Smoke 与 ctest 结果](https://github.com/beautiful-doggie/Open-Source-Translation-Leaderboard/issues/1)
- [Felix86：补充 K1/K3 RVV Smoke 与 FEX/Unit 结果](https://github.com/beautiful-doggie/Open-Source-Translation-Leaderboard/issues/2)
- [CRaft64：补齐 K1 环境与 K3 上游结果复现证据](https://github.com/beautiful-doggie/Open-Source-Translation-Leaderboard/issues/3)

## 可以提交什么

- 新增项目或项目档案更正
- 上游测试集、回归测试和 benchmark 的引用
- 进迭时空 K1/K3 真实板端的 Smoke、兼容性、性能或稳定性结果
- 复现结果、错误更正和证据补充
- 数据校验、文档和页面生成工具

## 提交原则

1. **真实硬件**：实测结果必须最终运行在进迭时空 K1 或 K3 上，不能以 QEMU 或其他模拟环境代替。
2. **上游优先**：测试程序优先引用上游已有测试及其固定版本，不直接复制维护上游测试代码。
3. **环境完整**：记录项目版本、板卡、固件、系统、内核、CPU 扩展、命令和依赖。
4. **证据可追溯**：提供稳定链接和 SHA-256；大型日志通过 Release 或对象存储发布。
5. **不混排**：K1/K3、guest ISA、运行模式和工作负载不同的数据不得合并排名。
6. **审核状态只有两档**：`待核验`、`已核验`。外部开发者提交的结果默认为 `待核验`；上游维护者直接提供或确认的内容直接标记为 `已核验`。

## 提交流程

### 补充项目

尚未收录的开源转译项目，可由进迭时空联系上游维护者推进收录，也欢迎项目开发者直接提交 Pull Request。当前已收录项目的缺失环境和测试数据，可优先认领上方任务。

1. 在 `data/projects/` 新增或更新一个项目 YAML。
2. 填写官方仓库、许可证、guest ISA、运行形态、维护状态和最近核查日期。
3. 无法核实的字段填写 `待核实`，不要猜测。

### 提测结果

1. 从 `data/environments/_template.yaml` 和 `data/results/_template.yaml` 复制。
2. 环境记录保存到 `data/environments/`，结果保存到 `data/results/`。
3. 每条结果使用唯一 ID，不覆盖历史结果。
4. 大体积文件发布到 GitHub Releases 或独立对象存储，在结果中填写链接和 SHA-256。
5. 运行本地校验：

```bash
python3 -m pip install -r requirements.txt
python3 scripts/validate_data.py
python3 -m unittest discover -s tests -v
```

## Pull Request 检查

- 数据文件通过 Schema 和引用关系校验。
- 没有提交受限软件、凭据、个人隐私或未经许可的大体积文件。
- 来源等级和审核状态填写正确。
- 结果可以定位到具体版本、环境、命令和证据。

进迭时空的 CI 只校验格式、字段、引用结构和示例规则，不自动判定技术结论或替代人工核验。
