# WP17 V1.0 六Fit前证据保全与效率决策
Input HEAD: bb043f09a46d05fdb6010f63ccd95f28dbe14d03
Task ID: WP17-V1-EVIDENCE-RETENTION-AND-EFFICIENCY-DECISION
状态：建议沿用已验收release，人工启动前先status；不要求再次P0/P1，不新增Fit，不自动执行任何后处理。实际本机启动状态未核验。
依据：本轮回读PRELAUNCH_REVIEW和CURRENT_RUN_STATUS；结合上一轮实际阅读的campaign_wp17.py、cpa.py、diagnostics.py、evaluation.py、paired.py、transactions.py、figures.py、process.py、synthetic_acceptance.py、P0_STATISTICS及SYNTHETIC_BENCHMARK。远端HEAD未见修复提交。未在本机运行任何程序。

## 1. 决策与证据保全
五项发现尚未修复。核心训练路径不改，保留原release f73040e2c30b301b4248b9181aa564ae7e70005dc021d27754305d7ad0c83b5d、D/DS/W×42/3407和E0复用。现在不改alpha、阈值、窗口、结构、损失、预算、选模。
正式运行前status必须无活跃锁、无异常；若尚未运行直接原formal；若中断按原resume。正式运行由研究者本人。保留每Fit C.pt、V.pt、LAST.pt、RUN_MANIFEST、EPOCH_LOG、DEVELOPMENT_PREDICTIONS.npz、MECHANISM_EVIDENCE.npz、VALIDATION_METRICS/METRICS_LONG、PROTECTION、COMPLETE、SHA、图件及E0原始双Seed资产、开发数据身份和冻结源码。不删除或覆盖历史输出。正式结束先核对6/6、120 epochs、120840 updates、完整性及数值有效性，再做补证。若必要资产实际缺失，阻断相应结论，不假定一定可恢复；能由冻结权重再推理的优先再推理而非重训。补证使用新独立路径，不修改已冻结release及原COMPLETE哈希绑定输出。

## 2. 正式运行后集中补证任务清单（预先登记，待真实运行完成及研究者授权后执行）
A. 固定Checkpoint状态Probe：DS两Seed分别以C槽冻结参数、eval/inference_mode编码合法Train状态，拟合Train-only OLS；同一C的Val Z评估八状态相关、误差和支持数。可按完整32209窗口发生次数，必要时流式累积充分统计；不做预测模型反传、优化器更新或新增Fit。原第20轮在线、dropout且参数变化的Probe保留但标记探索性，不能替代正式Probe。建议增加以当前温度T*为输入的同样Train-only线性Probe参照，检验Z是否携带超越瞬时温度的过程信息；Probe可解码不等于因果或一定对预测有用。
B. 严重度配对：用既有E0 C原始预测、完全相同的真值、日期、Train SD和状态/分层定义补齐E0的severity_rows，统一计算W−E0、D−E0、DS−D各目标/Seed/日期及样本支持。仅已保存数据后处理。
C. 条件机制证据：已有C/V注意力、context/delta、Z、Query变化、gamma/beta和zero-Z/reverse-time预测，计算干预前后同真值误差、预测差值、逐日逐目标动态指标及状态分层；zero-Z过有bias的Linear不等于完全禁用，reverse-time不是随机置乱。另可使用独立诊断脚本将条件Query增量置零、FiLM设gamma=beta=0做严格路径关闭，分别/联合关闭；固定C权重、开发域、无反传/更新、先核对原始预测复现。模型依赖诊断不是重新训练消融或气象因果。比较尺度注意力总质量及按token数归一（180/45/8），防止尺度数量混杂。
D. 严重度饱和：Cold-Val均值.983028、480/480正值，Aux均值1、192/192正值；W权重只用于Train，故此不破坏W与E0拟合比较，但不能证明留出过程内每级严重度均获改善。按原始I/C24/C48/R24/R72/D/U及未截断相对尺度进行描述性连续响应和分组，阈值仅Train或固定物理定义；报告无支持的区间，不按Val事后调训练权重。未来若有证据需要非饱和映射或事件泛化，另签协议和Fit，当前不做。
E. 集中出具三研究内容证据矩阵：D-E0一般时序匹配；DS-D完整低温状态+条件Query+FiLM联合贡献；W-E0训练加权独立贡献。保留12项保护、双Seed方向、日内动态、原始和投影PV指标、失败结果。不得用可视化代替预测增益，或宣称单独编码/Query/FiLM训练消融已经完成、连续加权优于二元权重已证实、5日为独立事件或Aux为普通天气。图件及补证源代码、输入/输出SHA、数值表及回执另行归档。

## 3. 效率决策
真实合成benchmark是预先驻留GPU的100步计算循环（D .139266s/step、DS .191375、W .112124）；并非正式train_batch数据构造、CPU↔GPU传输、诊断、验证及绘图端到端测量。6 Fit基准纯训练17834.58s≈4.95h，8h为计划窗口而非实测。已知冗余：D/W计算未使用的state；D/DS各目标重复共享K/V；逐batch多次误差拷贝及逐epoch无用的注意力flatten；最后训练epoch在线Probe后续需重算。冻结原release暂不修改，不减少Epoch或Fit，不并行抢单GPU。
节省量必须实测。全120840步若平均减少1/5/10/20ms，则约2.014/10.07/20.14/40.28min；若仅作用D/DS或D/W四Fit共80560步，按相应步数计算。30min工程成本的纯时间盈亏平衡要求全六Fit平均至少14.90ms/步（或四Fit约22.34ms/步），未含风险和审阅成本。未测差值不声称可节省某个百分比。当前只记录真实epoch耗时、后处理开销（现有log的epoch seconds不含该轮后续LAST写入，不能等同完整wall time），不为未知收益重发release。未来若确定需要优化，在隔离副本、合成端到端配对benchmark上验证输出/梯度和恢复等价，再决定是否发布新版本；不得改变科学合同。若当前已开始运行不停止、不改源码。
## 4. 权限
本轮为设计/审阅归档，非Codex执行授权扩张；后处理任务已登记，待正式运行完成及研究者明确授权才执行真实开发编码/推理。无真实训练、预测、更新或Test载荷访问，Final Test SEALED。未证明预测效能；开发域只有连续5日，不能保证科研增益或独立事件泛化。
