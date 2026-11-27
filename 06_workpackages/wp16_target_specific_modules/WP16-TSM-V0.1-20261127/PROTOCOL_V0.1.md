# WP16-TSM V0.1｜三个目标专属模块一体化工作包

状态：RESEARCHER_AUTHORIZED_ENGINEERING_AND_FORMAL_CANDIDATE_RUNS / CODEX_EXECUTION_PENDING / FINAL_TEST_SEALED

## 目标

以WP15-B V1.2 E0为冻结对照，采用“共享长期上下文编码器 + 目标专属局部动态解码器”，分别实现并验证：
1. Load-Dyn：负荷多尺度局部动态残差；
2. Wind-MS：风电多尺度天气条件动态与峰值/转折相位；
3. PV-Phys：PV物理约束输出与日照—过渡区动态。

一次性完成工程实现、合成测试、真实数据只读前向、资源/恢复验收；所有门禁通过后，按已批准6 Fit矩阵执行正式Train-only拟合、Val选择及Cold-Val开发评价。不得再拆成每个模块单独等待重复授权。

## 冻结继承

- 数据：赤峰2022 SPLIT V3.1；Train 01-01—12-10，Context/Purge 12-11—12-12，Val 12-13—12-19；Cold-Val 12-13—17；Final Test 12-20—31 SEALED。
- 任务：L720/H96，15min，单次直接预测整日96点。
- 输入：历史功率720×3、历史天气720×8、未来Oracle天气96×8、未来日历96×13。
- scaler、差分尺度、所有训练统计只从Train拟合。
- 沿用WP15-B已验收训练预算和优化器配置：Batch32、20 Epoch、AdamW、LR 3e-4至3e-5 cosine、weight decay 1e-4、gradient clip 1、width12、原dropout、每Fit 20140 committed updates；先读取实际冻结配置核对，不一致必须阻断并报告，不得静默修改。
- 同Seed E0现有C槽作为对照；Seed仅42、3407。Final Test不读、不预测、不评估。

## 正式运行授权

研究者在2026-11-27本轮明确授权：三个专属模块完成工程准备和合成验收后，直接执行下列6个正式候选Fit，无需逐模块再次确认：
- LD-1 × Seed42、3407；
- WD-1 × Seed42、3407；
- PV-1 × Seed42、3407。

此授权只覆盖上述6个开发域Fit及Val/Cold-Val评价，不覆盖Test、不覆盖超参数搜索、不覆盖自动组合模型或追加Seed。任一模块工程门禁失败，只阻断该模块；另外两个模块若完全独立且通过门禁，可继续。

## 模型设计

### LD-1：Load multi-scale dynamic residual
保留B0共享长期上下文、Load原decoder/head；增加负荷专属近期历史多尺度路径，读取最近4、16、96、384个15min点（1h/4h/24h/96h），使用因果多尺度TCN编码，融合未来Oracle天气/日历，输出H96局部动态残差。采用固定低通趋势—残差目标分解分别监督，避免两个自由分支互相抵消。辅助Ramp头只用于明确的动态监督；所有差分尺度仅由Train计算。保留B0基础轨迹作为回退，残差头零初始化，确保初始输出与B0一致。禁止引入跨目标门控。

### WD-1：Wind multi-scale weather-conditioned dynamic
保留B0长期功率/天气上下文；新增风电专属多尺度局部历史路径，尺度4/16/96/384；将未来Oracle风速/风向及其既有天气编码作为条件，预测H96动态残差与Ramp方向/幅值辅助量。增加独立峰值/转折相位诊断输出，但不得把单一argmax硬标签当作完整复杂曲线相位真值。残差头零初始化，B0为可回退基线。第一批不增加新的跨目标专家或联合门控。

### PV-1：PV physical output + day-transition dynamics
保留B0长期上下文和PV专属decoder；训练和推理使用相同物理单位输出约束：
1. 反标准化到物理功率；
2. 非夜间非负投影；
3. 冻结night mask内强制为0；
4. transition定义为~night & ~day，允许非负正向功率，不强制归零。
保留raw head仅作违规诊断。主损失基于物理投影后的输出；另设置可微raw违规辅助项，避免硬投影区域梯度完全断开。辅助项权重必须在协议冻结时给出明确固定值，不得运行中调参。PV局部路径聚焦日照变化及日出/日落边界，使用未来Oracle辐照/云量及日历条件；第一批不增加太阳高度新特征，避免与输出约束混杂。训练损失、Val/C选择和实际推理均使用同一物理投影；保留raw/nonnegative/night_projected三种诊断输出。

