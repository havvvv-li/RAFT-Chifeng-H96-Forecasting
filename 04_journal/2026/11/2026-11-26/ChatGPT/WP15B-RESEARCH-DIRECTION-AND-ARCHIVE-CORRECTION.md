# 2026-11-26 | ChatGPT | WP15B-RESEARCH-DIRECTION-AND-ARCHIVE-CORRECTION

- Task ID: `CHATGPT-WP15B-RESEARCH-DIRECTION-AND-ARCHIVE-CORRECTION-20261126`
- Repository: `havvvv-li/RAFT-Chifeng-H96-Forecasting`
- Branch: `main`
- Input main HEAD: `9b62f471e2d3338529787c1d1ecf0cb50fbd009f`
- Role: ChatGPT research analysis, decision-boundary correction, and turn archive
- Status: DISCUSSION_ARCHIVED / PDF_TRANSFER_PERMISSION_UNCHANGED / CURVE_DIAGNOSIS_PENDING / NO_NEW_FIT_AUTHORIZATION

## 1. Researcher questions and feedback

研究者指出，上一轮ChatGPT答复再次没有呈现逐轮科研记录与GitHub提交，质疑是否遗忘强制协同规则。研究者同时讨论：
- 10份WP15-B V1.2真实预测PDF是否可以直接上传私人GitHub仓库及当前ChatGPT对话，认为私人仓库和私人电脑不必过度限制；
- 低温样本支持不足是否可由相似检索缓解；
- 当前模型缺少显式低温过程状态表征；
- H96直接预测是否存在局部动态、Ramp、峰谷和相位跟踪不足；
- 风光荷多目标是否存在负迁移，是否应考虑动态路由、目标专属分支、部分共享及自适应协同。

## 2. Mandatory collaboration protocol rechecked

本轮实际读取：
- `AGENTS.md`；
- `00_governance/TURN_ARCHIVE_AND_CONTINUITY_PROTOCOL_V1.0.md`；
- `00_governance/RESEARCH_COLLABORATION_PROTOCOL_V1.0.md`；
- `00_governance/SCIENTIFIC_FIGURE_POLICY_V1.0.md`；
- `10_experiments/WP15-B/V1.2/SPLIT_V3.1/2026-11-26_FORMAL/RESTRICTED_ASSET_ACCESS_REGISTER.csv`；
- `12_figures/wp15b_v12/REAL_RESULTS_20261126/README.md`；
- WP15-B V1.2正式结果报告、HANDOFF、RESEARCH_STATUS及最新科研日志。

制度要求每轮（包括文字讨论、短答、确认、方案比较）均须：
1. 记录研究问题、证据、判断、用户决定与助手建议；
2. 写入 `04_journal`；
3. 更新 `HANDOFF.md` 与必要状态/变更记录；
4. 写前核对最新main HEAD，提交后回读确认；
5. 如未成功提交，明确报告，不能声称完成。

研究者本轮的提醒成立。此前讨论内容未在当时同步提交；本记录为后续补记，不把过去未提交的回复追认为已归档。

## 3. Correction: real PDF transfer permission

上一轮ChatGPT曾肯定建议直接上传10份真实PDF。这一肯定答复与当前仓库登记不一致，现予以撤回。

当前可直接核实的资产事实：
- `RESTRICTED_ASSET_ACCESS_REGISTER.csv` 中真实图件的 `transfer_permission=none`；
- `12_figures/wp15b_v12/REAL_RESULTS_20261126/README.md` 将真实PDF标记为 `REAL_RESTRICTED_LOCAL`，说明包含真实观测与逐点预测，保留本机；
- 同一访问登记对预测NPZ、Checkpoint等混合/受限资产也标记为无外传权限。

因此本轮不上传PDF、PNG、截图、NPZ或Checkpoint，也不以格式转换规避登记。研究者关于放宽权限的意见记录为**待明确的权限变更提案**；本轮未获得明确的、已登记的范围变更，故不擅自修改访问清单。若研究者明确决定变更，须将具体资产类别、目的地（私人GitHub、ChatGPT或两者）、用途及许可来源/责任声明写入新版本访问登记，再按新登记执行。私人仓库属性本身不会自动改变现有资产登记。

## 4. WP15-B V1.2 factual baseline

