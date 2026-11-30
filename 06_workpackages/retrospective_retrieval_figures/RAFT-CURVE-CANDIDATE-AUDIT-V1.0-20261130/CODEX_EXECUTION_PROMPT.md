# Codex执行指令：RAFT H96预测曲线候选筛选与合法性审计 V1.0

Task ID：RAFT-CURVE-CANDIDATE-AUDIT-V1.0-20261130
Repository：havvvv-li/RAFT-Chifeng-H96-Forecasting（Private）
Branch：main
工作包：06_workpackages/retrospective_retrieval_figures/RAFT-CURVE-CANDIDATE-AUDIT-V1.0-20261130/
设计基线：f146b9bb52d94adb1236b3398688cf544be7365a
任务类型：READ-ONLY EXISTING-OUTPUT AUDIT / NO NEW INFERENCE / NO FINAL FIGURE GENERATION

## 0. 直接执行目标

请在真实Windows本机研究工作区一次性完成本只读候选审计，找出最适合进展汇报的1–2组预测曲线候选。先不要绘制最终HRET六图/七图，不要改动或覆盖HRET V1.1.0已有工作包。

研究者指定的检查顺序为：WP15-B → WP10；另外必须补查WP15-A，因为仓库正式记录显示其B0/B1/B2确实包含无检索/检索模型臂。请严格按工作包的事实和限制执行。

## 1. 开始前

1. 读取main最新HEAD；确认本工作包已在main。安全同步本机仓库，不reset、不clean、不force push、不覆盖其他工作。
2. 读取AGENTS.md、HANDOFF.md、RESEARCH_STATUS.md、RESEARCH_RESUME_PROMPT.md、PROJECT_BINDINGS.md、00_governance/CURRENT_RUN_STATUS.md、逐轮归档协议、科研绘图规范、科研资产政策V1.2，以及本工作包全部文件。
3. 检查git status、当前其他运行任务和本机研究工作区路径；不得中断其他任务。
4. 只检查已存在文件。不得自动下载LFS或从云端补造本机不存在的预测资产。
5. 记录每个实际读取资产的路径、大小、SHA256、关键成员/shape/dtype和split/date/target身份。无需对无关文件做全仓库字节级扫描。

## 2. 按顺序审计

### P1 — WP15-B V1.2（无检索预测源）

按工作包列出的10个DEVELOPMENT_PREDICTIONS.npz核验。优先C槽、Cold-Val、raw、PV；同时检查双Seed和五个Cold-Val日期，必要时再查看Wind/Load。

重要事实：正式WP15-B V1.2协议明确E0–E4全部不调用相似检索、不建立Key-Value库/缓存。E0是无检索基线，E1–E4是动态/Ramp/幅值/相位实验臂。因此：
- WP15-B可以贡献高质量“实际值＋无检索预测”曲线；
- 不得将E1–E4标为检索模型；
- 不得把WP15-B曲线与其他实验检索曲线伪装成同Seed严格检索消融；
- 如果找到值得展示的单独无检索曲线，标记为BASELINE_ONLY，等待后续是否作为独立案例。

只读取合法开发Cold-Val成员。不要读取Final Test成员。

### P2 — WP10（检索预测和分支语义重点）

检查本机现有：
- L720_PREDICTION_OUTPUTS.csv；
- MULTISCALE_BRANCH_OUTPUTS.npz；
- LOCAL_FORECAST_OUTPUTS.npz；
- RETRIEVED_VALUE_TRAJECTORIES.npz；
- 对应WP10_MODEL_REGISTRY、PREDICTION_OUTPUT_AUDIT、源码和时间/归一化审计。

逐项回答：
1. 哪些模型/输出是真正最终H96物理预测？
2. 哪些只是Local branch、pure retrieval Value或中间张量？
3. 是否存在同一模型、同Seed、同日期、同目标、同H96起报下的完整无检索/有检索最终预测配对？
4. 若只有Local branch和final fused prediction，源码是否允许把Local branch作为no-retrieval counterfactual？若不能，标记BRANCH_ONLY，不得声称无检索基线。
5. 所有预测是否与同一实际值、时间轴、单位和逆归一化口径严格对齐？

只使用开发域Cold-Val；如果WP10结果只覆盖其他开发域，可登记为SECONDARY/ILLUSTRATIVE，不优先于Cold-Val。不得读取Final Test。

### P3 — WP15-A（补充检索配对）

检查现有WP15-A冻结诊断产物、B0/B1/B2定义、同Seed/C槽/Cold-Val指标和本机是否已有逐点最终预测/真值缓存。

已知报告定位：
- B0：无检索基线；
- B1/B2：检索投影和logits参与前向；
- 已有同Seed、同槽、同域、同目标的配对汇总；
- WP15-A只加载冻结权重和现成缓存，新增Fit=0。

只允许读取已有预测与现成缓存。若逐点最终预测不存在，绝不运行model forward/inference补齐；将其记为METRICS_ONLY。不得将WP14-FIT V1.1 dry-run/工程准备当成正式拟合结果。

### P4 — 必要时检查WP17-CPA

