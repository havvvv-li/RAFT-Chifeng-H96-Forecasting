# 目标差异化动态建模与PV物理约束复核｜研究方案讨论稿

日期：2026-11-27
仓库：`havvvv-li/RAFT-Chifeng-H96-Forecasting`
输入锚点：`4ee73fef1c1bdd032f5d35918095160fe5b16171`
状态：RESEARCH_DESIGN_PROPOSAL / NOT_FROZEN / NO_NEW_FIT_AUTHORIZATION

## 1. 本轮问题与决定

基于WP15-B V1.2.1的Cold-Val逐点/指标诊断，研究方向由“对三个目标施加同一动态增强机制”转向“共享长期上下文、目标专属局部动态解码、PV物理输出约束”的差异化设计。

本轮只形成科研方案讨论稿，不改变V3.1划分、L720/H96任务、Oracle-weather接口、WP15-B E0正式选择或Final Test权限；不启动训练、推理、预测或Test访问。

## 2. 真实图件纠正

上一轮ChatGPT回复中五个AsyncImage缩略图是通用图片搜索结果，不是本研究实验图，已明确撤回。真实仓库图件位于：
- `12_figures/wp15b_v12/COLDVAL_QUANT_V1.2.1/LEAD_HEATMAP.png`
- `ERROR_DECOMPOSITION.png`
- `AMPLITUDE_PHASE.png`
- `RAMP_TAIL.png`
- `DAILY_ERRORS.png`

以上均以输入锚点提交版本的真实文件为准，不以通用图片替代。

## 3. PV原始数据清洗：对WP14/WP15-B训练数据的实际核验

### 3.1 原始Native与Phys版本

此前Native原始数据审计曾记录PV负值及夜间非零值。后续建立了独立派生物理数据版本，原始Native数据未被覆盖。

WP14 V1.1.2的正式目标版本为`Phys-v1.1-PVnonneg`：
- 父Phys版本已使用冻结的保守夜间掩码将夜间PV归零；
- V1.1.2进一步将父版本中剩余的严格负PV值归零；
- `PHYS_TARGET_FREEZE.json`记录新增负值变更为Train 11、Ordinary Val 129、Cold-Val 0；
- `PV_PARTITION_AUDIT.csv`记录清洗后negative_remaining=0，night_mask_changes=0，positive_removed=0。
- 中央太阳高度代理产生的额外正值夜间清零候选未作为正式规则；不得把候选与冻结物理版本混为一谈。

### 3.2 WP15-B V1.2正式训练使用清洗后的PV输入与标签

V1.2的`derive.py`从授权开发数据前缀构造`PHYS_V31_DEVELOPMENT.npz`，使用冻结夜间掩码，并对PV执行：
`power[:,1] = np.where(night, 0, np.maximum(0, raw))`。

旧32064点前缀继承已冻结的`Phys-v1.1-PVnonneg`并做逐点一致性核验；新增开发扩展使用同一规则。开发数据截至2022-12-19，Final Test载荷未解码。

`development_v31.py`加载该物理数据，并显式断言PV全域非负、night掩码内PV为零。历史输入、H96目标和Train-only功率标准化均来自该清洗后的`self.p`。

因此，WP14 V1.1.2和WP15-B V1.2的正式训练不是直接使用未经清洗Native PV。不能因Native历史问题而把这两批正式实验整体判为数据污染或全部推倒重来。R1-A/WP11/WP12等更早实验仍需按各自Run/数据SHA建立来源矩阵，不在本轮无证据地统一归类。

### 3.3 当前真正未闭环的是输出端训练约束

WP15-B的`campaign_base.py`已定义三种预测表示：
- raw：模型反标准化后的原始物理预测；
- nonnegative：PV执行`max(0, raw)`；
- night_projected：PV执行`night=0`及非负投影。

但当前V1.2训练时，`step()`把未经物理投影的模型输出送入损失；`val_predict()`返回raw；V/C Checkpoint选择也按raw normalized MSE执行。nonnegative/night_projected用于训练后报告评价，不参与原模型训练损失和Checkpoint选择。

V1.2.1定量审计的逐点表采用`raw_prediction`。NPZ成员清单中虽存在`nonnegative`和`night_projected`，但本轮成员访问清单显示这两个数组尚未被读取。因此此前的PV夜间伪Ramp结论属于raw模型头诊断，不能直接当作物理投影后PV输出的Ramp误差。

## 4. 三目标差异化误差画像

