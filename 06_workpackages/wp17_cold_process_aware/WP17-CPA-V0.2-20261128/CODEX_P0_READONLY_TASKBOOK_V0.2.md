> **SUPERSEDED / DO NOT EXECUTE：** 本任务书已被WP17-CPA V0.3取代。不得执行本任务书中的P0任务。当前唯一推荐设计入口为 06_workpackages/wp17_cold_process_aware/WP17-CPA-V0.3-20261128/START_HERE.md。研究者尚未批准V0.3的P0执行。

# WP17-CPA P0｜Codex只读科研审计任务书 V0.2

Task ID：WP17-CPA-P0-READONLY-AUDIT-20261128  
输入Commit：2ddadd0645e56774a16cca54899da8ed887e8066  
目标分支：main  
工作包：06_workpackages/wp17_cold_process_aware/WP17-CPA-V0.2-20261128/  
上位方案：06_workpackages/wp17_cold_process_aware/WP17-CPA-V0.2-20261128/RESEARCH_EXPERIMENT_PROTOCOL_CANDIDATE_V0.2.2.md  
权限状态：PREPARED / NOT_YET_AUTHORIZED / READ_ONLY_ONLY

## 1. 任务目标

为研究内容一、二、三的实验协议冻结提供一次性数据证据：
1. 检查多尺度低温状态是否可合法构造、是否具有足够Train支持；
2. 检查连续严重度权重是否稳定、是否过度集中于少数日期/事件；
3. 检查ECF二元权重与连续严重度权重的覆盖差异；
4. 检查共享过程编码器与目标专属调制的工程输入/输出边界；
5. 检查内部时间前推事件留出折是否具备合法样本支持；
6. 给出协议GO / REVISE / NO-GO证据，不替研究者冻结公式或授权训练。

## 2. 角色和禁止事项

Codex只负责本任务书授权的只读数据审计、脚本、图件、报告和归档。

绝对禁止：
- 正式Fit、训练、真实Backward、Optimizer.step；
- 新模型真实数据前向、正式Val/Cold-Val推理、预测或Checkpoint选择；
- 新的模型指标重算或改变WP15-B正式结果；
- 访问、解压、物化、打印或分析Final Test任何载荷；
- 修改V3.1、ECF/GB标签、WP15-B E0正式结果、历史代码或Checkpoint；
- 修改旧WP16协议或自动恢复WP16运行；
- 根据Cold-Val结果调q10/q20、权重公式或超参数；
- 后台运行、GitHub Actions自动执行Fit；
- 仅因路径/文件名相似就假定数据身份正确。

本任务书已准备但尚未获得P0执行许可。收到研究者明确的“批准并执行WP17 P0只读审计”之前，不得开始读取真实数据或运行脚本。

## 3. 开始前必须同步

1. 重新读取GitHub main实际HEAD，不能假定输入Commit仍是最新。
2. 读取AGENTS.md、HANDOFF.md、RESEARCH_STATUS.md、PROJECT_BINDINGS.md、RESEARCH_RESUME_PROMPT.md。
3. 读取V3.1最终划分、WP15-B V1.2正式协议、双Seed补充、E0正式结果、WP15-B V1.2.1 Cold-Val审阅、WP17 V0.1及本V0.2协议。
4. 核验Codex本地仓库是否干净、是否存在Runner或旧任务；不得只依赖静态status文件判断进程。
5. 若main HEAD变化，先合并后续提交，不覆盖其他窗口工作。

## 4. 数据访问边界

仅允许：
- V3.1 Train数据；
- Context/Purge仅作为合法历史上下文，不作监督目标；
- V3.1 Val开发数据（Cold-Val与Aux严格分开）；
- 已归档WP15-B E0正式开发预测、指标和图件，用于读取既有结果，不重新推理。

Final Test 2022-12-20至12-31完全SEALED。

数据源必须使用V3.1正式身份及已批准开发前缀读取路径。优先复用WP14/V3.1 core.py中scope=ordinary-diagnostic的开发前缀接口或经审计的等价流式前缀读取，limit不得超过ORDINARY_END（Train+Context+Val开发前缀）。不得调用formal-development路径，不得将包含Test的完整数组物化到内存，不得读取END长度的源荷/天气数组。若唯一可用资产无法安全限制在开发前缀，立即停止并报告，不自行复制或转换完整年度数组。

不得读取Val真实功率来选择阈值或权重；Val天气只用于过程曲线的开发描述和覆盖检查。所有阈值、标准化、权重尺度只由Train计算。

## 5. P0审计工作包

### P0-A：输入身份与时间合同
- 记录源文件路径、版本、SHA256、数据时间范围、字段、单位、时区、15min索引、小时天气复制规则。
- 复核Train 344天、Context/Purge 2天、Val 7天、Final Test仅记录封存边界。
- 验证Train 32209个stride=1窗口、96相位、L720/H96。
- 检查历史72h过程状态+目标H96编码输入的最大原始天气依赖是否为144h，是否完全落在L720历史和目标Oracle接口内。
- 输出时间索引审计、因果性说明、窗口边界测试；不读取Test。

### P0-B：低温过程量化支持审计
严格按候选公式计算Train q10/q20/σT及I/C24/C48/R24/R72/D/U/Tz：
- 输出Train-only阈值和尺度；
- 输出各特征正值比例、P50/P90/P95/P99、最大值、零值/缺测比例；
- 输出C与R重叠、快速降温但非持续低温、持续低温但无快速降温、恢复阶段的支持；
- 按冻结ECF阳性/阴性/未知标签分组描述，但不重算标签；
- 按5个已知阳性连续日期段汇总覆盖，保留日期段身份，不将其称为独立事件；
- 检查q20>q10、σT>0、P90有效、特征有限；
- 检查15min复制造成的重复结构，不宣称存在15min天气细节。

