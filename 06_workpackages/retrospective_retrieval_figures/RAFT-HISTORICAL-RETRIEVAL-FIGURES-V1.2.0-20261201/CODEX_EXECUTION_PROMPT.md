# Codex一次性执行指令：HRET V1.2.0八图集成绘图（轻量核心版）

Task ID：RAFT-HISTORICAL-RETRIEVAL-FIGURES-V1.2.0-20261201
Repository：havvvv-li/RAFT-Chifeng-H96-Forecasting
Branch：main
工作包：06_workpackages/retrospective_retrieval_figures/RAFT-HISTORICAL-RETRIEVAL-FIGURES-V1.2.0-20261201/
冻结输入HEAD：32a0e64d8a63a44364963990da0a6c218488801d

## 目标
基于已归档真实结果，一次性完成F01–F08。F01–F06严格继承V1.1.0原图义与数据绑定；F07/F08新增为WP15-A端到端预测曲线。只做本次绘图核心任务，避免无关工作和不必要的额外工程。

## 开始时
1. 读取main最新HEAD并安全同步；不reset、不clean、不force push，不覆盖其他窗口改动。
2. 读取本工作包全部文件及V1.1.0 FIGURE_SPEC、DATA_SOURCE_BINDINGS、验收合同；查看HANDOFF/RESEARCH_STATUS/RESEARCH_RESUME_PROMPT/CURRENT_RUN_STATUS。
3. 只检查本次绘图所需源文件，不做全仓库大审计。

## F01–F06
按本工作包FIGURE_SPEC_V1.2.0中的完整继承规范绘制，不得改义或删图：
- F01双层时间轴+局部放大，Top-20完整保留，rank 1/4/5/9/18高亮。
- F02哑铃/点线图+三日逐日RMSE，保留11-29/30反向结果。
- F03支持结构热力图。
- F04两张热力图+真实字段散点，九条记录全保留。
- F05 20条历史未来Value候选轨迹+候选分布带；不是端到端预测。
- F06同日PV/Wind支持结构对照；本机LFS不可用时用已核验汇总点图，不下载、不造窗口。

## F07：Cold-Val连续3天
- 使用WP15-A DEVELOPMENT_FIGURE_SOURCE.npz（本机路径及SHA见DATA_SOURCE_BINDINGS）。
- PV真实值+B0无检索+B2有检索；优先Seed0、C槽。
- 必须包含11-28、11-29、11-30完整三天，每天96点。SELECTED_CURVES.csv只有11-28/11-30两天，不能单独作为三日数据源。
- B0 C槽epoch18、B2 C槽epoch6；注明同Seed不同训练臂各自Checkpoint，不是同Checkpoint开关干预。
- 保留原始负值，不裁剪、不夜间置零、不平滑；单位未认证时标“原始功率尺度”。
- 源文件不存在/哈希不符/三日数组不可读则N/A，不Forward。

## F08：Ordinary-Val连续5–7天
- 只在WP15-A已有归档逐点预测中轻量只读定位；不扩展WP15-B/WP17或全仓库。
- PV优先，Wind/Load备选；真实值、B0、B2必须同一目标和完全相同连续日期窗口。
- 优先同Seed配对；必要时允许B2较优Seed与B0相对较弱Seed作为代表性非配对案例，后台记录来源，不称严格配对收益。图面可不标Seed。
- 每条曲线窗口内固定Seed/实验臂/目标；不拼接不连续日期，不混验证域。
- 若无合法Ordinary-Val连续5–7天逐点预测，标N/A并说明，不新增Forward/预测。

## 视觉
全部中文；图注在整图下方；学术常用图型、不以柱状图为主；统一字体/线宽/颜色/字号/边距。每图PNG 300 dpi+SVG。

## 禁止
不训练、不Fit、不模型Forward/Inference、不新增预测、不重算检索、不重搜/重排Top-K、不访问Final Test、不自动下载LFS、不修改冻结数据或历史产物。

## 轻量交付
只交付八图PNG/SVG（F08可N/A）、一套绘图脚本、最小FIGURE_MANIFEST.csv、简短执行回执，以及更新HANDOFF/RESEARCH_STATUS/RESEARCH_RESUME_PROMPT/CURRENT_RUN_STATUS。只做必要源文件哈希和图件可打开检查；不做全仓库审计、复杂synthetic框架、无关资产清理或额外科研分析。

输出：
- 脚本：07_src/historical/RAFT_CHIFENG_H96_LOCAL_R1A_20261123/RETRO_FIGURES_20261201_V1_2_0/
- 图件：12_figures/historical/RAFT_CHIFENG_H96_LOCAL_R1A_20261123/RETRO_FIGURES_20261201_V1_2_0/
- Manifest/回执：10_experiments/historical/RAFT_CHIFENG_H96_LOCAL_R1A_20261123/RETRO_FIGURES_20261201_V1_2_0/
- 简短报告：13_reports/historical/RAFT_CHIFENG_H96_LOCAL_R1A_20261123/RETRO_FIGURES_20261201_V1_2_0/

提交前重新核对main HEAD，不强推；提交后回读本轮核心文件和图件路径，报告实际Commit SHA。完成八图后立即停止，等待研究者和ChatGPT审阅。


## 汇报精选图与完整结果的关系

F07/F08是阶段汇报用的代表性案例图，允许按已批准规则精选窗口和Seed（跨Seed时明确为非配对案例）。它们不替代正式实验对全部注册Seed、日期和样本域的完整记录，也不构成整体性能结论。完整WP15-A汇总和逐点资产继续作为全范围证据；图件只做辅助展示，不删除或覆盖任何完整结果。
