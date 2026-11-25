# WP11-RUN 正式执行工作包 V1.1

**研究方向：** RAFT 赤峰 H96 完整复现与训练配置优化  
**依据：** WP11 V1.0 及其已完成的 WP11 审计包  
**工作位置：** 当前 Codex 工作窗口、当前 RAFT 工程工作区  
**本轮授权范围：** Runner 实现 + 真实 Train-only Dry-run + 第一批 12 项正式拟合（有条件授权）  
**Final Test：** SEALED

## 本包用途

本包承接已验收的 `WP11_20261123.zip`，不重新执行 WP0–WP8，不重新构建步长 1 索引，不重新做 596,971,489 个 Query–候选掩码组合的全量审计。

本轮只完成：

1. 正式训练 Runner；
2. Train-only 真实数据 Dry-run；
3. Dry-run 全部通过后，交付命令，由研究者启动第一批 12 项正式拟合；
4. 第一批完成后形成科研审阅包并停止。

## 必读顺序

1. `01_WP11_RUN_PROTOCOL_V1.1.md`
2. `02_CODEX_TASKBOOK_WP11_RUN_V1.1.md`
3. `04_FIRST_BATCH_12_FIT_IDS.csv`
4. `05_RUN_ACCEPTANCE_CHECKLIST.csv`
5. `06_FIRST_BATCH_CONFIG.yaml`
6. `07_EPOCH_LOG_SCHEMA.csv`
7. `08_OUTPUT_SCHEMA.md`
8. `03_CODEX_EXECUTION_PROMPT.txt`

## 核心边界

- 第一批仅为 `lr=0.0001` 的 12 个 Fit ID。
- 训练：L720、H96、stride=1、Batch=32、drop_last=False、10 Epoch。
- Train Query：24,433；每 Epoch 764 次更新；每 Fit 7,640 次更新。
- 训练检索：Train-only 全候选 Pearson、原版 Top-m=20、原版重叠屏蔽。
- Ordinary Val：68 个每日 23:45 Query。
- Cold-Val：3 个每日 23:45 Query；仅作为 C 检查点及寒潮专项评价依据。
- Final Test：不读取、不构造索引、不检索、不评价。
- 第一批完成后停止；`lr=0.001`、`lr=0.01` 的另外 24 项仍需研究者审阅后另行批准。
- R1-A、WP10、WP11 历史资产不得覆盖。

## 当前 WP11 基准资产

输入工作包：`WP11_20261123.zip`  
SHA256：`ecf9c87e396ae30db2c881c8d3658109605e9d91e7f9e57a9d234f2598ab1786`

固定上游 Commit：`bfe2320f5d719d1e2a024330de3410b370bbb2a9`

WP11 关键身份哈希（必须与本地实际文件核验）：

- `WP11_CANDIDATE_CONFIGS.yaml`: `6a4a97880cf46eccc3c933dbe810f6fbe16d7bc838e5585629e7084485289c31`
- `WP11_CANDIDATE_TASK_REGISTRY.csv`: `b5fddb07937aefaf15ed64e378bdc9a7834ecb3dc38e0844e96bed6704369d0e`
- `TRAIN_QUERY_STRIDE1_INDEX_L720.csv`: `a6ed5b5118eab61175e56e84a8bbf0935c6df311a8b1732e7af8358bf1d39f22`
- `MEMORY_BANK_STRIDE1_INDEX.csv`: `882669ad769e7a911cef7aba5489940d4173ddf2db96d371e1789325adc448ce`
- `wp11_runner.py`: `38be7b954673cffd0e3d40ab3e2b32c1c7aebb9a1448bbd2c48b982a20960bd0`

**重要：** 上述哈希是本次对话收到的 WP11 ZIP 内实物文件哈希。Codex 必须对当前工作区文件重新计算并比对；不得仅相信本清单。

V1.1 执行方式为 MANUAL_LAUNCH_REQUIRED。Codex 仅办理 P0–P3，不调用正式入口。