## 统一训练与评价

- 先完成每模块参数量/张量形状/前向输出/梯度/零初始化/确定性/保存恢复测试。
- 合成输入测试允许反向和optimizer step，但只使用合成数据；真实数据仅只读前向，不得执行真实Backward/Optimizer.step直至正式Fit开始。
- 通过门禁后启动6个Fit。每个Fit使用对应Seed的完整Train窗口，冻结V3.1窗口、Train scaler和20 Epoch预算；不使用Cold-Val训练、不做超参搜索。
- Checkpoint按冻结WP15-B选择规则计算raw C槽指标；PV另外完整报告物理投影指标。候选必须通过同Seed E0七日Val 12项非劣化保护：三目标MAE/RMSE/Ramp MAE + PV有效白天MAE/RMSE/Ramp MAE，逐Seed全部≤1.05×E0；零参考用直接不等式，空掩码/非有限阻断。
- Cold-Val报告逐日、pooled、macro-daily、MAE/RMSE/R²/Bias、Ramp MAE/RMSE/correlation、幅值比、峰值/转折时差；PV额外day/transition/night、night-transition boundary Ramp、负值和夜间非零违规数。
- 三个目标专属模块独立训练，不自动合并。只有跨Seed改善且非目标任务保护通过，才提交后续组合设计建议。

## 一次性工程验收清单

- 源码映射：明确B0真实源码、输入接口、目标专属路径、损失入口、C/V checkpoint选择、预测导出接口。
- 不修改WP15-B正式源码/运行目录；在新WP16目录实现。
- 单元测试：输入输出shape、dtype/device、finite、梯度流、零初始化与B0数值一致、PV物理约束边界、mask语义、保存恢复完全一致。
- 合成测试：三模块各一组端到端synthetic train/eval/save/resume；随机种子固定；测试日志与SHA。
- 数据窗口审计：Train/Val/Cold-Val目标数、L720/H96足迹、Oracle-weather接口、mask、scaler Train-only、Test访问哨兵。
- 资源：单Fit峰值RAM/显存/耗时，串行6 Fit总时长估算；Windows路径、锁、原子写入、中断恢复。
- 独立绘图脚本和synthetic figure test；正式Fit完成后真实结果图和FIGURE_MANIFEST。
- 真实前向只读预检通过后，按授权自动启动6 Fit；不可因一个模块失败阻断另外两个独立模块。
- 结果、日志、配置、权重、指标、图件、SHA、运行收据全部提交并远端回读。


---

# Codex单次执行任务｜WP16-TSM 三目标专属模块工程准备 + 正式Fit

输入main Commit：`0de0a55bef41e9199a0fdd6862370790c2c41501`
仓库：`havvvv-li/RAFT-Chifeng-H96-Forecasting`
工作包：`06_workpackages/wp16_target_specific_modules/WP16-TSM-V0.1-20261127/`
任务ID：`WP16-TSM-ENGINEERING-AND-6-FITS-20261127`

## 必须先读取
AGENTS.md、HANDOFF.md、RESEARCH_STATUS.md、PROJECT_BINDINGS.md、00_governance/CURRENT_RUN_STATUS.md、00_governance/RESEARCH_DATA_ARCHIVE_AND_CHATGPT_REVIEW_POLICY_V1.2.md、00_governance/SCIENTIFIC_FIGURE_POLICY_V1.0.md、Universal Research Standard V2.1，以及WP15-B V1.2/V3.1正式协议、源代码、窗口审计、正式Fit回执、WP15-B PV投影完整审计和本工作包PROTOCOL。

## 研究者本轮正式授权
2026-11-27明确授权三个模块工程准备通过后执行6个正式开发域Fit：LD-1、WD-1、PV-1分别使用Seed42/3407。不得再要求逐模块重复批准。该授权不包括Test访问、超参数搜索、追加Seed或自动组合模型。

## 执行方式：一个端到端任务，不要拆成多轮等批准
1. 核对实际HEAD、工作区、运行进程与资源；不得覆盖或中断既有冻结运行。
2. 完成三模块源码映射和协议核对，确认B0实现与工作包设计无接口冲突。
3. 在独立WP16目录实现三模块、配置、训练入口、恢复机制、预测导出、指标、绘图脚本。
4. 运行所有单元测试、合成训练/反向/优化器/恢复测试、Test访问哨兵、真实数据只读前向、资源测试。
5. 若某模块的合成门禁或真实前向门禁失败，仅阻断该模块；其余独立且通过门禁的模块继续。
6. 通过门禁的模块直接执行对应两个正式Seed Fit，无需再等待研究者逐模块批准。6 Fit按资源情况串行执行，支持中断恢复；不允许复用其他Seed的权重/优化器/scaler。
7. 执行Val保护、Cold-Val专项评价及完整逐Seed/逐日/逐目标报告。
8. 生成精选真实科研图、FIGURE_MANIFEST、指标表、运行清单、SHA256、审计收据、复现命令。
9. 更新HANDOFF、RESEARCH_STATUS、CHANGELOG、CURRENT_RUN_STATUS、逐轮科研日志和工作包索引，提交main并逐文件回读核验。

