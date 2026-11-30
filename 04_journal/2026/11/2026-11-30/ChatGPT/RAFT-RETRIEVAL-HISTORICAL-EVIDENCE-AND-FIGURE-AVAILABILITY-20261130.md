# RAFT赤峰H96｜历史相似检索实验、图件可用性与WP17-R1边界澄清
日期：2026-11-30（北京时间）
Task ID：RAFT-RETRIEVAL-HISTORICAL-EVIDENCE-AND-FIGURE-AVAILABILITY-20261130
Repository：`havvvv-li/RAFT-Chifeng-H96-Forecasting` / `main`
Input HEAD：`7ca929bbb35bc409ffb852d3abed55e8813da99d`
性质：历史档案复核、科研判断与图件证据盘点；未执行新实验、未训练模型、未访问Final Test。

## 1. GitHub连接器能力纠正
本轮当前会话已实际调用个人GitHub连接器成功读取私人仓库、Commit、Git tree、文件和Blob。上一轮称“当前会话没有GitHub连接器写入能力”是错误陈述，不是仓库权限或用户授权失效。当前已确认可以读取并具有创建/更新文件的工具能力。本轮写入科研记录及状态文件，不执行实验。

## 2. 当前研究身份与工作包边界
当前项目是RAFT-Chifeng-H96极端低温风光荷H96；PRDFA-CfN为独立项目。
当前活动研究工作包WP17-CPA V1.0及WP17-R1 V1.0.1必须与历史RAFT检索工作区分：
- WP15-B / WP17-CPA近期低温适应模型实验不使用RAFT相似检索。
- WP17-R1 V1.0.1是已获批的只读诊断和Train-only检索支持审计，不是正式Fit，不是RAFT端到端检索融合模型训练。
- 早期RAFT相似检索实际实验及审计已经存在于WP10、WP11、WP14、WP15-A历史目录。
因此，历史检索图件不需要等待WP17-R1；只有希望在当前Split V3.1、当前七个Val Query（含2022-12-14 Load）和新D7-WP17状态序列上重新形成检索证据时，才需要WP17-R1 P2结果。

## 3. 已核验的历史检索证据
### 3.1 WP10原始检索案例
文件：`13_reports/historical/RAFT_CHIFENG_H96_LOCAL_R1A_20261123/WP10_20261123/RETRIEVAL_CASES.csv`
- 17,040条记录；
- 含mode、domain、Query日期、period、rank、key_start_slot、Key起止时间、Value起止时间、npz_key。
- 因此Top-K候选日期、时间足迹、窗口重叠和候选排序可直接重建。
- 对旧Cold-Val Query（2022-11-28/29/30）作了Key时间区间非重叠筛选：
  - Uni-PV：11-28 Top20中可贪心选择5个互不重叠Key；11-29可选4个；11-30可选4个。
  - Uni-Load：11-28、11-29各仅1个非重叠Key；11-30有2个。
  - 这些是锁定原Top20后的展示子集，不修改原排名或主指标。
文件：`13_reports/historical/RAFT_CHIFENG_H96_LOCAL_R1A_20261123/WP10_20261123/RETRIEVAL_VALUE_TRACKING.csv`
- 已有effective_neighbors、neighbor_value_dispersion_norm、Top-1/mean-neighbor Value future correlation、key-score/future correlation、weighted Value/future correlation。
- 支持Value一致性/分歧的定量热图或表格；不包含已确认可直接叠画的完整候选未来96点原始曲线。
- 例如旧Cold-Val 2022-11-30的weighted Value/future correlation：Wind约-0.641、PV约0.949、Load约0.302，显示不同目标及日期间迁移价值不稳定。

### 3.2 WP14 Layer A无训练检索诊断
规范：`03_protocols/historical/RAFT_CHIFENG_H96_LOCAL_R1A_20261123/WP12_PRE_WP14_V121_20261124/protocol/05_WP14_RETRIEVAL_DIAGNOSTIC_SPEC.md`
回执：`10_experiments/historical/RAFT_CHIFENG_H96_LOCAL_R1A_20261123/WP12_PRE_WP14_V121_20261124/WP14_LAYER_A/LAYER_A_RUN_RECEIPT.json`
- Train候选24,433；
- Ordinary Val 68天；
- Cold-Val 3天、1个连续寒潮过程；
- Top-K 118,164行、指标19,441行、支持度13,089行；
- optimizer_steps=0、backward_calls=0、formally_fitted_models=0、final_test_access=0。
视角D0–D7定义：
- D0共享Power-only；
- D1目标专属Power；
- D2 Power+Calendar；
- D3 Power+历史天气；
- D4 Power+未来Oracle天气；
- D5历史天气+未来Oracle天气；
- D6 D5+Calendar；
- D7 D6+Continuous Cold-state。
D7旧定义基于连续温度统计量（6h/24h/72h均值、最低值、降温量、持续低温暴露、恢复速率），不是当前WP17-R1的480×8 D7-WP17状态序列。

