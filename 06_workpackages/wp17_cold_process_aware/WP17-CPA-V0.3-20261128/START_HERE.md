# WP17-CPA V0.3｜工作包入口

状态：RESEARCH_DESIGN_CANDIDATE / NOT_FROZEN / NO_P0_AUTHORIZATION / NO_FIT

## 当前唯一推荐阅读
1. RESEARCH_DESIGN_AND_EXPERIMENT_MATRIX_V0.3.md
2. EXPERIMENT_MATRIX_V0.3.csv
3. RAFT_REENTRY_PLAN_V0.1.md

## 研究设计摘要
- 内容一：多尺度低温物理过程量化+96h历史/24h Oracle未来状态序列+共享时序编码器。状态编码不是静态拼接Fit。
- 内容二：只保留连续严重度逐预测时刻加权；不做二元寒潮权重Fit。
- 内容三：B0历史时间位置保留、多尺度历史tokens、未来96时刻Query Cross-Attention；低温状态条件化历史选择和目标专属FiLM动态响应。
- 第一阶段：D、D+S、W各Seed42/3407，共6个新增Fit；E0复用。
- 第二阶段：只有D+S与W均有稳定增益才做D+S+W，额外2 Fit。
- RAFT未放弃，后置到低温感知基线稳定后，开展faithful与cold-aware retrieval的独立对照。

## 禁止事项
本工作包不是冻结协议，不授权P0/P1/Fit/Test。旧WP17 V0.2.2的14-Fit矩阵和P0任务书已被本版取代，严禁执行旧P0任务书。收到研究者确认后再准备P0任务书和唯一协议。
Final Test 2022-12-20至12-31持续SEALED。
