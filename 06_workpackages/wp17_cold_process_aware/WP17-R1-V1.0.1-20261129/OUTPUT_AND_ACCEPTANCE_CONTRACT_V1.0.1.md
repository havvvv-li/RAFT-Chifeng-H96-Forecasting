# WP17-R1 V1.0.1｜输出、验收与科研归档合同

## 1. 唯一输出位置

结果：10_experiments/WP17-R1/V1.0.1/SPLIT_V3.1/  
源码：07_src/wp17_r1_diagnostic_v1_0_1/  
测试：09_tests/wp17_r1_diagnostic_v1_0_1/  
图件：12_figures/wp17_r1_diagnostic/V1.0.1/  
工作包：06_workpackages/wp17_cold_process_aware/WP17-R1-V1.0.1-20261129/

不得写入或修改WP17 V1.0六Fit目录，不得覆盖WP17 Release或冻结历史结果。

## 2. 必须交付

P0绑定：
- R1_BINDING_RECEIPT.json：Input HEAD、Fit IDs、Checkpoint SHA、开发NPZ SHA、源码SHA、27项依赖、环境、读取范围。
- SOURCE_FIELD_IDENTITY.csv、ASSET_HASH_AUDIT.csv、ENVIRONMENT_RECEIPT.json。

P1 Checkpoint与机制：
- CHECKPOINT_REPRODUCTION.csv；
- PATH_INTERVENTION_METRICS.csv、PATH_INTERVENTION_POINTWISE.npz、PATH_HOOK_ASSERTIONS.json；
- FIXED_C_PROBE.csv、FIXED_PROBE_OOF.npz、FIXED_PROBE_TIME_INDEX.csv、PROBE_FOLD_MANIFEST.json；
- ATTENTION_LAG_SUMMARY.csv；
- STATE_RESPONSE_ERROR_LONG.csv；
- LOAD_2022-12-14_ROOT_CAUSE.md。

P2检索：
- RETRIEVAL_QUERY_LOCK.json；
- RETRIEVAL_TOPK_LONG.csv；
- RETRIEVAL_D7_COMPONENTS.csv；
- D7_SCORING_AUDIT.json；
- RETRIEVAL_SUPPORT_SUMMARY.csv；
- RETRIEVAL_VALUE_METRICS.csv；
- RETRIEVAL_NEGATIVE_CONTROLS.csv；
- RETRIEVAL_LOAD_DROP_SUPPORT.csv；
- RAFT_REENTRY_DECISION.md。

通用：
- R1_REPORT.md、FIGURE_MANIFEST.csv、SHA256_MANIFEST.txt、CODEX_RECEIPT.json、TEST_MATRIX.csv。
N/A/BLOCKED项目写原因，不生成空文件冒充完成。

## 3. 核心验收

Checkpoint：D+S两Seed C/V绑定正确；原预测复现通过预注册容差，否则阻断相应分支。Q_OFF q_condition精确0；FILM_OFF gamma/beta精确0且FiLM恒等；QF_OFF双路径关闭；FILM_OFF Attention与BASE一致；Hook清除；state_dict SHA不变；backward=0、optimizer_updates=0。

Probe：唯一Train目标t=720…33023，严格32304条；最后95点start=32208、lead=1…95；四组输入T*、S_t、Z_t、S_t+Z_t；24个历史温度轨迹目标（4尺度×6描述量），不预测S_t自身；5个连续时间折、384槽embargo；fold内标准化，Ridge alpha=1.0；四组同样本/同折；报告S_t+Z_t相对S_t增量；因果扰动测试通过；Encoder全Train训练限制写入报告。

检索：32209候选窗口身份正确，Key/Value完整Train；TRAIN_AVAILABLE与HISTORY_DISJOINT分别审计；D7-WP17 Query/Candidate均480×8，状态公式和时间对齐与process.py一致；使用D+S C槽mean/sd，跨Seed/slot及Train统计核验通过；8通道/480槽等权距离分块计算；D7-WP14精确保留原20维逻辑；两个D7不得同时进入同一融合；Query内百分位秩归一、等权融合、K={1,5,10,20}；Top-K锁定SHA早于Val真值评价；retrieve不接收未来真实功率；扰动测试不改变锁定结果；Random/mismatch可复现；候选不含Val/Aux/Test。

全局：new_fit=0；training=0；backward=0；optimizer_updates=0；checkpoint_selection=0；model_combination=0；Final_Test_payload_reads=0；Final Test=SEALED；WP17 V1.0冻结资产无改动。

## 4. 独立复算与解释

所有汇总可由逐点数组、Top-K表和脚本复算。保留两个Seed、C/V槽和全部七个Query。Cold-Val五日为一个过程，Aux两日单列。稀疏状态层报告样本数，不事后合并。Oracle天气标记离线条件。

只允许结论：固定表示历史轨迹可读性、条件路径依赖、能源响应/12月14日Load失配证据、Train历史候选支持、是否值得设计下一版Cold-aware RAFT。不得声称模型性能提升、跨事件泛化、统计显著性或寒潮导致负荷变化。