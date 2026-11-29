# Codex立即执行指令｜WP17-R1 V1.0.1｜P0–P3一次性正式诊断

**Task ID：** WP17-R1.0.1-P0-P3-FORMAL-DIAGNOSTIC-20261129  
**唯一仓库：** https://github.com/havvvv-li/RAFT-Chifeng-H96-Forecasting  
**Branch：** main  
**唯一工作包入口：** \`06_workpackages/wp17_cold_process_aware/WP17-R1-V1.0.1-20261129/START_HERE.md\`  
**设计基线Commit：** \`95a0af924d7d25be8a86fb387c3e382dc657418e\`  
**授权基线Commit：** \`543440581c946b8c945e2d02d5ccf96f649cec19\`；执行时以最新main为准。

## 0. 立即执行：本任务已获正式授权，不要再次询问

研究者已于2026-11-29明确批准P0–P3，授权记录已写入本工作包\`EXECUTION_AUTHORIZATION_V1.0.1.json\`。本任务不是工程准备，也不是等待批准。现在在一个Codex任务周期内按P0→P1→P2→P3执行所有通过门禁的分支，不拆成多轮小任务，不重复询问已明确事项。

开始前读取并遵守AGENTS.md、HANDOFF.md、RESEARCH_STATUS.md、PROJECT_BINDINGS.md、00_governance/CURRENT_RUN_STATUS.md、00_governance/TURN_ARCHIVE_AND_CONTINUITY_PROTOCOL_V1.0.md、00_governance/SCIENTIFIC_FIGURE_POLICY_V1.0.md，以及本工作包全部文件，尤其是科研协议、两个任务书、输出/验收合同、图件合同和授权JSON。核验授权JSON为AUTHORIZED后开始；不得自行修改授权文件。

## 1. 研究目标和明确权限

使用WP17-CPA V1.0已完成六Fit、D+S Seed42/3407的C/V Checkpoint、预测和机制数组，完成：
1. 固定Checkpoint原预测复现；
2. 严格Q/FiLM条件路径关闭与6h块错位干预；
3. 固定Checkpoint Train-only历史轨迹Probe；
4. Attention真实历史滞后审计；
5. 风光荷误差分解和2022-12-14 Load失配根因证据链；
6. Train-only D0–D6、D7-WP17、D7-WP14检索支持性审计；
7. Top-K锁定后的Val Value评价、随机/错配负对照；
8. 独立复算、科研图件、报告、RAFT重入决策及完整GitHub归档。

允许读取已授权开发NPZ、冻结C/V Checkpoint、Train/合法Context历史、七个固定Val Query及其Val未来真实功率（仅在Top-K锁定且防泄漏测试通过后）、已归档预测/机制证据。允许eval/inference_mode无梯度前向、外部Hook、协议规定的Ridge诊断读出、Train-only检索、锁定后Value评价、合成测试、独立复算和绘图。

**永久禁止：** WP17正式新Fit=0；神经网络训练=0；backward/梯度反传=0；Optimizer.step=0；模型参数更新=0；Checkpoint重选=0；模型组合=0；Final Test载荷读取/解码/哈希/扫描/枚举/推断=0；修改WP17 V1.0冻结源码、配置、六Fit、Checkpoint、Release、Split及历史结果；Val真值参与检索排序、候选筛选、权重、视角或K选择。

**Probe说明：** 冻结协议规定拟合Ridge线性读出器，属于固定Checkpoint历史轨迹可读性诊断；它不是WP17正式Fit，不训练ColdEncoder，不更新任何正式模型参数。不得以“new_fit=0”为由跳过Probe。

## 2. 启动前工作区保护

- 核验仓库根目录、remote、branch、local HEAD、origin/main HEAD、dirty/untracked文件、活动进程和锁。
- 不假设本机路径；通过Git确认真实根目录。P0_SOURCE_IDENTITIES.json登记的27项冻结依赖绝对Windows路径逐项核对。
- 工作区干净且落后远端时只允许安全fast-forward；若有未提交变更，不得reset、clean、stash、checkout覆盖或删除。存在覆盖/运行冲突风险时停止写操作并如实报告。
- 不终止任何已有科研进程，不复用/删除正在使用的输出目录或锁。
- 复核Python、PyTorch、CUDA、GPU及依赖版本；记录本次真实环境，不把历史P0环境当成本次已验证。
- 本次Input Commit以Codex启动时最新main HEAD为准。记录授权Commit、输入资产SHA和工作区状态。

## 3. P0｜只读资产绑定审计

核验并输出R1_BINDING_RECEIPT.json、SOURCE_FIELD_IDENTITY.csv、ASSET_HASH_AUDIT.csv、ENVIRONMENT_RECEIPT.json：
- PHYS_V31_DEVELOPMENT.npz身份、SHA、形状、Train/Context/Val边界；
- D+S Seed42/3407的C.pt、V.pt、DEVELOPMENT_PREDICTIONS.npz、MECHANISM_EVIDENCE.npz、MECHANISM_SUMMARY、COMPLETE、RUN_MANIFEST；
- E0/D/D+S/W归档预测、逐点证据、六Fit身份；
- WP17冻结源码、WP14 retrieval.py、WP12 assets.py、V3.1派生源码；
- P0_SOURCE_IDENTITIES.json登记的27项冻结依赖：本机绝对路径、存在性、SHA256逐项核验；
- Checkpoint与Train-only统计缓冲区、天气字段语义/单位/原生分辨率/四槽复制规则；
- 32209个Train stride=1 Key/Value候选窗口、32304个Probe唯一Train目标时间点；
- 本机环境、工作区、进程和锁。

P0关键数据、Checkpoint、源码或依赖身份无法确认时，停止依赖该资产的真实计算；不得用近似文件替代。D7-WP17统计尺度不一致只阻断D7-WP17，不得自行重估。严禁访问Final Test载荷。

## 4. P1｜固定Checkpoint机制和能源响应诊断

严格执行\`CHECKPOINT_DIAGNOSTIC_TASKBOOK_V1.0.1.md\`。

### P1-A Checkpoint原预测复现
对Seed42/3407分别加载C.pt、V.pt，eval + torch.inference_mode复现相同七个Val Query，逐槽对照归档预测及可用Z、Attention、q_condition、gamma、beta。归一化空间atol=1e-5、rtol=1e-5。输出逐Seed/slot/目标/日期max_abs、RMSE、nMSE差异。复现失败的Seed/slot停止其依赖的Hook/Probe；其他独立且通过门禁的分支继续。

### P1-B 严格条件路径干预
不修改\`07_src/wp17_cpa_v1/cpa.py\`，只用外部Hook：
- BASE；
- Q_OFF：zquery对应目标Linear投影输出严格替换为zeros_like；
- FILM_OFF：FiLM目标Linear投影输出严格替换为零，保证gamma=beta=0；
- QF_OFF：同时关闭两路；
- Q_BLOCK_PERMUTE、FILM_BLOCK_PERMUTE、QF_BLOCK_PERMUTE：将96 Lead按固定6h块顺序[2,0,3,1]错位。
断言：Q_OFF q_condition精确为零；FILM_OFF gamma/beta精确为零且hidden恒等、Attention与BASE一致；Q_OFF不改变Z及FiLM投影；QF_OFF双路径关闭；Hook finally清除；重复BASE一致；state_dict逐张量SHA不变；无梯度、无backward、无Optimizer更新。

### P1-C 固定Checkpoint Train-only历史轨迹Probe
- 唯一Train目标t=720…33023，共32304；前段Lead0，最后95点在start=32208窗口取Lead1…95，每个绝对时间戳只一次。
- 四组输入：T*、S_t（8维）、Z_t（12维）、S_t+Z_t（20维）。
- 24个目标：过去6h/24h/48h/72h温度轨迹的6项描述量；不得以S_t预测S_t自身。
- 5折连续时间阻断；评价块前后各384槽embargo；fold内标准化；固定Ridge alpha=1.0。
- q10、σT严格复用任务书中process.fit_statistics基于Train唯一小时样本T[:33024:4]计算的参数；禁止15min重复计权或重新估计。
- 四组同折、同样本、同目标比较；核心为S_t+Z_t相对S_t的OOF增量。报告逐描述量/尺度/Seed/Checkpoint的R²、RMSE、MAE、相关。
- 完整Train拟合固定Probe后，可对七个Val Query作描述性迁移评价，Cold-Val五日与Aux两日分开；不调参、不选输入方案。
- 明确Encoder本身已在完整Train训练，5折只阻断线性读出器，不代表独立Encoder泛化。
- 扰动目标时刻之后的状态，Z_t必须不变；时间戳对齐通过；不使用ECF/GB标签。

### P1-D/E Attention与响应误差
复核233 Attention tokens（180/45/8）真实历史滞后、mask、scale mass、per-token enrichment、熵、有效Token数，按目标/Lead/日期分层。复算Bias²/CenteredMSE、Ramp、幅值/峰谷、日内时段与状态分层。12月14日Load根因只建立数据、天气、日均、谷值、谷值时刻、Ramp、历史Load和相似Train日证据链；证据不足标记UNRESOLVED，不写寒潮因果。

## 5. P2｜Train-only历史检索和Value审计

严格执行\`TRAIN_ONLY_RETRIEVAL_SUPPORT_TASKBOOK_V1.0.1.md\`。

- Train=33024点；L720/H96；32209个stride=1候选；Key=[s,s+720)，Value=[s+720,s+816)。
- 只建Train Key-Value库；分别报告TRAIN_AVAILABLE和HISTORY_DISJOINT。
- 七个固定Val Query；合法历史功率/天气720点、未来Oracle天气96点、未来Calendar、WP17状态480×8。Oracle天气只作离线条件，不宣称业务NWP。
- Query未来真实功率绝不能进入retrieve函数、Query对象、相似度、候选筛选、排序、Top-K或权重。
- 完整执行D0–D6；D7-WP17为主（process.py state_window 480×8，固定D+S C槽Train mean/sd，负标准化均方距离）；D7-WP14为历史对照（原20维WP14摘要）。两个D7分别与D6比较，绝不叠加。
- K={1,5,10,20}；Query内百分位秩归一、等权融合。Top-K Value主结果等权均值，不搜索tau、不在Val调权。
- D7-WP17按块计算，禁止一次性物化32209×480×8完整张量。

### P2防泄漏硬门禁
retrieve和evaluate_values必须是两个独立入口。retrieve仅接收历史功率/天气、未来Oracle天气、Calendar、状态序列和Train候选库；接口拒绝future_power字段。先保存Top-K ID、分数、秩、融合分数、权重及候选元数据，生成RETRIEVAL_QUERY_LOCK.json及SHA。扰动Val未来真实功率后，锁定SHA、Top-K ID、分数、排名、权重必须逐位不变。只有锁定和防泄漏测试通过后，独立evaluate_values入口才可读取七个Val Query未来真实功率。任何泄漏测试失败，禁止全部Value评价。

### P2 Value与负对照
Top-K等权Value均值；Wind/PV/Load报告MAE、RMSE、nMSE、R²、日内相关、Ramp MAE/相关、峰谷时差、幅值比；PV分day/night/transition/boundary。Random retrieval：每Query K=20，Seed42/3407各100次无放回随机抽样。Key-Value mismatch：保持Top-K Key排序，Value ID按合法候选数组循环偏移floor(N/2)位。专门审计2022-12-14 Load谷值/向下Ramp支持，区分无类似Train事件、Key未找到、Key相似但Value不一致、Value间冲突。Cold-Val五日为同一过程，Aux两日单列。

## 6. P3｜独立复算、图件、报告和归档

- 指标必须可由逐点数组、Top-K表和脚本独立复算；保留双Seed、C/V和全部七Query，不挑最好Seed。
- 严格按OUTPUT_AND_ACCEPTANCE_CONTRACT交付核心CSV/NPZ/JSON/MD、测试矩阵、SHA清单和回执；N/A/BLOCKED写原因，不生成空文件冒充完成。
- 严格按FIGURE_CONTRACT生成真实图件；绘图与计算分离；合成图标记SYNTHETIC。
- 交付R1_REPORT.md、RAFT_REENTRY_DECISION.md、FIGURE_MANIFEST.csv、SHA256_MANIFEST.txt、CODEX_RECEIPT.json、TEST_MATRIX.csv。
- 结果目录仅限：\`10_experiments/WP17-R1/V1.0.1/SPLIT_V3.1/\`、\`07_src/wp17_r1_diagnostic_v1_0_1/\`、\`09_tests/wp17_r1_diagnostic_v1_0_1/\`、\`12_figures/wp17_r1_diagnostic/V1.0.1/\`。
- 更新04_journal、HANDOFF、RESEARCH_STATUS、PROJECT_BINDINGS、CURRENT_RUN_STATUS、CHANGELOG。核心证据、代码、配置、日志、失败/恢复记录、图件清单和回执提交main；大文件按仓库规则/LFS处理。写前核对HEAD，禁止force push；提交后远端回读及SHA核验。
- 不修改WP17 V1.0六Fit、Checkpoint、Release、源码、配置、Split和历史结果。

## 7. 分支失败处置

P0关键身份失败：停止依赖计算，可继续合法合成测试和只读整理。单一Seed/slot复现失败：阻断该Seed/slot依赖的Hook/Probe，其他通过分支继续。D7-WP17尺度绑定失败：只阻断D7-WP17，不重估尺度。检索防泄漏失败：禁止Value真值读取。失败结果必须保留并标记PASS/BLOCKED/FAILED/NOT_RUN，不得伪报PASS或删除失败证据。仅遇协议真实歧义/资产身份冲突才停止对应分支，不再询问已明确事项。

## 8. 最终验收回执

必须报告Task ID、Input/Output Commit、branch、本机仓库根目录、工作区状态、授权状态、资产/源码/27项依赖SHA、环境、P0/P1/P2/P3逐子任务状态、四个C/V复现误差、Hook断言、Probe唯一时间点/折/embargo/24目标/四输入增量、Attention滞后、Load根因、两候选池/D0-D6/两个D7/Top-K锁/泄漏测试/Value/负对照、独立复算、图件、RAFT重入结论、全部未完成项及原因。

最终零计数：new_fit=0；formal_training=0；backward_calls=0；optimizer_updates=0；model_parameter_updates=0；checkpoint_selection=0；model_combination=0；Final_Test_payload_reads=0。

**只有所有可执行且未被预注册门禁阻断的阶段完成、结果可独立复算、文件已提交并远端核验，才能报告P0–P3完成。现在开始。**