### 3.3 WP14 Layer A真实检索-only与负对照结果
文件：
- `13_reports/historical/RAFT_CHIFENG_H96_LOCAL_R1A_20261123/WP12_PRE_WP14_V121_20261124/WP14_LAYER_A/RETRIEVAL_VIEW_RESULTS.csv`
- `13_reports/historical/RAFT_CHIFENG_H96_LOCAL_R1A_20261123/WP12_PRE_WP14_V121_20261124/WP14_LAYER_A/RETRIEVAL_NEGATIVE_CONTROLS.csv`

旧Cold-Val K20结果：
- Wind：D0 MAE 729.79/RMSE 926.92；D4 MAE 316.88/RMSE 411.23；NC1 1344.59/1384.57；NC2 1272.15/1403.28。
- PV全天：D0 91.96/144.08；D4 59.21/110.45；NC1 196.44/243.33；NC2 229.96/320.40。
- Load：D0 317.16/363.96；NC1 488.65/509.40；NC2 483.89/517.83。D4没有Load对应视角。
解释边界：这是检索Value-only评价，不是端到端预测器指标；Cold只有一个三日连续过程，不能作独立样本显著性推断。

### 3.4 Top-K重叠与候选多样性已有统计
文件：`13_reports/historical/RAFT_CHIFENG_H96_LOCAL_R1A_20261123/WP12_PRE_WP14_V121_20261124/WP14_LAYER_A/RETRIEVAL_SUPPORT_DIVERSITY.csv`
- Cold-Val D0 Wind/PV/Load Top20通常覆盖3个参考日期、16个相邻候选对、平均窗口重叠约0.518。
- D4 Wind Top20仅1个参考日期、19个相邻候选对、平均窗口重叠约0.991。
- D4 PV Top20覆盖约6–8个参考日期、14个相邻候选对、平均窗口重叠约0.316–0.368。
因此可绘制候选时间足迹图；展示时应另选Top-K中Key窗口不重叠的代表子集，同时保留原始Top-K审计结果。

### 3.5 WP15-A冻结Checkpoint检索支持审计
回执：`10_experiments/historical/RAFT_CHIFENG_H96_LOCAL_R1A_20261123/WP15_A_20261124/EXECUTION_RECEIPT.json`
- Train Query 24,433；
- 27 Checkpoint；
- 54 replayed cross-evaluation；
- weights_unchanged=true；
- formal_fit_count=0、optimizer_updates=0、backward_count=0、Final Test SEALED。
文件：`13_reports/historical/RAFT_CHIFENG_H96_LOCAL_R1A_20261123/WP15_A_20261124/NEIGHBOR_SUPPORT_SUMMARY.csv`
旧Cold-Val摘要：
- B1的Load/PV/Wind均cold_train_events=0、cold_train_weight=0；distinct_dates=3、overlap_components=2。
- B2 PV：distinct_dates约7.99、overlap_components约4.56、cold_train_events约2.33、cold_train_weight约0.672、weighted target-key Pearson约0.938、shape_corr约0.969。
- B2 Wind：distinct_dates约2.13、overlap_components约1.53、cold_train_weight约0.010、phase_error约12.76、shape_corr约0.218。
- B2 Load与B1 Load的冷候选支持没有实质差异。
文件`RETRIEVAL_MARGINAL_VALUE_REPORT.md`中，旧Cold-Val P1固定lambda=0.25的B1/B2检索边际MSE增益在Wind/PV/Load均为负；事后oracle lambda只是使用目标真值的描述性上界，不能作为部署策略。
文件`RETRIEVAL_VALUE_TRANSMISSION_REPORT.md`显示Cold-Val原始Value RMSE：B1 Wind/PV/Load约926.9/144.1/364.0；B2约411.2/110.5/364.0。B2对Wind/PV的Value质量改善并没有转化为稳定的整体模型收益。

