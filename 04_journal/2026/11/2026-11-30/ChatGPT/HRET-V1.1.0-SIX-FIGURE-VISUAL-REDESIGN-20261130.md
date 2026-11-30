# HRET V1.1.0 六图视觉重设计决策与工作包归档

- 日期：2026-11-30
- Task ID：RAFT-HISTORICAL-RETRIEVAL-FIGURES-V1.1.0-20261130
- 角色：ChatGPT科研审阅、图件设计、工作包编制
- 输入main HEAD：5ec6cc47c7880a621825100780bca908fb17c76f

## 本轮审阅

读取main实际HEAD、AGENTS、HANDOFF、RESEARCH_STATUS、RESEARCH_RESUME_PROMPT、逐轮归档协议、科研绘图政策、HRET V1.0.1工作包、数据源绑定、Codex执行指令、图件Manifest、资产审计和审阅报告。读取并检查了仓库中的HRET-F01–F04实际PNG。

## 对现有图件的判断

F01仅展示Top-20候选时间足迹和rank-first非重叠选择，不是Query/Key原始气象轨迹叠加；F02、F03、F04主体均为柱状图，英文标题/轴标/图例/图注较多，图型缺少差异化。F04第三面板没有真正画Key相似度与未来Value相关性的散点关系。F03有效邻居约20且三日几乎不变，视觉权重过高。

## 关键科研边界

当前WP10/WP14历史检索图件属于检索支持和检索-only Value离线证据。WP10本机RETRIEVED_VALUE_TRAJECTORIES.npz已核验存在，SHA256 126723d2112294629c17e734f49ce33127f2b530e121fecbd63197e63b718bb0，目标Uni-PV成员形状20×96×1；但它是候选未来Value，不是Query/Key原始曲线。只有在真实目标曲线的目标、时间、通道和归一化映射通过后才可叠加。

WP14-FIT V1.1正式拟合仍未授权，不能把当前历史检索诊断误写成端到端检索增强预测曲线。不得混用WP15-B/WP17-CPA预测。HRET无Seed维度，不补造Seed。

## 本轮决策

建立HRET V1.1.0六图工作包：
F01双层候选时间轴＋局部放大；
F02指标哑铃/点线＋逐日RMSE；
F03支持结构热力图；
F04Value相关性/离散度热力图＋Key—Value散点；
F05Top-20未来Value候选轨迹；
F06同日PV/Wind候选支持结构对照。

全部图中文字中文，图注放在图下方，PNG 300dpi＋SVG。V1.0.1不覆盖。无新Fit、训练、Forward、检索重算、LFS下载或Test访问。

## 下一步

Codex按V1.1.0工作包一次性完成六图绘制、资产映射审计、合成验收、报告和main归档。Final Test继续SEALED。
