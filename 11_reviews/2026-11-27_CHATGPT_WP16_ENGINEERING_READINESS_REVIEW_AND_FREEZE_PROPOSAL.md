# WP16工程准备独立审阅与协议冻结建议

日期：2026-11-27  
审阅输入main HEAD：`c34c64eca7ca1884cf39afa7c8c13c6d15eb7b5c`  
输入报告：`13_reports/wp16/ENGINEERING_20261127/READINESS_AND_BLOCKERS.md`  
性质：独立审阅 / PROPOSAL ONLY / NOT FROZEN / NO FORMAL RUN

## 1. 结论

当前不能启动任何WP16正式Fit。准确状态：

`ENGINEERING PARTIALLY COMPLETE / FIT_BLOCKED_PROTOCOL_GAP / HUMAN_RUN_REQUIRED / FIT_COMPLETE=NO / FINAL_TEST=SEALED`

Codex此次阻断是正确行为。三个模块的科学定义未唯一冻结，且实际新增模块尚未实现。当前`TargetResidual`仅为注入合同，`project_pv`仅为PV投影函数；公共B0测试不能替代LD/WD/PV模块验收。

## 2. 已完成与未完成边界

已完成：
- main同步及B0源码/输入映射；
- Train前缀读取和Train-only统计；
- 32,209个合法窗口/96相位边界审计；
- 六项Fit登记（3模块×2 Seed）；
- B0形状/finite/确定性；
- PV物理单位投影、night-zero、transition-positive及梯度小测试；
- Train/Test窗口哨兵；
- 合成B0反向、AdamW更新、Checkpoint恢复、临时写入保护；
- 单批真实Train无梯度前向；
- 合成B0图件。

未完成：
- LD/WD/PV实际网络与损失；
- 三模块各自的梯度/零初始化/确定性/恢复验收；
- 模块级预测导出、V/C选模、Val保护、Cold-Val评价和真实图件；
- 模块级RAM/显存/运行时间预算；
- 可运行正式Runner。

## 3. 需要纠正的工程/治理问题

1. `PROTOCOL_V0.1.md`状态仍为`RESEARCHER_AUTHORIZED_ENGINEERING_AND_FORMAL_CANDIDATE_RUNS`，正文仍有“门禁通过后执行6 Fit”的旧语句；它与当前研究者本人手动运行的授权冲突。
2. `START_HERE.md`顶部已写Human Run Required，但下方仍保留“门禁通过后执行6 Fit”和旧正式授权语句。
3. `CODEX_TASK.md`顶部覆盖条款正确，但正文仍保留旧正式Fit授权/执行步骤。应清理重复和矛盾文字，而不是继续叠加更多覆盖层。
4. `Run-WP16.ps1 -Mode status`只输出静态JSON（Fit未完成、6项登记、协议缺口），不检查Windows实时进程/锁/当前Fit；不能当作实时Runner状态。
5. `-Mode stop`当前仅输出“本轮准备未启动正式进程”，不具备未来正式Runner的安全停止功能。
6. `-Mode formal -HumanLaunch`经PowerShell层后仍会被`prepare.py`无条件拒绝；这是当前正确的保护，不应尝试绕过。
7. `PREFLIGHT_RECEIPT`中的22.6MB allocated/48.2MB reserved是单批B0前向峰值，不是三模块训练显存预算。

## 4. 安全命令判断

以下命令只进入`status`分支，不会Fit、训练、前向、读数据或访问Val/Cold-Val/Test：

```powershell
powershell.exe -NoProfile -ExecutionPolicy Bypass -File "D:\codex code\RAFT-Chifeng-H96-Forecasting\07_src\wp16\Run-WP16.ps1" -Mode status
```

但它只是静态协议/注册状态输出，不是真正的实时进程状态。Python解释器路径硬编码为`D:\ProgramData\anaconda\envs\pytorch\python.exe`，仅在该路径存在时可执行。

当前不需要重复运行`preflight`：它会重新加载冻结B0、重新跑合成B0更新/恢复测试、重新计算Train统计、重新生成合成图并覆盖预检回执。已通过时，重复执行不会解决协议缺口。

## 5. 运行时间估算

WP15-B V1.2真实历史回执：10个Fit共约5:23:04；单Fit约29.95–34.55分钟，平均约32.3分钟。WP16六个Fit均计划20 Epoch、每Epoch 1,007次更新、每Fit 20,140次更新，总计120,840次更新。

若WP16新增模块速度接近WP15-B，六Fit粗略约3:00–3:27，均值约3:14。由于新模块尚未实现且RTX 3050 Laptop GPU为4GB，不能把这个数作为正式预算。建议工程实现后仅用GPU合成张量进行每模块短时benchmark（预热+约100–200步），不触碰真实数据反向/更新；据实外推六Fit，额外保留20%–30%运行余量。当前建议预留约4–5小时，但这是计划窗口，不是已测结果。

六Fit不是不必要的额外搜索：它是3个独立模块×2 Seed的最小跨Seed复核矩阵。没有额外超参网格或第三Seed。重复跑preflight才是可避免的准备开销。