## 强制科学边界
- Train only用于拟合/scaler/差分统计；Val用于选模与保护；Cold-Val只评价；Test 12-20—12-31完全封存。
- 固定L720/H96、15min、未来Oracle-weather、V3.1 split、Train-only统计。
- 训练预算严格继承V1.2实际冻结配置；如协议/源码/注册表不一致先查清，不能静默变更。
- 正式Fit必须有真实Backward/Optimizer.step，但只作用于授权Train窗口。
- 不使用Cold-Val调参；不在运行中挑最好Seed；不以Cold-Val选择损失权重。
- PV物理投影必须在物理单位下执行，transition不得粗暴归零。
- 不自动把三个模块组合；每个模块独立Fit与报告。
- 禁止Test载荷读取、Test预测、Test指标或Test图件。
- 不修改WP15-B历史结果、E0正式选择、原协议及原始资产。

## 停止条件
真实数据访问越界、窗口或scaler来源不一致、PV物理掩码语义不一致、训练配置无法确认、Checkpoint/恢复事务损坏、Test哨兵触发、输出SHA不一致时，立即停止受影响模块并保存失败证据。不要通过放宽断言继续运行。

## 最终回执必须包含
Task ID；输入/输出Commit；每模块工程门禁；合成测试；正式Fit完成矩阵；Seed/Checkpoint/epochs/updates；Val保护逐项结果；Cold-Val关键指标；真实图件；SHA远端核验；未完成项；Fit/推理/Test访问统计；Final Test封存状态；一条可复现PowerShell入口和恢复命令。

 
---

# 2026-11-27执行授权与研究目标澄清（当前有效覆盖条款）

本节只修正Codex执行权限及研究定位，不改变前述模型结构、数据划分、输入输出合同或科学超参数。

## A. 人工正式运行

研究者本人负责启动WP16正式运行。Codex只完成正式运行前的工程准备，不得启动正式Fit、正式训练、正式Val/Cold-Val推理评价或Checkpoint选择。即使工程与协议门禁全部通过，Codex也必须停止在`ENGINEERING_READY / HUMAN_RUN_REQUIRED / FIT_COMPLETE=NO`。

Codex应交付唯一正式PowerShell启动命令、dry-run/preflight、恢复、状态查询和停止命令。正式命令不得在Codex工程验收过程中调用；只有研究者本人手动执行后，才进入正式Fit阶段。

## B. 真实数据准备边界

允许合成数据完整训练/反向/优化器/保存恢复测试。允许在Train数据上进行有限只读、无梯度前向冒烟测试，只检查接口、shape、finite和资源，不保存正式预测、不计算指标、不运行正式推理。禁止Val/Cold-Val正式模型推理、评价或选模；禁止Final Test任何访问。

## C. WP16科学定位

WP16当前为“全天气Train训练、寒潮Cold-Val优先选择的目标专属动态预测模型”。Train使用全部344天合法窗口，其中冻结标签台账记录12个ECF阳性日、328个阴性日、4个未知日；不进行寒潮子集训练或寒潮重加权。输入包含历史功率/天气、未来Oracle天气和日历，没有显式ECF/GB事件标签、寒潮严重度或低温过程阶段编码。

Cold-Val为2022-12-13至17连续五日。七日Val为12-13至19，其中五日Cold-Val、两日12-18/19 Aux；不得把这两日或整个七日Val表述为广泛正常天气验证。Cold-Val五天属于一个连续留出时段，不是五个独立寒潮事件。

因此WP16能检验目标专属动态模块对Cold-Val预测的改善，不足以证明寒潮过程感知、跨独立寒潮事件泛化或广泛正常天气非劣化。后续如需寒潮专属机制，应在WP16结果审阅后另立阶段，不临时改变本工作包。

## D. 不变项

V3.1、L720/H96、15min、Oracle-weather、Train-only统计、Seed42/3407、LD-1/WD-1/PV-1模型设计和Final Test SEALED保持不变。
