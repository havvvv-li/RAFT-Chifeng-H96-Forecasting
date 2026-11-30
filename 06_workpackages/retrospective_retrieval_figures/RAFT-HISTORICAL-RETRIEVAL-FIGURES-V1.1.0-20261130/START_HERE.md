# RAFT 历史相似检索六图重设计工作包 V1.1.0

- Task ID：RAFT-HISTORICAL-RETRIEVAL-FIGURES-V1.1.0-20261130
- Repository：havvvv-li/RAFT-Chifeng-H96-Forecasting（Private）/ main
- 输入 main HEAD：5ec6cc47c7880a621825100780bca908fb17c76f
- 状态：DESIGN_FROZEN / WORKPACKAGE_ARCHIVED / READY_FOR_CODEX / EXECUTION_PENDING
- 前序版本：V1.0.1 已完成并保留，不覆盖、不删除

## 1. 本版目标

对 HRET-F01–F04 进行实质性视觉重设计，并新增 F05、F06。六张图构成“候选可获得性—候选质量—支持多样性—目标迁移差异—未来Value轨迹—目标适用边界”的连续证据链。

本版重点改进图形类型、信息组织、中文标注和可解释性，不改变 WP10/WP14 历史实验定义、数据划分、候选池、指标口径或模型。

## 2. 六张图

1. F01：历史候选窗口分布与低重叠代表样本。采用全局时间轴＋局部放大时间轴，Top-20 全部保留，rank 1/4/5/9/18 高亮；Key窗口与Value窗口用不同颜色。
2. F02：D4-PV 检索-only 价值对照。以哑铃图/点线图替代柱状图，分开误差类与相关性类指标；底部用逐日连线展示 11-28、11-29、11-30 的 D0/D4 RMSE。
3. F03：D4-PV 三日支持结构热力图。以三日期×支持指标矩阵展示参考日期数、完整足迹重叠、相邻候选对；有效邻居约20且三日几乎相同，只作为注释，不再占用一个柱状面板。
4. F04：WP10 Multi 目标Value迁移差异。用日期×目标的加权未来Value相关性热力图、Value离散度热力图，以及 Key相似度—未来Value相关性散点图；完整保留9条目标—日期记录。
5. F05：Uni-PV Top-20 历史未来Value轨迹。使用本机已存在的 WP10 RETRIEVED_VALUE_TRAJECTORIES.npz，目标成员 Uni-PV_2022-11-28_p1，预期形状20×96×1。20条候选轨迹以浅灰细线呈现，rank 1/4/5/9/18高亮；可绘制候选分布带，但必须标注为历史候选分布，不能称为置信区间。只有在目标日真实PV曲线及其时间/归一化映射核验通过时才叠加真实曲线，并标注“目标日真实轨迹（事后对照）”。本图不是端到端模型预测。
6. F06：同一低温日下 PV/Wind 检索支持结构对照。优先使用本机已有 WP14 RETRIEVAL_TOPK_CASES.csv，分别展示 2022-11-28 D4-PV 与 D4-Wind 的20个候选时间足迹；右侧用点图比较参考日期数、平均足迹重叠和相邻候选对。若候选级文件无法读取或映射未通过，只使用已核验的汇总值绘制对照，不伪造时间窗口。

## 3. 已核验的关键证据

- D4-PV 三日聚合：D0/D4 RMSE=219.6475/179.4824；MAE=191.0743/155.0101；日内相关=0.8911/0.9307；差分相关=0.7265/0.7470；Ramp MAE=23.4821/19.3681。
- D4-PV 逐日 RMSE：11-28=318.98/197.38；11-29=145.61/179.87；11-30=142.47/158.56。必须同时展示正向与反向日期。
- D4-PV 支持：三日参考日期数=8/6/7；平均完整足迹重叠=0.3164/0.3517/0.3681；相邻候选对=14/16/14；有效邻居约20。
- D4-Wind 11-28 支持：参考日期数=1；平均完整足迹重叠=0.9914；相邻候选对=19。与同日 D4-PV 对照可呈现目标间支持结构差异。
- WP10 Multi 2022-11-30 period=1：PV weighted Value future corr=0.9487；Wind=-0.6410；Load=0.3021。共享Key并不保证不同目标的未来Value同等可迁移。
- WP10 本机历史Value轨迹NPZ：SHA256=126723d2112294629c17e734f49ce33127f2b530e121fecbd63197e63b718bb0；1,632,204 bytes；852个数组；目标成员形状20×96×1。它只证明候选Value数组存在，不代表Query/Key原始轨迹或目标日真值已经完成映射。

## 4. 重要科研边界

当前 HRET 历史检索证据主要是检索候选、检索-only Value离线评价和候选支持诊断。当前 WP14-FIT V1.1 文件状态为“9 FITS FROZEN / FORMAL FITTING NOT AUTHORIZED”，不能将其工程准备或Dry-run结果冒充正式拟合预测。

因此：
- F05 是历史候选未来Value轨迹展示，不得标成“加入检索后的模型预测曲线”。
- 不得把 WP15-B/WP17-CPA 等未使用相似检索的预测曲线拼接为“检索增强模型”。
- 只有发现同一模型任务、同一目标、同一日期、同一Seed、同一数据域的已归档配对预测结果，才允许另行绘制真正的无检索/有检索端到端曲线；本工作包不新增Fit或Forward。
- HRET检索数据没有Seed维度，不得人为补Seed。
- D4使用future Oracle Weather，图注必须标明“检索-only离线评价/未来Oracle天气条件”，不得表述为真实业务天气预报条件下的端到端收益。
- 五个非重叠候选窗口不等于五个独立天气事件。
- 候选Value分布带不等于预测置信区间。
- Final Test继续SEALED。

## 5. 视觉与文字规范

- 所有标题、坐标轴、图例、注释和图注使用中文；模型缩写、PV/Wind/Load、Key/Value等必要术语可保留并配中文解释。
- 每张图的图注放在整张图的下方，不放在上方或图内角落。
- 不再以柱状图作为六张图的主体表达。
- 六张图分别采用时间轴放大图、哑铃/点线图、热力图、热力图＋散点图、候选轨迹扇形图、双目标候选时间足迹图。
- 配色语义统一：真实目标深色；被强调的PV或选定候选使用高对比色；其余候选用浅灰；Wind作为边界参照使用低饱和色。
- 300 dpi PNG＋SVG；中文字体优先使用 Microsoft YaHei/SimHei/Noto Sans CJK SC；禁止乱码、窜行、图例遮挡和过小字号。

## 6. 输出

- 工作包：06_workpackages/retrospective_retrieval_figures/RAFT-HISTORICAL-RETRIEVAL-FIGURES-V1.1.0-20261130/
- 绘图脚本：07_src/historical/RAFT_CHIFENG_H96_LOCAL_R1A_20261123/RETRO_FIGURES_20261130_V1_1_0/
- 测试：09_tests/historical_retrieval_figures/RETRO_FIGURES_20261130_V1_1_0/
- 图件：12_figures/historical/RAFT_CHIFENG_H96_LOCAL_R1A_20261123/RETRO_FIGURES_20261130_V1_1_0/
- 回执：10_experiments/historical/RAFT_CHIFENG_H96_LOCAL_R1A_20261123/RETRO_FIGURES_20261130_V1_1_0/
- 报告：13_reports/historical/RAFT_CHIFENG_H96_LOCAL_R1A_20261123/RETRO_FIGURES_20261130_V1_1_0/

本工作包只准备绘图与归档，不授权模型训练、拟合、前向推理、检索重算、Top-K重排、LFS下载或Final Test访问。