| 目标 | 当前证据 | 主要建模问题 |
|---|---|---|
| Load | Ramp Pearson约0.145；Ramp绝对幅值比约0.26–0.31；P90/P95捕获弱；macro-daily R²约0.38 | 局部动态、高频变化及高Ramp事件不足 |
| Wind | Ramp Pearson约0.28–0.31；Ramp幅值比约0.57–0.73；峰值时间平均偏移约3.25–3.80小时；Seed差异明显 | 多尺度变化、局部Ramp、峰值/转折相位及稳定性 |
| PV | raw全天指标较好；day-day Ramp幅值比约0.755–0.779；raw夜间头部有波动；night_projected尚未在本轮量化审计 | 日照动态与幅值、昼夜边界；输出物理约束及投影后评价 |

注意：当前P90/P95为Cold-Val事后探索性阈值。后续正式实验的高Ramp阈值必须由Train定义，不能继续使用Cold-Val真值确定训练阈值。

## 5. 推荐总体架构

建议暂命名为**目标专属多尺度动态解码框架（Target-Specific Multi-scale Dynamic Decoder, TS-MDD）**。

不从零推翻现有B0。现有B0已经具备：
- 历史功率Temporal/TCN编码；
- 历史天气Temporal/TCN编码；
- 未来Oracle天气编码；
- 未来日历编码；
- 全局上下文融合；
- Wind/PV/Load三个独立local、decoder和head。

因此建议保留共享长期上下文编码器，只在三个目标各自的预测路径上增加不同的局部动态模块。第一阶段不引入跨目标动态门控或新的共享动态专家，避免把目标专属机制与多任务负迁移混在同一实验中。

共同接口保持：
- 历史功率720×3；
- 历史天气720×8；
- 未来Oracle天气96×8；
- 未来日历96×13；
- 15分钟分辨率，H96整日直接预测。

### 5.1 Load：局部多尺度动态残差解码器

研究假设：现有模型保留了一部分日级功率水平，却没有充分利用近期局部变化来恢复15分钟Ramp和日内峰谷形状。

建议模块：
1. 长期水平路径：保留B0全720点历史与未来天气/日历形成的基础负荷轨迹。
2. 局部多尺度路径：显式读取最近4、16、96、384点（1小时、4小时、24小时、96小时）历史表征，经多尺度TCN/卷积编码后与未来天气条件融合。
3. 动态残差路径：输出H96局部修正量，并可附带Ramp序列辅助头。
4. 为避免E1自由水平/动态相加的不可辨识问题，优先研究固定低通/趋势—残差目标分解，对两个分支分别监督；不让两个自由分支仅靠最终相加自行决定职责。

损失建议：
- 主项：原Train-only normalized point MSE；
- 动态项：15min差分，并对1小时/4小时尺度的累计变化设置一致性约束；
- 高Ramp事件辅助：只有在Train事件数量审计足够后才加入，阈值从Train固定。

验收重点：Ramp MAE/RMSE/Pearson、幅值比、macro-daily R²、逐日误差、Train阈值下P90/P95事件Precision/Recall、峰谷时间偏差。不能只看整体R²。

### 5.2 Wind：多尺度天气条件动态与峰值相位解码器

研究假设：风电不仅Ramp幅值不足，还存在峰值时刻偏移和Seed敏感性。只提高统一Ramp损失权重不能解决时间位置问题。

建议模块：
1. 长期路径：利用720点功率/天气编码，保留背景风况与日级水平。
2. 局部多尺度路径：显式构造15min、1h、4h、24h等尺度的历史变化表征。
3. 天气条件动态路径：将未来风速、风向及其他Oracle天气信息输入目标专属动态解码器，预测未来Ramp和局部残差。
4. 事件辅助头：研究Ramp方向、幅值和转折事件的联合预测，不仅仅对大Ramp点增加损失权重。
5. 峰值相位机制：作为独立后续消融，采用软峰值分布/多事件定位或局部时移对齐诊断，避免只用单一argmax定义复杂风电曲线。

特别说明：WP15-B E4的软权重基于历史窗口起报相位，不等于模型显式学习了预测曲线峰值时间。因此Wind的峰值相位问题仍然需要专门机制。

验收重点：多尺度Ramp误差、峰值/谷值时间偏差、局部互相关时滞、幅值比、逐日表现以及Seed42/3407一致性。不得只选择表现最好的Seed。

### 5.3 PV：物理约束的日照—过渡区动态解码器

PV不需要再把数据清洗当作一个尚未实施的工作；WP14/WP15-B正式训练已经使用清洗后的物理目标。下一步应完善模型输出约束，并对投影后结果重新评价。

固定数据规则：
`PV_clean = 0 if night else max(0, PV_raw)`。

输出规则必须在物理功率单位下实施：
`PV_hat_phys = 0 if night else max(0, PV_hat_raw_phys)`。