### P0-C：连续严重度权重审计
按候选S=max(fI,fC24,fC48,fR72)，比较：
- W-B二元ECF权重：阳性=3，阴性=1，未知=1；
- W-C连续权重：1+2S；
- 两种均按全部Train窗口目标槽出现次数全局均值归一。

输出：
- 唯一时间点和训练窗口槽两个层面的权重分布；
- ESS、最大权重、分位数；
- 每个冻结事件段权重贡献；
- ECF阳性/阴性/未知的权重变化；
- 96相位覆盖及stride1重叠窗口贡献；
- 连续权重是否把阈值附近、非ECF阳性但具有较高C/R的样本纳入。

如果单一事件占比过高、ESS严重下降、尺度退化或连续权重与二元权重几乎无区别，标记REVISE；不得擅自改α、改阈值或在Val上寻优。

### P0-D：能源响应描述性分析
仅做观测关联/描述，不作因果结论：
- Wind：C/I分层下的风速、风向、功率变化及Ramp响应；
- PV：低温状态与辐照、日照/夜间/过渡边界、功率及Ramp的关系；
- Load：R/D/U分层下的负荷水平、日内变化、Ramp及滞后关系；
- 控制或分层展示月份/季节、小时、风速/辐照和真实功率波动水平；
- 分清整体水平偏差、日内形状、Ramp幅值和相位。
不得用相关性证明设备结冰、积雪、采暖或因果机制。

### P0-E：内部时间前推折可行性
只核查元数据和开发前缀：
- 候选Fit前缀2022-01-01至11-27；
- 候选验证2022-11-28至12-10；
- 检查冻结ECF标签、未知日期、连续段、窗口历史合法性；
- 计算该折可用Train窗口、验证起报和逐日滚动历史几何；
- 明确11-28至30为单一连续留出低温段，不能声称多事件泛化；
- 不训练、不预测，不读取Test。

### P0-F：既有E0结果对接
- 只读WP15-B V1.2 E0 Seed42/3407的已归档预测、指标、曲线和数据合同。
- 记录E0源Commit、文件SHA、PV raw/nonnegative/night_projected身份、C/V checkpoint选择身份。
- 不重新运行E0、不重算正式指标、不修改E0选择。
- 明确新实验能否复用E0作为严格配对基线；若存在任何数据/统计/目标身份/选择差异，列出阻断项。

## 6. P0绘图和输出

必须提供可复现Python绘图脚本，并输出：
1. 低温绝对强度、C24/C48、R24/R72、D/U的Train时间序列与分布图；
2. C-R联合分布/重叠图；
3. ECF阳性、阴性、未知与连续严重度对照图；
4. W-B/W-C权重分布、ESS及事件段贡献图；
5. Wind/PV/Load分目标响应分层图；
6. 事件段覆盖和内部前推折时间轴图。

核心产物：
- P0_READONLY_AUDIT_REPORT.md
- PROCESS_STATE_SUMMARY.csv
- PROCESS_EVENT_SUPPORT.csv
- WEIGHT_AUDIT.csv
- TARGET_RESPONSE_DIAGNOSTICS.csv
- FOLD_FEASIBILITY.csv
- E0_BASELINE_BINDING.json
- FIGURE_MANIFEST.csv
- SHA256_MANIFEST.txt
- 独立脚本及环境记录
- CODEX_P0_RECEIPT.json

图件必须标明真实/描述性/合成性质、数据域、单位、Seed（如适用）和限制；不得出现Test数据。只提交科研核心结果，不提交无用缓存。

## 7. 验收标准

全部通过方可给出P0-GO建议：
- 源身份与V3.1数据合同核验；
- 不读取Test载荷；
- 所有阈值/尺度只来自Train；
- 过程特征因果、时间索引和最大144h依赖证明通过；
- q10/q20、σT、正值P90尺度有效；
- C/R状态有足够且非单一事件主导的支持；
- 连续权重ESS及事件贡献可接受；
- E0基线身份可严格对齐；
- 内部前推折明确可行或明确不可行；
- 图件、CSV、脚本和SHA完整。

如有任一关键阻断，标记P0-REVISE/NO-GO，不得继续P1或Fit。

## 8. 完成后的提交与权限

Codex须：
- 重新核对main HEAD并合并其他窗口提交；
- 将所有核心P0脚本、报告、表格、图件、日志和回执提交main；
- 远端逐文件回读并核验SHA；
- 更新04_journal、HANDOFF、RESEARCH_STATUS、PROJECT_BINDINGS及必要状态；
- 报告输入Commit、输出Commit、文件路径、实际访问范围、未完成事项。

本任务不授权任何模型训练、真实模型前向、正式预测或Test访问。P0完成不等于协议冻结。P0后由ChatGPT提出V0.3正式协议，研究者确认后才允许Codex做P1工程准备；正式Fit始终由研究者本人手动运行。


## V0.2.1结构对照补充
后续P1工程设计必须遵循同一隐藏特征接入位置：P-F人工8维状态拼接+1×1投影、P-E编码Z拼接+1×1投影、P-M-S共享FiLM、P-M-T目标专属FiLM，均位于B0目标Decoder输出与原预测头之间。P0只读阶段不得实现/运行模型，只需核查此接口与参数预算可行性。


## V0.2.2同位置接口约束
P0只审计接口可行性，不实现模型。后续P1必须让P-F、P-E、P-M-S、P-M-T统一在B0目标Decoder输出隐藏特征后、原预测头前接入：P-F人工8维状态拼接+1×1投影；P-E编码Z拼接+1×1投影；P-M-S共享FiLM；P-M-T目标专属FiLM。不得将P-E放在Decoder输入而P-M放在Decoder输出，以免混入接入位置差异。
