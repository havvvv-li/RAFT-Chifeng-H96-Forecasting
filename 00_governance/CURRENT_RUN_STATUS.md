# 当前运行事实

核验日期 2026-11-25（香港时区）。本机 Win32_Process 查询未发现匹配 RAFT 的正式拟合 Python Runner。此结论针对当前机器和检查时点。

| 任务 | 核验结果 | 证据入口 |
|---|---|---|
| R1-A | 48 份完成回执，旧 WP9 原审计记载均到 Epoch 10 | 历史证据索引中的 `TASK_RECEIPT.json`、`R1A_CONVERGENCE_AUDIT.md` |
| WP11 第一批 | 12 份完成回执，均到 Epoch 10，lr 0.0001 | `FIT_RECEIPT.json`、`epoch_log.csv`；早期 checkpoint 序列化问题与恢复见 `FIRST_FIT_RECOVERY` |
| WP14 V1.1.2 | 9 份完成回执，均到 Epoch 20；历史选择 B0 | `COMPLETE.json`、`EPOCH_LOG.csv`、`SELECTION.json` |
| WP15-A | 冻结诊断完成 | `COMPREHENSIVE_RESEARCH_DIAGNOSTIC_REPORT.md` |
| WP15-B V1.1 | 准备版本归档，旧入口停用 | V1.1 `START_HERE.md` |
| WP15-B V1.2 | 工程准备，10 Fit 冻结，指定正式输出目录不存在，实际 0 Fit | `REAL_READ_ONLY_RECEIPT.json` 及 `FIT_REGISTRY.csv` |

当前任务仅仓库初始化和迁移。未因归档重训、重测、重新预测或解封。V3.1 Final Test 2022-12-20 至 12-31 为 SEALED；既有时间几何为元数据。历史实验数据口径按各自协议解释。

## 2026-11-26 · WP-GITHUB-INIT-SYNC

本机核验 WP15-B V1.2 无匹配训练进程，正式输出目录不存在，0/10，LAST 检查点 0。冻结 release SHA 与绘图输出合同一致。接续没有重新执行 WP15-B 准备、训练或真实预测；Final Test SEALED。[机器回执](SYNC_RUN_STATUS.json)。
