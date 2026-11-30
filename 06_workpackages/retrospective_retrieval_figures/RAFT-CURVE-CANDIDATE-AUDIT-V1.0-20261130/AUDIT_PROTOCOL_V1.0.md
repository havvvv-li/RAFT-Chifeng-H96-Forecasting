# 预测曲线候选筛选与合法性审计协议 V1.0

## 1. 研究问题

现有档案中是否存在可直接从已保存预测结果绘制的、身份清楚的“实际值＋无检索预测＋有检索预测”H96曲线？若存在，哪些1–2组最适合用于研究进展汇报？

审计区分：
- **有预测输出**：存在实际值、预测值和时间戳。
- **有有效配对**：能证明两条预测来自同任务、同目标、同日期、同H96起报、同数据域、同Seed及可比模型/Checkpoint，且检索机制状态清楚。
- **有因果解释资格**：除上述配对外，实验设计能够把主要差异合理归因于检索机制。跨实验展示不自动具备此资格。

## 2. 来源优先级及已知事实

### P1 — WP15-B V1.2：先核验无检索曲线基线

正式协议：
03_protocols/historical/RAFT_CHIFENG_H96_LOCAL_R1A_20261123/WP15_B_PREP_V12_SPLIT_V31_20261125/01_WP15_B_PROTOCOL_V1.2.md

预测资产目录：
10_experiments/WP15-B/V1.2/SPLIT_V3.1/2026-11-26_FORMAL/COLDVAL_QUANT_V1.2.1/assets/WP15B-V12-E{0..4}-S{42,3407}/DEVELOPMENT_PREDICTIONS.npz

指标/拟合目录：
10_experiments/WP15-B/V1.2/SPLIT_V3.1/2026-11-26_FORMAL/fits/WP15B-V12-E{0..4}-S{42,3407}/VALIDATION_METRICS.json

协议明确：E0–E4均无检索调用、不建立Key-Value库或缓存。E0是无检索基线，E1–E4是动态结构、Ramp、幅值及相位损失对照。它们不是“检索开/关”对照。审计其C槽Cold-Val真实预测/真值、PV优先、双Seed和五个Cold日期，用于识别高质量无检索曲线或后续背景参照。不可与不同实验的检索预测拼成严格因果对照。

WP15-B V1.2.1此前已归档10个NPZ、C/V Checkpoint及逐点指标；当前审计只读C/Cold-Val/raw及相关合法元数据，不读取Test成员。

### P2 — WP10：重点审计检索分支与预测输出语义

协议/资产说明：
- 03_protocols/historical/RAFT_CHIFENG_H96_LOCAL_R1A_20261123/WP10_20261123/WP10_PROTOCOL.md
- 10_experiments/historical/RAFT_CHIFENG_H96_LOCAL_R1A_20261123/WP10_20261123/PREDICTION_OUTPUT_AUDIT.md
- 02_data/historical/RAFT_CHIFENG_H96_LOCAL_R1A_20261123/WP10_20261123/WP10_ASSET_IDENTITY.md

已记录的输出：
- L720_PREDICTION_OUTPUTS.csv：122,688行，12模型、71天、H96；target_time为Phys实际目标时刻。
- MULTISCALE_BRANCH_OUTPUTS.npz：多尺度Query、加权Value、纯检索及最终物理输出等中间/输出量。
- LOCAL_FORECAST_OUTPUTS.npz：局部分支输出。
- RETRIEVED_VALUE_TRAJECTORIES.npz：Top-20历史Train Value候选，不是端到端预测。

必须核验文件在本机是否存在、SHA、NPZ成员、shape/dtype、时间索引、目标通道、单位和归一化口径。检查模型注册表、源码和分支定义，确定是否真的存在同模型“关闭检索”的完整预测。如果只是局部分支或纯检索Value，必须标为组件输出，不得命名为无检索模型预测。不能把候选未来Value轨迹当作模型最终预测。

### P3 — WP15-A：补充核验检索干预配对

核心报告：
- 13_reports/historical/RAFT_CHIFENG_H96_LOCAL_R1A_20261123/WP15_A_20261124/COMPREHENSIVE_RESEARCH_DIAGNOSTIC_REPORT.md
- 13_reports/historical/RAFT_CHIFENG_H96_LOCAL_R1A_20261123/WP15_A_20261124/FORECAST_SEED_SUMMARY.csv
- 13_reports/historical/RAFT_CHIFENG_H96_LOCAL_R1A_20261123/WP15_A_20261124/INTERVENTION_PAIRED_SEED_SUMMARY.csv
- 13_reports/historical/RAFT_CHIFENG_H96_LOCAL_R1A_20261123/WP15_A_20261124/RETRIEVAL_VALUE_TRANSMISSION_REPORT.md
- 13_reports/historical/RAFT_CHIFENG_H96_LOCAL_R1A_20261123/WP15_A_20261124/NO_FITTING_AND_TEST_SEALED_ATTESTATION.md

