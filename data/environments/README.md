# 测试环境记录

进迭时空将每个实际测试环境保存为一个 YAML 文件，文件名与 `id` 一致。请复制 `_template.yaml` 后填写真实信息，不要覆盖或复用已经发布的环境 ID。

环境必须能够区分进迭时空 K1 与 K3，并记录板卡、固件、系统、内核、CPU 扩展、内存和工具链。

当前已登记 `k3-craft64-upstream.yaml`，内容来自 CRaft64 上游公开 benchmark 文档；K1 完整环境字段仍待 [贡献任务](../../CONTRIBUTING.md) 补齐。
