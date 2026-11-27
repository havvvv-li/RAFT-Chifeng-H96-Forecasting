# 2026-11-27 | ChatGPT | WP16-TSM科研上下文恢复与Codex工程接续

- 仓库：`havvvv-li/RAFT-Chifeng-H96-Forecasting`
- 分支：`main`
- 本轮初始输入HEAD：`2afa78c3226b8298fda540b000089431b6f0ff86`
- WP16执行补充Commit：`252173bfcc1c0a0af02a1f5524c924f764c4fdd9`
- 任务ID：`WP16-TSM-ENGINEERING-AND-6-FITS-20261127`
- 本轮性质：科研上下文恢复、WP16任务书审阅、Codex工程执行接续；未启动本机工程、训练、预测或推理。

## 1. 真实仓库状态

已通过授权GitHub连接核验仓库为Private，默认分支main。初始HEAD为`2afa78c3226b8298fda540b000089431b6f0ff86`。最新提交仅修正PV夜间Ramp宏平均值：2.465替代旧值2.435。其父提交`95f52752da897445f9588932fe3800da6c28c27b`完成WP15-B PV投影全分区配对审计，并记录研究者对WP16三个专属模块及6个Fit的条件授权。

本轮读取AGENTS、HANDOFF、RESEARCH_STATUS、RESEARCH_RESUME_PROMPT、PROJECT_BINDINGS、CURRENT_RUN_STATUS、逐轮归档/科研绘图规范、PRDFA V2.1采用说明、RAFT归档政策V1.2，以及WP16 START_HERE/CODEX_TASK/PROTOCOL。WP16原工作包三份文件均在main且可读取。

## 2. 研究事实基线

WP15-B V1.2/V3.1：E0–E4 × Seed42/3407共10/10 Fit，20 Epoch/项，20,140更新/项；正式选择E0 / NO_ENHANCEMENT。WP15-B是无检索基础预测动态增强实验，不可据此判断RAFT检索机制失败。

E0诊断：Wind Ramp Pearson约0.282–0.308、幅值比0.574–0.729、峰值时差约3.25–3.80h且Seed敏感；Load Ramp Pearson约0.145、幅值比约0.261–0.314、P90/P95召回极低；PV全天指标掩盖day/night/transition差异，日照Ramp幅值偏小、raw夜间波动、边界Ramp放大。PV投影审计显示：非负投影修复负值；night_projected将night置零，但不改善day MAE/Ramp，且night-transition boundary Ramp宏平均高于nonnegative。最新正确夜间Ramp宏平均为2.465。

## 3. WP16正式任务与授权

研究架构为“共享长期上下文编码器 + 目标专属局部动态解码器”：
- LD-1：负荷多尺度局部动态残差；
- WD-1：风电多尺度天气条件动态及峰值/转折相位诊断；
- PV-1：物理约束输出及日照—过渡区动态。

研究者已在2026-11-27明确授权三个模块完成工程准备、合成验收及相关门禁后，执行LD-1/WD-1/PV-1 × Seed42/3407共6个正式Train-only Fit。该授权不包括Test、超参数搜索、追加Seed或自动组合。V3.1、L720/H96、15min、Oracle-weather、Train-only scaler和Final Test SEALED均保持。

## 4. 科研审阅发现的执行风险

WP16文件已存在，但正式Fit前仍需核对协议能否唯一确定全部科研参数：
1. PV统一段要求raw C槽指标选模，PV专属段又要求Val/C选择使用物理投影，存在直接口径冲突。
2. PV可微raw违规辅助项没有明确公式/固定权重；主投影损失计算坐标也未明确。
3. Load低通趋势—残差分解的滤波定义及损失权重需核实；Ramp辅助监督定义/权重需核实。
4. Wind天气通道条件注入、Ramp方向/幅值辅助头权重及相位输出训练/诊断属性需核实。
5. 训练预算必须以实际WP15-B源码/配置/注册表交叉核对，不能只照抄工作包文本。

Codex可以完成源码映射、参数核验、独立工程实现、单元/合成/恢复/资源/绘图验收和真实数据只读前向；不得自行填补未冻结的科研参数。只有工程门禁与协议门禁均通过的模块，才能依据既有授权执行对应Fit。存在歧义的模块应保留工程成果并标记FIT_BLOCKED_PROTOCOL_GAP。

## 5. Codex接续与本轮限制

WP16原CODEX_TASK中的输入Commit `0de0a55...`是历史编写锚点；新增执行补充文件记录本轮实际输入HEAD `2afa78c...`，Codex必须同步最新main，不得回退旧Commit。新增文件：`06_workpackages/wp16_target_specific_modules/WP16-TSM-V0.1-20261127/CODEX_EXECUTION_ADDENDUM_20261127.md`。

本轮尝试读取Codex工作区状态的连接工具返回内部错误，因此没有确认Codex工作区、dirty状态或本机Runner实况；不得把工具错误解释为“无Runner”。本轮没有启动Codex执行，也没有Fit/预测/推理/Test访问。

## 6. 本轮归档与下一步

新增本日志和Codex执行补充，并更新HANDOFF、RESEARCH_STATUS、PROJECT_BINDINGS、CURRENT_RUN_STATUS、CHANGELOG。下一步由Codex同步最新main，执行WP16工程准备与协议完整性核验；若门禁全部通过，按既有授权执行相应6 Fit；若存在未冻结参数，只阻断受影响模块并提交审阅材料。Final Test持续SEALED。
