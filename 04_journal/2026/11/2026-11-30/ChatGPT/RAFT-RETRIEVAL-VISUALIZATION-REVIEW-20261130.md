# RAFT赤峰H96｜相似检索机制可视化与科研进展汇报方案审阅
日期：2026-11-30（北京时间）
Task ID：RAFT-RETRIEVAL-VISUALIZATION-REVIEW-20261130
Repository：`havvvv-li/RAFT-Chifeng-H96-Forecasting` / `main`
Input HEAD：`d98a8926e2e93f1b1dc0ab11280e5caca500234c`
性质：科研讨论、图件方案建议与项目身份纠正；未启动实验，未修改冻结图件合同。

## 1. 研究主线身份纠正
研究者明确更正：当前对话是RAFT赤峰2022极端低温风光荷H96研究；PRDFA-CfN是另一条独立研究主线，先前提及PRDFA-CfN是口误。当前仓库及活动工作包继续以RAFT-Chifeng-H96 / WP17-CPA / WP17-R1为准，不再把PRDFA-CfN或CPADS工作包当作本项目映射问题。

## 2. 本轮核对的正式依据
在输入HEAD `d98a8926e2e93f1b1dc0ab11280e5caca500234c` 下重新读取WP17-R1 V1.0.1 START_HERE、RESEARCH_DIAGNOSTIC_PROTOCOL、TRAIN_ONLY_RETRIEVAL_SUPPORT_TASKBOOK、OUTPUT_AND_ACCEPTANCE_CONTRACT、FIGURE_CONTRACT、SCI_FIGURE_POLICY、HANDOFF、RESEARCH_STATUS、PROJECT_BINDINGS及CURRENT_RUN_STATUS。
WP17-R1 V1.0.1仍为已授权P0–P3、等待Codex执行；本轮远端无新增执行回执。检索任务定位为Train-only历史检索支持性审计，不是训练RAFT、不含检索模型Fit，也不证明RAFT已经有效。不得把检索审计误写为已接入预测器的端到端融合机制。

## 3. 冻结检索合同摘要
- Split V3.1，15min，L720=720槽=180h，H96=96槽=24h。
- Query：Val七个固定H96 Query；12-13至12-17是同一个Cold-Val连续过程，12-18至12-19为Val-Aux两日，不作为七个独立事件。
- 候选：Train-only 32,209个stride=1窗口。候选Key=[s,s+720)，Value=[s+720,s+816)，Key/Value及元数据全部属于Train。
- 候选available_at必须早于Query issue time。报告TRAIN_AVAILABLE与HISTORY_DISJOINT两池；后者进一步排除完整Key+Value已进入Query历史的候选。
- D0–D6为既有相似视角；D7-WP17为主扩展，D7-WP14为独立历史对照。D7-WP17使用480×8连续状态序列，前384槽为历史96h，后96槽为目标日24h；8通道为T*、I、C24、C48、R24、R72、D、U。D7-WP14保留原20维温度摘要。两个D7不得同时加入同一融合。
- K={1,5,10,20}；各视角在Query内部作百分位秩归一、等权融合；Top-K Value主结果等权平均，不使用未经冻结的Softmax tau权重。
- Query未来真实功率不得进入Query对象、排序、候选筛选、Top-K或权重。先锁定RETRIEVAL_QUERY_LOCK及SHA并通过未来真值扰动测试，再由独立Value评价入口读取Val未来真实功率。
- 未来Oracle天气是离线条件，不等于业务NWP。

## 4. 建议的科研可视化证据链（建议，不构成协议变更）
A. 检索机制流程图：Query历史Key、未来Oracle天气/Calendar/WP17状态；Train-only候选Key-Value库；可用性/历史不重叠筛选；D0–D6与两个分离D7视角；Query内秩融合；Top-K锁定；锁定后Value评价。用明显边界表示未来真实功率不可参与排序。
B. Query–Top-K案例图：选择有明确研究意义的Query（例如12月14日Load下降/谷值失配），展示Query历史、Top-5候选Key历史形态、候选Value未来96点轨迹、等权Top-K Value均值与候选离散度。锁定后才可叠加Query真实未来功率作为事后评价，并注明不参与检索。
C. 候选时间足迹/多样性图：时间轴展示Top-K候选Key和Value日期区间、available_at、候选间重叠、不同日期/低温段数和贪心非重叠数量，防止stride=1窗口被误认为多个独立历史案例。
D. D7-WP17距离解释图：以8通道×（历史384槽/未来96槽）热力图或贡献条形图展示标准化距离分解；另展示D6与D7-WP17 Top-K身份变化。D7-WP14单独作20维历史摘要对照，不与WP17合并。
E. Top-K Value一致性图：对K=1/5/10/20展示候选Value轨迹、等权均值、候选离散度，以及风光荷各自幅值、峰谷、Ramp和边界跳变；离散度仅是候选分歧，不是校准预测区间。
F. Retrieval-only与负对照：比较Top-K Value、lag96、归档E0、Random retrieval和Key-Value mismatch；显示各Query/目标的误差及Ramp表现。七个Query逐一呈现，Cold-Val五日作为一个连续过程汇报，Aux两日单列，不作显著性推断。
G. Load下降响应支持图：对12月14日Load重点显示候选Value中的向下Ramp/谷值覆盖比例、谷值时刻与幅值离散、锁定后Top-K均值相对真实未来Load的误差。区分“没有相似Key”“Key相似但Value不一致”“候选Value之间冲突”等情况，不作天气因果归因。

## 5. 汇报建议与边界
主汇报建议采用4–5张图：①检索流程与防泄漏机制图；②Query—Top-5候选Key/Value案例图；③候选时间足迹与D7状态距离分解图；④Top-K Value一致性和K敏感性图；⑤Retrieval-only/Random/mismatch/E0对照图，Load下降响应可作为重点局部面板。
完整审计保留R1-F08至R1-F12，不用汇报精选图替代完整七Query、双候选池、两个D7对照及负对照证据。

当前V1.0.1 FIGURE_CONTRACT已经覆盖：R1-F08候选支持时间线；R1-F09 Top-K Value一致性；R1-F10 Retrieval-only价值；R1-F11 Load下降响应支持；R1-F12 RAFT重入证据。本轮建议只是汇报组织方式，不新增计算、不改K、不调权、不改相似度、不改数据划分。

## 6. 解释边界
- 当前P2只是历史检索支持性审计，不是训练完成的RAFT模型，也没有检索融合预测器的端到端增益结果。
- 候选Key相似不等于Value可迁移；必须同时展示Value一致性与负对照。
- Top-K相邻窗口可能来自同一段Train事件，必须展示时间足迹和非重叠多样性。
- 不把原始相似度分数跨视角直接比较；秩融合结果与原始分数分开标注。
- 不把候选离散度称为概率置信区间。
- 不把七个Query称为七个独立寒潮事件。
- Oracle天气必须明确标记为离线条件。
- 本轮只讨论与归档；未运行真实检索、未生成真实结果图、未读取Final Test、未新增Fit。

## 7. 本轮决定与下一步
研究者已确认当前主线是RAFT，不是PRDFA-CfN。建议先按既有授权完成WP17-R1 V1.0.1 P0–P3，再依据真实Top-K、Value和负对照输出制作汇报图。此建议不修改既有授权，不自动启动Codex或任何实验。
