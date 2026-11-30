# Codex一次性执行指令：HRET历史检索六图重设计 V1.1.0

Task ID：RAFT-HISTORICAL-RETRIEVAL-FIGURES-V1.1.0-20261130
Repository：havvvv-li/RAFT-Chifeng-H96-Forecasting
Branch：main
输入基线Commit：5ec6cc47c7880a621825100780bca908fb17c76f
工作包：06_workpackages/retrospective_retrieval_figures/RAFT-HISTORICAL-RETRIEVAL-FIGURES-V1.1.0-20261130/
正式协议：00_governance/SCIENTIFIC_FIGURE_POLICY_V1.0.md；00_governance/TURN_ARCHIVE_AND_CONTINUITY_PROTOCOL_V1.0.md

## 一、执行目标

在真实Windows本机研究工作区，读取本工作包全部文件，重新设计F01–F04并新增F05/F06，一次性完成六张真实图、脚本、最小合成验收、Manifest、运行回执、资产审计、科研审阅报告和main归档。

V1.0.1已完成，严禁覆盖、删除或移动其历史文件。V1.1.0另建输出目录。

## 二、开始前

1. 重新读取GitHub main实际HEAD，安全同步；不reset、不clean、不force push。
2. 读取AGENTS、HANDOFF、RESEARCH_STATUS、RESEARCH_RESUME_PROMPT、CURRENT_RUN_STATUS、PROJECT_BINDINGS、逐轮归档协议、科研绘图政策及V1.1.0工作包全部文件。
3. 检查本机仓库git status和当前运行任务；不得中断其他工作。
4. 按DATA_SOURCE_BINDINGS逐项核验源SHA。若源文件身份不符，停止该图对应分支并报告，不自行替换。
5. 仅检查已存在的WP10 NPZ和WP14 LFS本地缓存；禁止自动下载LFS。

## 三、严格授权边界

允许：读取绑定的开发域CSV/JSON/NPZ；核验文件SHA、数组成员、shape、时间轴和字段映射；确定性筛选与绘图；对已保存数据进行不改变定义的简单统计复算。

禁止：新Fit、训练、backward、optimizer update、参数更新、模型forward、检索重算、Top-K重新搜索或重排、改变数据划分/候选池/Checkpoint/指标定义、Final Test访问、自动下载LFS。

所有计算计数必须为Fit=0、training=0、forward=0、backward=0、optimizer update=0、retrieval recomputation=0、Top-K search/reorder=0、Final Test access=0。Final Test SEALED。

WP14-FIT V1.1当前为9 FITS FROZEN / FORMAL FITTING NOT AUTHORIZED。不得把工程准备或Dry-run称为正式预测结果。不得把WP15-B/WP17-CPA等未使用相似检索的预测曲线冒充检索增强模型结果。

## 四、六图执行细则

严格按FIGURE_SPEC_V1.1.0.md执行：
- F01：Top-20完整时间足迹双层时间轴＋局部放大，保留原rank，选中1/4/5/9/18。
- F02：四种检索视角五指标哑铃/点线图，分开误差和相关性；下方逐日D0/D4 RMSE双线/哑铃，三天全部保留。
- F03：三日D4-PV支持结构热力图；有效邻居约20作为注释。
- F04：weighted Value future correlation热力图、Value dispersion热力图、Key相似度—未来Value相关性散点图；9条记录全部保留。
- F05：从本机RETRIEVED_VALUE_TRAJECTORIES.npz读取Uni-PV_2022-11-28_p1，预期(20,96,1)。20条候选Value轨迹与rank 1/4/5/9/18高亮。先审计是否存在合法候选权重；不存在则中位数/分位带，不造权重。真实Query日PV曲线只有在目标日期、通道、96点时间轴、归一化/逆归一化全部核验后才叠加，且标为事后真实轨迹。不得称为端到端预测。
- F06：同日D4-PV与D4-Wind支持结构对照。只在WP14 LFS本机缓存存在且候选身份/窗口映射正确时画候选级双行时间足迹；否则使用汇总点图，不造窗口。

## 五、中文与视觉要求

全部图内文字中文：标题、坐标轴、图例、注释和图注。必要缩写保留并用中文解释。图注放在整张图下方。六张图不得都使用柱状图，按工作包规定采用时间轴放大、哑铃/点线、热力图、热力图+散点、多轨迹折线/候选分布带、双目标候选足迹对照等形式。

中文字体优先Microsoft YaHei/SimHei/Noto Sans CJK SC。统一色彩语义、线宽、字号、边距。PNG 300 dpi + SVG。禁止乱码、图例遮挡、标题窜行、过度装饰和过小文字。

## 六、工程交付

1. 独立绘图脚本：07_src/historical/RAFT_CHIFENG_H96_LOCAL_R1A_20261123/RETRO_FIGURES_20261130_V1_1_0/
2. 最小合成验收：09_tests/historical_retrieval_figures/RETRO_FIGURES_20261130_V1_1_0/
3. 六张真实PNG 300 dpi + SVG：12_figures/historical/RAFT_CHIFENG_H96_LOCAL_R1A_20261123/RETRO_FIGURES_20261130_V1_1_0/
4. 回执与审计：10_experiments/historical/RAFT_CHIFENG_H96_LOCAL_R1A_20261123/RETRO_FIGURES_20261130_V1_1_0/，包括FIGURE_MANIFEST.csv、FIGURE_RUN_RECEIPT.json、SOURCE_SHA_AUDIT.json、RAW_ASSET_AUDIT.md、SYNTHETIC_ACCEPTANCE.json。
5. 报告：13_reports/historical/RAFT_CHIFENG_H96_LOCAL_R1A_20261123/RETRO_FIGURES_20261130_V1_1_0/HISTORICAL_RETRIEVAL_SIX_FIGURE_REVIEW.md。
6. 更新12_figures/README.md、HANDOFF、RESEARCH_STATUS、CURRENT_RUN_STATUS、RESEARCH_RESUME_PROMPT和Codex工程日志。

## 七、归档验收

核验六图数值、图型、中文字体、图注位置、PNG/SVG解码、300dpi、源SHA、脚本、测试和Manifest。保留所有负面结果和缺失原因。提交前重新核验main HEAD，不强推；提交后逐文件远端回读和SHA核验。

Codex回执必须给出Task ID、输入/输出Commit、branch、实际本机工作区、六图状态、源SHA、测试、输出路径、资产审计、计算计数、Final Test状态和未完成事项。未通过的图标记PARTIAL/N/A，不得声称全部完成。
