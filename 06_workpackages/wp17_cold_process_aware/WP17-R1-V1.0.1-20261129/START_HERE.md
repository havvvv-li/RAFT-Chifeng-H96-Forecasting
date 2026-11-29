# WP17-R1 V1.0.1｜唯一入口

状态：METHOD_REVISION_APPROVED / PACKAGE_ARCHIVED / READY_FOR_EXECUTION_AUTHORIZATION / CODEX_EXECUTION_NOT_AUTHORIZED / NO_NEW_FIT / FINAL_TEST_SEALED
设计输入main HEAD：95a0af924d7d25be8a86fb387c3e382dc657418e

## 目标
在不新增正式Fit、不修改WP17 V1.0冻结资产的前提下，使用现有D+S C/V Checkpoint、预测和机制数组，完成固定Checkpoint机制诊断、历史轨迹Probe、能源响应失配诊断及Train-only检索支持审计，判断是否值得另行设计Cold-aware RAFT。

## V1.0.1三项方法修正
1. Probe：32304个唯一Train目标时刻；四组输入T*、S_t、Z_t、S_t+Z_t；24个过去6h/24h/48h/72h历史温度轨迹描述量；5折连续时间阻断、384槽embargo、Ridge alpha=1.0；不预测S_t自身。
2. D7：D7-WP17主视角为480×8连续状态序列，使用WP17 Train-only状态尺度和固定等权标准化均方距离；D7-WP14保留原20维温度摘要为历史对照；分别与D6比较，不叠加。
3. 执行：统一P0依赖重验、Hook严格关闭、Top-K先锁后评价、输出与验收。Codex获授权后在一个任务中P0→P1→P2→P3完成。

## 阅读顺序
1. RESEARCH_DIAGNOSTIC_PROTOCOL_V1.0.1.md
2. CHECKPOINT_DIAGNOSTIC_TASKBOOK_V1.0.1.md
3. TRAIN_ONLY_RETRIEVAL_SUPPORT_TASKBOOK_V1.0.1.md
4. OUTPUT_AND_ACCEPTANCE_CONTRACT_V1.0.1.md
5. FIGURE_CONTRACT_V1.0.1.md
6. CODEX_EXECUTION_PROMPT.md
7. METHOD_REVISION_AND_DECISIONS_V1.0.1.md
8. DIAGNOSTIC_REGISTRY_V1.0.1.csv、WORKPACKAGE_MANIFEST_V1.0.1.json、EXECUTION_AUTHORIZATION_V1.0.1.json、RAFT_REENTRY_GATE_V1.0.1.md

## 资产依据
开发数据：02_data/wp17_cpa_v1/PHYS_V31_DEVELOPMENT.npz。D+S C/V Checkpoint与机制数组：10_experiments/WP17-CPA/V1.0/SPLIT_V3.1/WP17CPA-V1-DS-S42/及S3407。E0/D/W比较预测和六Fit：10_experiments/WP17-CPA/V1.0/SPLIT_V3.1/。源码：07_src/wp17_cpa_v1/。WP14检索：07_src/historical/RAFT_CHIFENG_H96_LOCAL_R1A_20261123/WP12_PRE_WP14_V121_20261124/retrieval.py。P0报告：13_reports/wp17_cpa_v1/P0_20261128/P0_READONLY_AUDIT_REPORT.md。

## 阶段与权限
R1-DESIGN：已完成。R1-P0：本机资产/27项依赖/环境只读绑定，未授权未执行。R1-P1：固定Checkpoint复现、Hook、Probe、Attention、Load诊断，未授权未执行。R1-P2：Train-only D0-D6、D7-WP17、D7-WP14及Value审计，未授权未执行。R1-P3：独立复算、图件和RAFT re-entry，待P1/P2。

本轮只批准方法修订与工作包归档，不等于真实计算授权。Codex执行授权仍NOT_AUTHORIZED。永久边界：新Fit=0、训练=0、backward=0、Optimizer更新=0、Checkpoint重选=0、模型组合=0、Final Test载荷读取=0。WP17 V1.0源码/数据/Checkpoint/Release冻结。