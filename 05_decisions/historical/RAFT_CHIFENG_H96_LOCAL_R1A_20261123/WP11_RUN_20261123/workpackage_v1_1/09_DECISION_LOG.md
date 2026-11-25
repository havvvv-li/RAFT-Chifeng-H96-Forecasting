# WP11-RUN 决策记录

| 编号 | 决策 | 状态 |
|---|---|---|
| D01 | 继承已验收 WP11 stride=1 Train Query 与官方掩码，不重做 | 冻结 |
| D02 | 训练模式保留 Uni-Wind / Uni-PV / Uni-Load / Multi | 冻结 |
| D03 | L720/H96、m20、temperature0.1、periods{1,2,4} | 冻结 |
| D04 | Batch32、drop_last=False、10 Epoch、Adam/MSE/type1 | 冻结 |
| D05 | Train retrieval 每 Fit 预计算一次，10 Epoch 复用 | 冻结 |
| D06 | Train-only Phys 与 Train-only scaler | 冻结 |
| D07 | O 按 Ordinary normalized MSE；C 按 Cold normalized MSE；Final=Epoch10 | 冻结 |
| D08 | 真实 Train-only Dry-run 不执行 optimizer.step | 冻结 |
| D09 | Dry-run 通过后执行 lr=1e-4 的 12 个 Fit | 本轮条件授权 |
| D10 | 12 Fit 串行；任何关键错误停止整批 | 冻结 |
| D11 | lr=1e-3 与 1e-2 的后续 24 Fit 不在本轮授权内 | NO-GO |
| D12 | R1-B、R2、负对照、Final Test 不在本轮范围 | NO-GO / SEALED |
| D13 | 不新增 Ed25519、Windows 账号或复杂 ACL 依赖 | 冻结 |
| D14 | 不改 R1-A/WP8.2/WP9/WP10/WP11 原始资产 | 冻结 |

## 特别说明

本轮第一批只测试 LR=1e-4 下 stride=1 训练组织是否能恢复预测能力。该批次不能完成三种 LR 的全局比较，也不能据此宣称 LR=1e-4 已是最优。第一批结果审阅后，再决定是否批准后续两个 LR 组。

V1.1 执行方式为 MANUAL_LAUNCH_REQUIRED。Codex 仅办理 P0–P3，不调用正式入口。
