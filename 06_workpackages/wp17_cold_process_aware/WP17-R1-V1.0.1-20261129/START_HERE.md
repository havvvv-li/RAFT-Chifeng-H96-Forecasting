# WP17-R1 V1.0.1｜唯一入口

状态：EXECUTION_AUTHORIZED / CODEX_READY_TO_RUN / NOT_STARTED / NO_NEW_FIT / FINAL_TEST_SEALED
设计基线Commit：95a0af924d7d25be8a86fb387c3e382dc657418e
授权基线main HEAD：543440581c946b8c945e2d02d5ccf96f649cec19
执行授权：EXECUTION_AUTHORIZATION_V1.0.1.json已记录研究者2026-11-29对P0–P3的明确批准。实际执行Input Commit以Codex启动时最新main HEAD为准。

## 目标
基于WP17-CPA V1.0已完成六Fit、D+S Seed42/3407 C/V Checkpoint、预测与机制数组，完成固定Checkpoint诊断、历史轨迹Probe、严格路径干预、能源响应失配诊断、Train-only历史检索支持审计、锁定后Value评价、独立复算与科研图件归档。

## 执行范围
P0资产绑定；P1 Checkpoint复现、严格Q/FiLM Hook、Train-only Probe、Attention滞后、状态误差分解和12月14日Load根因；P2 Train-only D0-D6、D7-WP17、D7-WP14、Top-K锁定、防泄漏、Value和负对照；P3独立复算、图件、报告、RAFT重入决策与GitHub归档。

## 阅读顺序
1. RESEARCH_DIAGNOSTIC_PROTOCOL_V1.0.1.md
2. CHECKPOINT_DIAGNOSTIC_TASKBOOK_V1.0.1.md
3. TRAIN_ONLY_RETRIEVAL_SUPPORT_TASKBOOK_V1.0.1.md
4. OUTPUT_AND_ACCEPTANCE_CONTRACT_V1.0.1.md
5. FIGURE_CONTRACT_V1.0.1.md
6. CODEX_EXECUTION_PROMPT.md
7. METHOD_REVISION_AND_DECISIONS_V1.0.1.md
8. DIAGNOSTIC_REGISTRY_V1.0.1.csv、WORKPACKAGE_MANIFEST_V1.0.1.json、EXECUTION_AUTHORIZATION_V1.0.1.json、RAFT_REENTRY_GATE_V1.0.1.md

## 永久边界
WP17正式新Fit=0；神经网络训练=0；backward=0；Optimizer更新=0；模型参数更新=0；Checkpoint重选=0；模型组合=0；Final Test载荷读取=0。固定Ridge Probe读出器拟合属于协议明确授权的诊断，不是WP17正式Fit或神经网络训练。Val未来真实功率仅允许在Top-K锁定及防泄漏测试通过后由独立评价入口读取。Final Test 2022-12-20至12-31持续SEALED。

## 阶段状态
R1-DESIGN：完成。R1-EXECUTION：已获研究者授权，等待Codex在本机启动；真实计算尚未开始。P0/P1/P2/P3尚未有本轮执行回执。Codex必须在一个任务周期内按P0→P1→P2→P3完成所有未被门禁阻断的工作，不得再次询问授权。
