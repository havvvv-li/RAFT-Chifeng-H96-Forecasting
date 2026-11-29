# WP17-R1 V1.0｜输出、验收与科研归档合同

## 1. 唯一输出目录

10_experiments/WP17-R1/V1.0/SPLIT_V3.1/

源码与测试：
- 07_src/wp17_r1_diagnostic/
- 09_tests/wp17_r1_diagnostic/

图件：
- 12_figures/wp17_r1_diagnostic/V1.0/

工作包和协议固定保留于：
- 06_workpackages/wp17_cold_process_aware/WP17-R1-V1.0-20261129/

不得写入或修改WP17 V1.0六Fit目录，不得覆盖WP17 Release。

## 2. 必须交付文件

### 资产/模型绑定
- R1_BINDING_RECEIPT.json：Input HEAD、WP17 Fit IDs、Checkpoint SHA、数据SHA、源码SHA、环境、读取范围。
- CHECKPOINT_REPRODUCTION.csv：两个Seed×C/V槽×Wind/PV/Load×日期，差值和复现PASS/BLOCKED。
- SOURCE_FIELD_IDENTITY.csv：天气/日历字段名、单位、源字段、原生频率、可用性、证据路径。

### 固定Checkpoint机制
- PATH_INTERVENTION_METRICS.csv：Seed/slot/condition/domain/date/target/metrics。
- PATH_INTERVENTION_POINTWISE.npz：只含开发Val逐点预测和必要状态输出。
- PATH_HOOK_ASSERTIONS.json：Q_OFF/FILM_OFF/QF_OFF的精确零值、恒等、Attention不变等断言。
- FIXED_C_PROBE.csv：C/V、Seed、T*基准与Z Probe逐状态指标、样本数。
- FIXED_PROBE_TIME_INDEX.csv：唯一Train时间戳映射、去重和输入边界。
- ATTENTION_LAG_SUMMARY.csv：逐目标/Lead/日期的scale、token enrichment、entropy、有效Token、实际lag分布。
- STATE_RESPONSE_ERROR_LONG.csv：目标/日期/时段/状态层误差、水平—中心分解。
- LOAD_2022-12-14_ROOT_CAUSE.md：12月14日数据质量、Load曲线、候选原因、证据与未决事项。

### Train-only检索
- RETRIEVAL_QUERY_LOCK.json：Top-K/权重/候选身份锁定及SHA。
- RETRIEVAL_TOPK_LONG.csv：逐Query/目标/视角/候选池/K/候选ID/日期/时间/分数/秩/权重。
- RETRIEVAL_SUPPORT_SUMMARY.csv：候选池规模、日期、事件段、重叠、多样性、Value分歧。
- RETRIEVAL_VALUE_METRICS.csv：锁定后Value评价、lag96、E0、Top-K结果。
- RETRIEVAL_NEGATIVE_CONTROLS.csv：Random与Key-Value mismatch。
- RETRIEVAL_LOAD_DROP_SUPPORT.csv：Load候选Value对下降/Ramp/谷值的覆盖。
- RAFT_REENTRY_DECISION.md：SUPPORT_PRESENT/CONDITIONAL/INSUFFICIENT及证据。

### 通用交付
- R1_REPORT.md：完整科研报告，结论逐项对应假设和证据。
- FIGURE_MANIFEST.csv。
- SHA256_MANIFEST.txt。
- CODEX_RECEIPT.json。
- TEST_MATRIX.csv。

不适用或无法访问的文件必须在回执标记N/A/BLOCKED及原因，不得生成空文件冒充完成。

## 3. 核心验收

### Checkpoint复现
- C.pt/V.pt与归档预测在预注册容差内；
- 输入、归一化、Checkpoint SHA和模型源码完全绑定；
- 失败则不做路径干预。

### 严格干预
- Q_OFF q_condition严格为零；
- FILM_OFF gamma/beta严格为零且FiLM为恒等；
- QF_OFF双路径均关闭；
- FILM_OFF Attention与BASE一致；
- state_dict前后SHA相同；
- 所有hook清理；
- optimizer_updates=0、backward_calls=0。

### Probe
- 每个可由完整L720历史支持的Train目标时间戳只出现一次，共32304条（t=720…33023）；
- Train-only拟合、Val只评价；
- T*与Z使用相同Train样本/同一固定Probe方法；
- 所选Lead未来扰动不改变对应Z_t；
- 不使用ECF/GB。

### 检索
- 候选严格32209 Train窗口；
- 每个候选Key+Value完整位于Train；
- 7个Query，Cold五日/Aux两日分开；
- 两类候选池独立统计；
- Query未来真实功率不参与排序；
- 未来真值扰动测试不改变Top-K；
- 检索结果锁定后才可Value评价；
- 无Val/Test入库；
- Random与Key-Value mismatch负对照可复现。

### 全局权限
- 新Fit=0；
- backward=0；
- Optimizer updates=0；
- Checkpoint selection=0；
- Final Test payload reads=0；
- Final Test=SEALED；
- WP17 V1.0冻结源码/数据/Checkpoint/Release无改动。

## 4. 独立复算和科研纪律

所有汇总表必须能由逐点数组、候选表或脚本独立复算。保存完整注册Seed，不择优。Cold-Val五日不得当成五个独立事件；Val-Aux两日单列。对近零方差、稀疏状态层、缺失字段标NA并报告点数。Oracle天气标明离线条件。

## 5. 最终结论

R1只能给出：
- 表征是否可读；
- 条件路径依赖与输出响应；
- 12月14日负荷失配证据及未决；
- Train历史案例支持程度；
- 是否值得进入下一份RAFT协议设计。

不得给出“新模型性能提升”“显著性”“跨寒潮泛化”或“寒潮导致负荷变化”等超出证据的结论。