### 3.6 WP14 D7旧低温状态检索结果
`LAYER_A_DECISION_REVIEW.md`确认：Wind/PV选D4，Load选D0；D5/D6/D7未赢Ordinary主指标，D7没有Cold验证。
在Ordinary Val K20，D7相对D6：
- Wind MAE 546.24→579.44；
- PV MAE 51.46→56.75；
- Load MAE 253.29→253.94。
所以旧D7不支持“低温状态已经显著改善检索”的展示结论，也没有通道级距离贡献数据。可以展示D6/D7对照结果或冷候选支持热图，但不能伪称为D7-WP17八通道贡献图。

### 3.7 WP14正式拟合中检索是否改善端到端预测
`manual_formal_runs_v112/SELECTION.json`包含B0/B1/B2各3 Seed，共9个正式拟合结果。B0为无检索，B1/B2为检索相关臂。旧Cold-Val normalized MSE均值：
- B0：0.20989；
- B1：0.21456；
- B2：0.22357。
B0整体优于两个检索臂。因此，历史证据支持“部分检索视角的检索-only Value质量有改善”，但不支持“检索已经稳定提升端到端RAFT预测器”。

## 4. 当前各图件的真实可用性判定
1. Top-K候选时间分布/重叠图：已有真实数据，立即可绘制。
2. Top-K非重叠代表案例：已有锁定排名和Key起止时间，可按贪心区间不重叠规则选取；Uni-PV 2022-11-28可选5个代表窗口，适合优先展示。
3. Query与Top-K历史曲线：候选身份和时间信息已有；完整原始曲线需要核对旧NPZ/原始数据/LFS资产。WP14_LAYER_A/RETRIEVAL_TOPK_CASES.csv是Git LFS大文件（指针报告对象大小约222.6MB），本轮连接器只核验到LFS指针，未读取对象载荷。因此不得声称已经拿到全部曲线数组。
4. Top-K Value一致性：已有邻居离散度、未来相关性和Value评价指标，支持统计热图/相关性/离散度图；完整Top-K未来轨迹叠图仍需确认原始Value数组资产。
5. 检索效果与负对照：已有WP14 Layer A真实D0/D4/NC1/NC2结果，立即可绘制，必须标注retrieval-only，不是模型预测。
6. 低温状态相似度贡献热图：旧WP14 D7只有温度摘要视角且无Cold验证/通道贡献；WP15-A有冷候选权重和支持度，可绘制“冷候选支持热图”，但不能画成八通道状态贡献热图。真正的D7-WP17距离分解需要WP17-R1 P2。
7. 2022-12-14 Load预测失配曲线：可由当前WP17现有预测输出绘制，不依赖R1。
8. 2022-12-14 Load检索支持图：旧检索Query是2022-11-28至11-30，旧数据划分不同，不支持12-14的检索支持结论。需要WP17-R1 P2当前Split V3.1的锁定Query检索结果。

## 5. 科研判断
此前“多数图都必须等WP17-R1完成”不正确。正确做法是分为：
A. 历史RAFT检索复盘图：使用WP10/WP14/WP15-A现有结果立即制作；
B. 当前Split V3.1更新检索图：等待WP17-R1 P2只为新Query和新D7-WP17证据；
C. 当前WP17模型预测诊断图：使用已有WP17预测结果，不需要R1。

现有机制的核心科学结论应诚实呈现：D4在Wind/PV retrieval-only层面存在正向信号，Random/Mismatch更差；但候选窗口高度重叠、Cold历史支持强烈依赖目标、Load支持不足、D7旧温度状态未获Cold验证，且WP14正式拟合B0无检索优于B1/B2。因此当前RAFT相似检索尚未证明稳定的端到端收益。汇报应突出“检索机制曾经找到部分有价值历史案例，但候选多样性、低温支持与Value传递/模型融合存在瓶颈”，而不是包装成成功模型。

## 6. 本轮边界与后续
本轮仅读取历史档案并做证据盘点；未画图、未重跑检索、未训练、未更新参数、未访问Final Test。
建议下一步先从已归档WP10/WP14/WP15-A数据制作历史检索复盘图，优先：Uni-PV 11-28非重叠Top-K时间足迹、WP14 D4 vs D0/NC1/NC2、WP15-A B1/B2冷候选支持热图、WP10 Value一致性热图。另由Codex核验LFS对象和原始曲线数据是否能恢复，决定是否可画完整Query-Key/Value曲线。
WP17-R1 V1.0.1仍按既有授权执行，不需要为制作历史图而等待或重跑。
