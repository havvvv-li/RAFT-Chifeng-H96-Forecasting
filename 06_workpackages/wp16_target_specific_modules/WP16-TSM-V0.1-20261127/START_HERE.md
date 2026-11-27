# WP16-TSM V0.1｜三个目标专属模块一体化工作包

> **CURRENT EXECUTION AUTHORITY (2026-11-27): ENGINEERING PREPARATION ONLY.** Codex must not launch any formal Fit, training, formal inference, Val/Cold-Val evaluation or checkpoint selection. The researcher will personally run formal experiments using the PowerShell command Codex prepares. This clarification supersedes all contrary automatic-run language below and in earlier task files. See `05_decisions/2026-11-27_WP16_ENGINEERING_ONLY_HUMAN_RUN_CLARIFICATION.md`.

## 2026-11-27执行权限与研究定位澄清（当前有效）

- Codex只完成正式运行前工程准备；即使所有门禁通过，也只交付`ENGINEERING_READY / HUMAN_RUN_REQUIRED / FIT_COMPLETE=NO`。
- 禁止Codex启动6个正式Fit，禁止正式Train拟合、Val/Cold-Val正式推理/评价和Checkpoint选择。
- Codex必须提供唯一正式PowerShell启动命令、dry-run、恢复、状态查询、停止命令，由研究者本人手动执行。
- WP16定位为“全天气Train训练、寒潮Cold-Val优先选择的目标专属动态预测模型”，不是寒潮专属或显式寒潮过程感知模型。
- Cold-Val为12-13至17连续五日；七日Val由五个Cold-Val日和12-18/19两个Aux日组成，不得称为广泛普通天气验证。
- 训练域、输入接口、三个模块设计、V3.1/L720/H96/Oracle-weather及Final Test SEALED不变。

状态：ENGINEERING_PREPARATION_ONLY / HUMAN_RUN_REQUIRED / FIT_NOT_STARTED / FINAL_TEST_SEALED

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