## 6. 建议的最小统一模块拓扑（待研究者确认）

为控制复杂度、减少额外运行开销，并让三个模块有可比较的工程接口，建议采用同一个轻量多尺度局部编码器模板，仅更换目标条件通道与监督：

- 输入：Train-only标准化历史功率3通道+历史天气8通道，截取最近384点；
- 局部编码器：3层因果Conv1D/TCN，kernel=3、dilation={1,2,4}、hidden width=12、dropout=0.05；
- 多尺度汇聚：最近4/16/96/384点分别做时间均值池化，拼接后投影至12维；
- 未来条件按目标注入，逐H96时刻拼接局部上下文、目标B0基线输出、指定未来Oracle天气和既有日历；
- 两层小MLP输出目标残差，末层权重/偏置零初始化，初始输出严格等于B0。
- 该模板只是一份建议；若改变工作包已冻结的TCN/局部路径含义，必须在研究者确认后再落入正式协议。

### LD-1建议定义

- 仅对Load未来真值做监督分解，不把未来标签送入模型输入；
- 固定17点（4.25小时）对称盒式移动平均，边界使用reflect padding，得到`y_trend`；`y_resid=y-y_trend`；
- B0 Load输出监督`y_trend`，Load残差分支监督`y_resid`；最终预测`yhat_load=base_load+delta_load`。
- 主损失仍保留三目标最终输出的等权normalized point MSE：`L_point=mean_t MSE(yhat_t,y_t)`，避免Load因拆成两项而相对Wind/PV失权。
- 另加`0.1*MSE(base_load,y_trend)+0.1*MSE(delta_load,y_resid)`作为职责分离辅助监督；所有项均在Train-only标准化空间计算。
- Ramp辅助损失定义为H96内部95个相邻差分误差，除以Train-only Load Ramp SD后平方均值，系数0.1（沿用WP15-B E2已有Ramp系数作为固定起点）；不再增加其他频带或多尺度损失。

### WD-1建议定义

- 使用同一轻量局部编码器；
- 未来天气只额外选用已有Oracle天气通道索引4/5/6（wind_speed、direction_sin、direction_cos），按既有Train-only变换；再拼接既有13维日历；
- 动态辅助目标采用最终Wind预测的有符号15min Ramp：`diff(yhat_wind)`对`diff(y_wind)`，除以Train-only Wind Ramp SD后平方均值，系数0.1；
- 有符号Ramp同时包含方向与幅值，不再额外设置方向分类头/幅值头，避免冗余辅助任务；
- 峰值时间偏差只作为诊断指标（沿用既有peak_timing指标），不训练额外相位头、不使用Cold-Val定义相位标签。

### PV-1建议定义

- 使用同一轻量局部编码器；未来条件只使用现有Oracle diffuse天气通道索引7和既有日历；
- raw预测先反标准化到物理功率：`raw_phys=raw_norm*train_sd+train_mean`；
- 实际输出统一为`night_projected = where(night,0,max(raw_phys,0))`；transition=`~night & ~day`允许非负正功率；
- 主点损失与Checkpoint V/C选择均使用投影后PV（换回normalized空间计算），raw只作违规诊断；
- raw违规辅助项建议：
  `L_neg=mean_{~night}(relu(-raw_phys/train_sd)^2)`；
  `L_night=mean_{night}((raw_phys/train_sd)^2)`；
  `L_violation=0.5*(L_neg+L_night)`，固定系数0.1；
- PV Ramp辅助项：对相邻点不同时处于night-night的pair计算投影后PV Ramp误差，除以Train-only PV Ramp SD后平方均值，系数0.1；这样同时保留日照、transition和night-transition边界动态监督；
- V/C选模、1.05 Val保护和Cold-Val排序统一使用night_projected PV；对照E0也用同一night mask从其raw物理预测确定性派生投影输出；raw与nonnegative仍完整报告。
- 该方案直接回应已审计事实：night_projected能消除夜间违规并改善全天MAE，但硬投影可能使night-transition boundary Ramp变差，故必须保留边界Ramp损失/指标。

## 7. 科研边界与下一步

上述第6节全部是ChatGPT推荐的协议冻结候选，不是已获研究者批准的参数，不得由Codex擅自写成正式冻结值或启动Fit。

下一步：
1. 研究者确认/修改第6节方案；
2. 将最终选择写入唯一WP16 Protocol Freeze Decision；
3. Codex清理START_HERE/CODEX_TASK/PROTOCOL/ADDENDUM中的旧矛盾授权语句；
4. 按唯一冻结协议实现三模块和模块级测试；
5. 用合成张量benchmark估算模块资源；
6. 完成工程准备后停止，交付研究者手动正式运行命令。

不变：全天气Train训练、Cold-Val优先选择；V3.1、L720/H96、15min、Oracle-weather、Train-only统计、Seed42/3407；Final Test SEALED。当前没有正式Fit、真实反向/优化器更新或Val/Cold-Val正式推理。