已有报告表明：B0是无检索基线；B1/B2的检索投影与logits参与前向；已有同Seed、同槽、同域、同目标的配对诊断汇总。WP15-A执行只加载冻结权重、开发资产和现成缓存，未新增Fit。正式审计必须核实本机是否存在可直接绘制的逐点预测和共同真值。若只有汇总指标/层级轨迹，没有目标日最终预测数组，则只登记数值证据，不得重跑前向补齐。

WP15-A报告中Cold-Val B0/B1/B2聚合nMSE为0.20989/0.21456/0.22357，整体并未显示检索组稳定整体增益。若某个单日/目标存在改善，必须与整体结果同时披露，并标为局部案例。

### 排除与背景来源

- WP17-CPA：当前正式预测实验不使用相似检索，可作无检索背景对照，不得标为检索预测。
- WP14-FIT V1.1：正式拟合未授权，不得使用Dry-run/工程准备冒充正式预测。
- WP10 Top-K候选Value、WP15-A纯Value候选轨迹均不是端到端最终预测，必须分开标注。

## 3. 有效配对等级

| pair_class | 定义 | 图中允许的表述 |
|---|---|---|
| STRICT_SAME_CHECKPOINT | 同一模型/Seed/Checkpoint/时间轴，只改变检索开关，且已有完整预测输出 | 可作为严格检索开关对照 |
| SAME_SEED_ARM_PAIR | 同Seed、同任务、同日期、同域、同真值，模型臂差异与检索配置绑定，但可能是不同训练臂 | 可作为实验臂对照；不得夸大为同权重反事实 |
| CROSS_EXPERIMENT_ILLUSTRATIVE | 来自不同实验包/架构/划分或Seed，仅作独立案例展示 | 必须分别标明来源；不得归因于检索单因素 |
| UNPAIRED_OR_COMPONENT_ONLY | 缺少共同真值、完整最终预测、时间轴或模型语义不明 | 不可作为有/无检索预测曲线主图 |

不能因两条曲线视觉相似或指标接近而升级配对等级。不能将WP15-B的无检索曲线与WP10/WP15-A检索曲线直接拼成严格配对；若仅用于进展汇报的独立案例，图注必须说明实验差异。

## 4. 候选筛选和排名

1. Cold-Val优先；PV优先，其次Wind/Load。
2. 先筛严格配对和同Seed实验臂配对，再考虑跨实验说明性案例。
3. 重点看单日H96曲线是否存在真实可见差异：峰谷位置、峰值幅度、爬坡/下降、日内形状、误差面积。
4. 对同一真值和同一有效点集复算MAE、RMSE、R²；可复算时补充日内相关、Ramp MAE。指标单位、掩码、raw/projection必须一致。
5. 先报告每个注册Seed和每个Cold日期，再选择1–2组可展示案例。不得仅挑一个最优Seed并隐藏另一Seed；可在汇报主图突出一个代表性案例，但报告/表格保留全体结果。
6. 若某单日检索曲线优于无检索但Cold-Val整体恶化，明确标注“单日局部改善，整体无稳定增益”，不能表述为整体提升。
7. 若无合格正向检索配对，结论应为“当前归档证据未发现可用于展示正向检索收益的有效配对曲线”，而不是拼接不同实验制造正向效果。

## 5. 预览与交付

候选预览只用于研究者选择，采用学术常见的时序图：真实值、无检索预测、有检索预测；可增加一个局部放大窗和简单残差面板。统一时间轴、物理单位、图例和评价点集。标题/轴标中文，图注置下方。预览不得使用平滑曲线替代原始预测，也不得为了视觉效果截掉不利区间。

核心文件：
- CURVE_CANDIDATE_AUDIT.md
- CURVE_CANDIDATE_TABLE.csv
- AUDIT_RECEIPT.json
- 候选预览图及其Manifest（若资产政策允许提交；否则留本机并登记准确路径）。

## 6. 禁止事项

禁止任何Fit、训练、forward/inference、backward、optimizer update、参数更新、新预测、retrieval recomputation、Top-K search/reorder、模型重选、Scaler重拟合或数据重新划分。禁止Final Test访问和LFS自动下载。不得从WP15-B、WP17-CPA或WP10局部分支的结果自行推断检索增益。任何缺失资产均登记NOT_FOUND，不得自行替代或重建预测。
