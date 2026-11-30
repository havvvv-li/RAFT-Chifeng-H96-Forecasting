# HRET图件任务整合审阅：继承V1.1.0六张机制图并新增两张预测图

- 日期：2026-11-30
- 输入main HEAD：d0115a7c362c5eb5c73ea3b3fe24494c06f59716
- 状态：SOURCE_REVIEW_COMPLETE / INTEGRATED_PLAN_PROPOSED / NO_CODEX_EXECUTION_AUTHORIZED
- 相关工作包：`06_workpackages/retrospective_retrieval_figures/RAFT-HISTORICAL-RETRIEVAL-FIGURES-V1.1.0-20261130/`

## 1. 对上一轮回复的纠正

上一轮ChatGPT给出的“六图最终任务”没有提交GitHub，也没有实际读取和逐项继承V1.1.0已归档工作包。该指令将F05/F06改作预测曲线，错误地挤掉了V1.1.0原已定义的两张补充机制图。本轮已重新读取V1.0.1合同、V1.1.0 START_HERE、FIGURE_SPEC、DATA_SOURCE_BINDINGS、FIGURE_SELECTION_AND_ACCEPTANCE_CONTRACT、CODEX_EXECUTION_PROMPT、相关审阅报告/决策/日志、V1.0.1真实执行报告、WP15-A曲线候选审计报告/表/Receipt及多日曲线策略。

## 2. 已归档图件状态与原始设计

- HRET V1.0.1：F01–F04四张真实图已完成并归档，目录为`12_figures/historical/RAFT_CHIFENG_H96_LOCAL_R1A_20261123/RETRO_FIGURES_20261130_V1_0_1/`，不可覆盖。
- HRET V1.1.0：已有独立工作包和冻结的六图设计，状态为DESIGN_FROZEN / WORKPACKAGE_ARCHIVED / READY_FOR_CODEX / EXECUTION_PENDING；六张新图尚未由Codex实际完成。不得把设计包说成已生成六张图。

V1.1.0六图原始定义必须完整保留：
1. F01：WP10 Top-20历史候选窗口双层时间轴＋局部放大；完整Key–Value足迹；rank 1/4/5/9/18高亮。
2. F02：WP14 D4-PV检索-only价值对照；误差与相关性分开，用哑铃/点线图；底部保留11-28/29/30三日D0/D4 RMSE，含反向日。
3. F03：D4-PV三日支持结构热力图；参考日期数、完整足迹重叠、相邻候选对；有效邻居约20只作注释。
4. F04：WP10 Multi完整九条目标—日期记录；weighted Value future correlation与Value dispersion热力图＋Key相似度—未来Value相关性散点图；字段不得混淆。
5. F05：WP10 Uni-PV Top-20历史未来Value候选轨迹；浅灰候选轨迹、rank 1/4/5/9/18高亮和候选分布带；有合法映射时才叠加目标日真实曲线。它是历史候选Value，不是端到端预测。
6. F06：同一低温Query日D4-PV与D4-Wind候选支持结构对照；有本机LFS并通过身份映射时画候选时间足迹，否则只画已核验汇总点图；不虚构窗口。

## 3. 统一视觉要求（继承V1.1.0）

- 所有标题、坐标轴、图例、注释和图注中文化；必要英文缩写可保留并配中文解释。
- 图注置于整张图最下方。
- 六图不能以柱状图为主体，按原规范采用双层时间轴、哑铃/点线、热力图、热力图+散点、多轨迹折线/分位带、PV/Wind支持结构对照等多样学术图型。
- 颜色语义、字体、字号、线宽和边距统一；PNG 300 dpi + SVG。
- 不用平滑/插值掩盖原始轨迹或缺失。

## 4. 新增预测曲线图：应作为F07/F08，不替换F05/F06

新增两张图属于WP15-A端到端预测结果，必须与F01–F06的WP10/WP14检索诊断分开叙述和标注，不得拼成同一个实验的因果链。

### F07：Cold-Val连续3天预测曲线
- 使用WP15-A已归档`DEVELOPMENT_FIGURE_SOURCE.npz`。候选审计Receipt记录其SHA256为`494c3500881253b14c7cf8fc3bfa50dc76f0366bbf577141df209a7df6f91b4a`，Cold-Val/dates、truth及B0/B1/B2 Seed0 C槽成员已读取，源shape=(3,96,3)。
- 可优先绘制同Seed 0、C槽、B0无检索与B2检索的连续三天PV曲线；必须把11-28、11-29、11-30三个真实日期全部保留，不能只挑两天拼成三天。
- 11-28与11-30的既有候选指标/曲线可作为窗口检查；11-29若在原NPZ中有合法逐点输出，必须自然包含在完整三日曲线中。
- 该对照是同Seed不同训练实验臂各自C槽（B0 epoch18，B2 epoch6），不是同Checkpoint检索开关干预。
- 优先同Seed配对。只有现有归档数据支持且确有必要时，才可考虑其他Seed的代表性案例；若跨Seed，则标记为非配对展示案例，不能解释为严格检索收益。

### F08：Ordinary-Val连续5–7天预测曲线
- 只从已有归档WP15-A预测输出中寻找真实连续5–7天窗口，PV优先，Wind/Load备选。
- 先同Seed、同模型臂、同目标、同日期窗口配对；若汇报视觉效果需要跨Seed精选，允许形成代表性非配对案例，但实际值必须是同一真实时间窗口，且后台保留Seed/Checkpoint/实验臂来源映射。
- 不得把Cold-Val与Ordinary-Val拼成一条曲线；不得在单条曲线中切换Seed；不得拼接不连续日期。
- 如果当前归档没有Ordinary-Val逐点预测，不得新增Forward或预测来补齐；如实将F08标为不可绘制并报告原因。

## 5. 证据和解释边界

- F01–F06是WP10/WP14历史检索候选、检索-only Value及支持结构证据。D4含未来Oracle Weather，不能称为真实天气预报条件下的端到端预测收益。
- F07/F08是WP15-A已归档模型预测结果。B0/B2为不同训练臂，不是同Checkpoint开关干预；Seed0两个单日案例不能代表跨Seed稳定增益。
- 允许精选最好看的代表性窗口/Seed用于阶段汇报；图面可不显示Seed，但Manifest/图注/报告必须保留实验身份、日期、目标、验证域、Checkpoint、Seed和数据源。
- 长窗口可使趋势更易阅读，但不能宣称消除了峰谷误差；可增加误差下方面板或局部放大，不能通过缩放或平滑隐藏误差。
- 不将跨Seed、跨日期或跨实验臂结果无缝拼接成自然连续的单条曲线。

## 6. 建议的集成交付

建议保留V1.1.0原六图并新增F07/F08，形成八图组合：
- 第一组F01–F06：历史检索机制与候选支持证据；
- 第二组F07–F08：WP15-A端到端预测代表性曲线。

如汇报版面不容纳八张，可在PPT中拆页/选择主图；不应在工作包层面静默删除已经批准的F05/F06。

## 7. 本轮状态与授权

本轮完成历史档案核对并纠正上一轮不完整建议；只提交审阅与整合建议，不签发新的Codex执行指令，不授权任何新绘图、训练、Forward或检索计算。下一步需先据本记录形成正式V1.2.0集成工作包/执行指令，确认后再交Codex。Final Test保持SEALED。