只用于确认是否有额外无检索预测案例。WP17-CPA不使用相似检索，不得标成检索预测。若P1–P3已足以形成候选，不必扩展无关资产扫描。

## 3. 严格配对和指标口径

对每个候选，验证：
- 同目标、同日期、同预测起报时间、H=96、同15min时间轴；
- 同Cold-Val或明确标注其他开发域；
- 同Seed、同C槽，最好同一冻结模型/Checkpoint；
- 同一真实值来源、同一物理单位、同一Scaler/逆变换、同一raw或projection口径；
- 检索状态由冻结协议/源码/实验注册表证明。

pair_class只能取：
- STRICT_SAME_CHECKPOINT；
- SAME_SEED_ARM_PAIR；
- CROSS_EXPERIMENT_ILLUSTRATIVE；
- UNPAIRED_OR_COMPONENT_ONLY。

不得仅凭文件名推断检索状态。不得把WP10的候选Value轨迹或纯检索Value叫做最终预测。不得把WP10 Local branch自动视为完整无检索模型。

只从现成预测/真值复算同一评价点集的MAE、RMSE、R²；必要时补充日内相关、Ramp MAE。优先使用官方已归档指标，复算仅用于配对核验，不改变既有正式选择或模型排名。单位不明则不填写绝对单位。

## 4. 候选筛选

Cold-Val优先、PV优先。筛选1–2组视觉清楚且有指标支持的候选，但完整保留所有已检查日期和注册Seed。候选需同时评价：
- 峰谷位置和时间偏移；
- 峰值/谷值幅度；
- 日内形状；
- Ramp方向和幅度；
- MAE/RMSE/R²变化。

如果单日正向但整体Cold-Val恶化，必须在报告和表格中标注“局部改善，整体无稳定增益”。如果没有合格正向检索配对，明确写明，不得制造正向故事。可以把WP15-B作为BASELINE_ONLY独立预测案例，不可声称检索收益。

## 5. 候选预览

对最有希望的1–2组制作轻量本机预览图：
- 真实值、无检索预测、有检索预测；
- 同一横纵轴、时间戳、单位和有效评价点；
- 可加一个局部放大窗；
- 不平滑、不插值伪造、不截去不利区间；
- 标注实验、Seed、日期、C槽、Cold-Val和pair_class；
- 预览不是最终图件，不进行六图/七图整体排版。

预览是否提交按科研资产政策V1.2执行；若存在个别法律/许可例外，隔离该项并记录，不阻断其余结果。

## 6. 输出文件

主要交付：
1. 13_reports/historical/RAFT_CHIFENG_H96_LOCAL_R1A_20261123/CURVE_CANDIDATE_AUDIT_20261130/CURVE_CANDIDATE_AUDIT.md
2. 10_experiments/historical/RAFT_CHIFENG_H96_LOCAL_R1A_20261123/CURVE_CANDIDATE_AUDIT_20261130/CURVE_CANDIDATE_TABLE.csv
3. 同目录AUDIT_RECEIPT.json、源资产身份/SHA核验信息。
4. 轻量预览图及Manifest（如符合政策）。
5. 可复现的最小审计/绘图脚本和必要合成检查，避免无用的重复文件。

报告必须包含：
- WP15-B、WP10、WP15-A各自是否有预测/真值/配对；
- 真实检索状态和pair_class；
- 1–2组推荐候选及推荐理由；
- 所有已检查日期/Seed和反向结果；
- 未找到/本机缺失/只有指标无曲线的文件；
- 指标口径、源路径、SHA、单位/Scaler身份；
- 是否有正向检索案例，以及整体是否也改善；
- 明确的最终图件建议：6图或7图候选方案，但只提出建议，不生成最终图。

## 7. 禁止边界（硬约束）

Fit=0；training=0；model forward/inference=0；backward=0；optimizer update=0；参数更新=0；new prediction=0；retrieval recomputation=0；Top-K search/reorder=0；Scaler fit=0；Final Test access=0。Final Test保持SEALED。

不得重选Checkpoint、改变实验定义、重新划分数据、重算标签、创建新检索缓存或把历史候选Value当作预测。不得为了完成任务而扩大到Test或执行新推理。缺失即如实登记NOT_FOUND/NOT_AVAILABLE。

## 8. 归档与回执

写前重新核验main HEAD，保留并合并期间新增提交；不强推。提交：
- 审计报告、候选CSV、Receipt、必要脚本、候选预览（若允许）；
- 更新HANDOFF、RESEARCH_STATUS、RESEARCH_RESUME_PROMPT、CURRENT_RUN_STATUS和Codex日志；
- 按需更新12_figures索引，不覆盖HRET V1.0.1或V1.1.0原文件。

提交后逐文件远端回读和SHA核验。回执必须报告Task ID、Input/Output Commit、分支、本机工作区、P1/P2/P3/P4各自状态、推荐候选、pair_class、缺失资产、文件路径、SHA、所有计算计数和Final Test状态。

本任务完成后停止，等待研究者选择1–2组候选。不得自行开始最终F01–F07绘图。