依据最新远端结果报告及图件索引：
- WP15-B V1.2 / SPLIT V3.1：E0–E4 × Seed 42/3407，共10/10 Fit完成；
- 200 Epoch、201,400次已提交优化器更新；70/70正式输出SHA核验；
- 正式选择为 `E0 / NO_ENHANCEMENT`；
- E1–E4未产生满足冻结Cold主选及七日Val保护规则的稳定综合增益；
- 已生成196份真实PDF、1753页；180/180预测诊断PDF验收；两条E1独立分支轨迹未保存，保持已登记缺项；
- 本轮未访问本机PDF或NPZ，未进行新增预测、推理或训练；
- Final Test保持 `SEALED`。

**关键范围澄清：WP15-B V1.2不是检索实验。** E0是无检索基础预测器，E1–E4分别测试水平—动态结构、Ramp loss、幅值loss和软相位加权。它没有Key-Value检索，也没有显式低温过程状态编码。因此E0胜出只说明本轮基础预测器候选中E0按冻结规则最优，不能解释为RAFT检索机制失败。

## 5. Research hypotheses and current interpretation

以下均为待检验假设，不是已确认根因，也未冻结为新协议。

### H1. Low-temperature sample support
V3.1 Train的冻结ECF-B2阳性日为12天，低温样本覆盖有限。相似检索可能通过调用训练库中相似历史工况，提升稀缺知识的可访问性；但不能创造训练库中不存在的工况。必须评价近邻的真实性、多样性、事件覆盖、相似度区分度、Value有效性和对预测的净增益，不能以“找到低温近邻”直接等同于“有效知识迁移”。

### H2. Explicit cold-process representation
当前WP15-B输入含历史天气和未来Oracle天气，但没有专门的低温过程状态序列编码。可研究快速降温冲击C、持续极冷/累积暴露R及其阶段演化（降温、极冷维持、恢复），并探索多尺度过程编码。C/R非互斥。该方向尚未进入WP15-B V1.2，不得把未来建议写成当前模型已有机制。

### H3. H96 dynamic response
直接一次性输出96个15分钟点，可能出现局部变化跟踪不足、Ramp幅值收缩、峰谷相位偏移或过度平滑。现有聚合指标对Wind和Load Ramp响应弱提供线索，PV白天Ramp相关相对较好；但“长时域信息损失”仍是解释性假设，必须通过逐日曲线、峰谷时刻、差分/Ramp、幅值和相位诊断验证。不能仅凭R²或Ramp相关系数确定模型内部原因，也不能把Ramp loss未胜出解释为动态建模已无价值。

### H4. Multi-target negative transfer
Wind、PV、Load的物理响应不同，完全共享表示可能引起任务冲突。候选方向包括部分共享、目标专属编码/解码、共享—专属专家及条件自适应路由。应先分析逐目标误差、共享层梯度余弦相似度/范数及不同天气状态下的冲突，再决定是否引入复杂MoE或动态路由。现阶段尚无新结构决策。

## 6. Integrated research concept (proposal only)

可探索的长期概念为：
`低温工况感知的检索增强与风光荷共享—专属协同预测`。

潜在模块包括：
1. 基础多源时序编码；
2. 多尺度低温过程状态编码；
3. 历史天气—功率联合检索；
4. 目标专属动态解码及共享—专属自适应融合；
5. 物理一致的多目标输出。

该图景仅是研究候选框架，不是已批准的WP16–WP19协议，不代表所有模块必须同时实现。后续须先以诊断证据决定优先级，采用逐步加入与消融，避免一次混合多个机制而无法归因。

## 7. Recommended next step and authorization

首要建议仍是WP15-B V1.2开发域曲线诊断，而非立即新增Fit：
- 首轮候选为E0–E4 × Seed42/3407各一份，`checkpoint=C`、`domain=Cold-Val`、`projection=raw`、`target=all`，共10份；
- 对比水平偏差、幅值、峰谷时移、Ramp方向/幅值、日间/过渡段及种子一致性；
- 当前访问登记未变前，真实PDF只在本机审阅；对外仅提交获准的非敏感聚合文字；
- 不训练、不新增推理、不改变Checkpoint、不读取Final Test；
- 曲线诊断完成后再决定基础预测结构、低温过程编码、检索重设计和多任务协同的先后关系。

本轮没有冻结WP16–WP19，没有批准新Fit，也没有改变WP15-B V1.2或V3.1。

Final Test: `SEALED`.