不得直接对标准化空间的预测值执行`clamp(min=0)`，因为标准化后的零值不等于物理功率零值。

建议训练设计：
- 保存raw head用于诊断；
- 先反标准化到物理功率；
- 进行非负投影与night mask；
- 以物理投影后的预测计算PV主预测损失；
- 对非夜间负raw输出和夜间raw偏离零值设置辅助有效性惩罚，避免硬投影区域完全没有梯度；
- 推理输出与训练使用同一物理约束。

建议将昼夜分为三个区域：
- night：使用冻结的保守夜间掩码，输出必须严格为0；
- day：使用现有中央太阳高度代理的day掩码进行有效日照评价；
- transition：`~night & ~day`，保留非负正向曙暮光功率，不得粗暴全部归零。

第一版PV动态路径优先使用现有未来Oracle diffuse天气与日历信息；若后续增加确定性的太阳高度特征，作为单独特征消融，不与输出约束同时混杂。

主评价应使用`night_projected`物理输出；raw仅用于报告模型头违规。分别报告有效日照MAE/RMSE/Ramp、过渡边界Ramp和夜间违规计数。经过最终投影后，夜间非零违规数应为0。

## 6. 先做既有结果复核，再设计新Fit

建议按以下顺序推进：

### P0：现有PV输出物理投影只读复核

读取已有WP15-B 10 Fit保存的`nonnegative`和`night_projected`数组，与raw结果对照，重新计算：
- PV全天、day、transition、night分段MAE/RMSE；
- day-day Ramp；
- night-night Ramp；
- night-transition边界Ramp；
- 输出负值数、夜间非零数；
- E0–E4两个Seed的投影前后配对变化。

该步骤不需要新模型前向、推理或训练，但当前V1.2.1成员访问清单没有授权读取上述两个数组，必须先取得明确的只读访问许可。未获得许可前不读取。

### P1：工程设计与合成测试

分别实现Load-Dyn、Wind-MS、PV-Phys三个目标专属模块，进行形状、梯度、物理约束、恢复、资源和无真实更新测试。此阶段不做真实Fit。

### P2：小规模单机制正式比较（候选矩阵，尚未授权）

以现有E0为基线，第一批只研究三个独立目标机制：
- LD-1：仅增加Load专属多尺度动态分支；
- WD-1：仅增加Wind专属多尺度天气条件动态分支；
- PD-1：仅增加PV专属物理约束及日照动态分支。

每种方案使用Seed42、3407，共6个候选Fit。保持V3.1、L720/H96、训练预算和Train-only统计口径不变。每项只改变对应目标的机制，其他两个目标仍用原预测路径，并进行非劣化保护。

如果三个单机制中有明确且跨Seed稳定的有效机制，再讨论组合模型；第一批不直接把三个机制全部堆在一起。

## 7. 实验评价与保护

- Load主指标：Ramp MAE/RMSE、macro-daily R²、Train阈值高Ramp事件召回。
- Wind主指标：Ramp误差、多尺度变化、峰值/转折时间偏差及Seed稳定性。
- PV主指标：物理投影后日照MAE/RMSE/Ramp、transition边界Ramp、夜间输出违规数。
- 非目标任务：使用同Seed E0作为参照，进行完整Val保护。
- Cold-Val继续作为开发域低温主评价，但五日仍是连续留出窗口，不得宣称五个独立事件。
- Final Test 2022-12-20—12-31继续封存。

WP15-B原有E0 / NO_ENHANCEMENT结论不因新设计而改写。新模型必须通过独立协议、独立Fit ID、独立输出目录和独立SHA归档。

## 8. 当前决定与未决事项

已确认：
1. WP14 V1.1.2与WP15-B V1.2正式Fit使用清洗后的PV训练输入/目标；
2. WP15-B模型输出端已经具备nonnegative/night_projected后处理，但训练损失与V/C选模仍使用raw；
3. 下一阶段应转向目标专属动态建模，而不是重复统一Ramp加权；
4. PV应把物理输出约束纳入训练目标、Checkpoint评价与实际推理接口；
5. 三目标采用共享长期上下文、目标专属局部动态解码的递进路线。

未决：
- 更早R1-A/WP11/WP12各Run的数据版本需单独追溯；
- 现有WP15-B投影后PV指标尚未完成本轮独立复算；
- 三种目标专属模块的最终结构、损失系数和Fit矩阵尚未冻结；
- 没有任何新Fit授权。

**当前状态：DESIGN PROPOSAL ONLY / EXISTING DATA CLEANING VERIFIED FOR WP14 & WP15-B / PV OUTPUT-CONSTRAINT TRAINING NOT YET IMPLEMENTED / NO NEW FIT / FINAL TEST SEALED。**
