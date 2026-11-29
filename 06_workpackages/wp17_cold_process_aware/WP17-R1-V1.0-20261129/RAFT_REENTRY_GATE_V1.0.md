# RAFT重新进入主线的决策门｜WP17-R1 V1.0

## 本文用途

本文件定义WP17-R1结果如何决定是否重新启动Cold-aware RAFT的协议设计。它不授权训练，也不把WP17结果直接转成RAFT模型结构。

## 需要同时回答的四个问题

1. 候选覆盖：Train是否有多个不同日期/低温过程的合法候选，而不是Top-K全来自同一相邻stride窗口簇？
2. Key相似：Power-only、天气、Calendar和连续低温状态分别能否找到合理候选？D7相对D6是否提供非冗余信息？
3. Value质量：相似Key对应的未来联合功率Value是否一致，是否包含类似的风电Ramp、光伏日照/过渡响应、负荷下降/谷值响应？
4. 迁移价值：Top-K Value是否优于lag96、E0、Random retrieval和Key-Value mismatch？目标专属结果是否不同？

## 允许的决策

### SUPPORT_PRESENT
多个非重叠Train案例支持困难Query；候选Value有可解释的一致性；D7或其他视角带来有意义的候选差异；检索-only Value在目标层面显示相对负对照的描述性价值。结论：建议另行制定Cold-aware RAFT正式协议。

### SUPPORT_CONDITIONAL
只对Wind/PV/Load中的部分目标、部分过程状态或部分候选池有支持；或Oracle天气/近期历史重叠贡献明显。结论：只建议目标专属或限定条件的RAFT设计，保留可靠性回退，不宣称统一检索有效。

### SUPPORT_INSUFFICIENT
候选池支持不足、Top-K主要由重叠窗口构成、Key相似但Value冲突、或Value不优于Random/mismatch。结论：暂缓RAFT拟合，优先解决历史样本覆盖、Value对齐或数据问题。

## 禁止的推论

- 七个Query不能代表七个独立低温事件。
- 五个Cold-Val日期是一个连续过程，不能做跨事件统计显著性。
- 两个Aux日期不是普通天气验证。
- Oracle-weather检索不是实际NWP业务预测。
- 一次支持审计不能证明RAFT跨年/跨事件泛化。
- SUPPORT_PRESENT只允许进入协议设计，不自动授权新模型工程、训练或Final Test。

## 关键研究含义

若D7能找到低温状态相似但D6找不到的案例，且Value确实相对一致，说明低温过程状态可能改善检索Key。
若D7 Key相似但Value分歧大，说明仅状态匹配不足，RAFT需要研究目标专属Value对齐、水平/幅值/相位兼容或低可靠性回退。
若候选池中根本缺少类似历史事件，则模型结构复杂化无法凭空创造历史知识，需要先讨论样本支持或合规数据增强。