# WP17-R1 V1.0｜Train-only历史检索支持性审计Codex任务书

Task ID：WP17-R1-P2-TRAIN-ONLY-RETRIEVAL-SUPPORT-20261129  
Input Commit：47a06a9406cf90b249e9e1166b3ded3a063b53bc  
状态：DESIGNED_NOT_EXECUTED / NO_RETRIEVAL_MODEL / NO_FIT

## 1. 目标

不是训练RAFT，也不是证明RAFT已有效。只回答：12月13–19的七个开发Query，是否能从V3.1 Train候选库中找到时间上可用、过程状态相似、候选Value一致且具有描述性迁移价值的历史案例？重点分析12月14日负荷谷值/下降响应是否存在历史支持。

## 2. 唯一数据和时间边界

Train 33024点，32209个合法stride=1窗口；Context 192点；Val 672点。Query仅七个固定日Query，Cold-Val五日、Val-Aux两日。Final Test SEALED。

每个候选s：
- Key [s,s+720)；
- Value [s+720,s+816)；
- 候选天气/日历与Value 96个槽严格对齐；
- 全部候选字段必须落在Train；
- available_at为Value最后槽时间，必须早于Query issue time。

Query：
- 历史P/W 720点，合法包含截至起报的历史Context；
- Future Oracle weather 96点；
- Calendar 96点；
- WP17状态序列480×8（历史384+未来96）；
- 未来真实功率不进入Query对象、相似度函数、Top-K、权重或筛选。

同时建立：
A. TRAIN_AVAILABLE：所有合法Train候选且available_at早于Query起报；
B. HISTORY_DISJOINT：候选完整Key+Value必须在Query历史窗口起点之前结束。

两种候选池分开报告。A可能包含已出现在Query历史中的候选，B用于判断真正独立历史案例支持。

## 3. D0–D7视角与K

严格沿用WP14 Layer-A：
D0 shared Power-only Pearson；
D1 target-specific Power-only；
D2 D1+Calendar；
D3 D1+Historical Weather；
D4 D1+Future Oracle Weather；
D5 D1+Historical+Future Weather；
D6 D5+Calendar；
D7 D6+Continuous Cold-state。

K={1,5,10,20}。

所有字段的名称、单位、来源、原生频率和时间语义必须追溯冻结source mapping。天气按Train-only均值/SD标准化；方向sin/cos保持冻结定义。PV不得虚构GHI/DNI/云量。diffuse字段只有在源文件证明语义与单位后才能作为辐照特征。天气1h四槽复制不代表15min独立气象。

Power Pearson保留原基准；另报水平差、Ramp/一阶差分差，不能以Pearson高代表Value一定有用。多视角融合按Query内百分位秩归一后等权，不用Cold-Val调权。

原RAFT温度Softmax参数只有在定位并核实冻结原协议/源码后才允许原样复现；找不到则不猜tau、不搜索tau，主结果使用Top-K等权Value参考。

## 4. 候选多样性与Value质量

每个Query/目标/视角/候选池/K输出：
- Top-K候选ID、Key/Value起止、日期、available_at；
- 各视角原始分数、百分位秩、融合分数；
- 不同日期数、低温连续段数；
- 候选窗口时间足迹两两重叠率、相邻窗口聚集；
- 贪心非重叠Top-K数量；
- 候选Value水平、幅值、峰谷、Ramp、边界跳变；
- Top-K Value离散度/分歧；
- Load候选Value中大幅向下Ramp/低谷响应覆盖情况，阈值只由Train候选Value分布确定。

连续低温段只按Train q10物理温度阈值从连续T序列形成；不使用ECF/GB标签定义候选。

## 5. 防泄漏硬门禁

将retrieve.py和evaluate_values.py分开：
- retrieve只读Query历史、Oracle未来天气、Calendar、物理状态、Train Key/Value库；不接收Query未来真实功率；
- Top-K和权重保存后写RETRIEVAL_QUERY_LOCK.json并计算SHA；
- evaluate_values.py只能读取锁定后的Top-K与Val未来真实功率，评价Top-K Value；
- 测试：将Query未来真实功率随机替换/扰动，Top-K ID、分数、融合排名、权重必须逐位不变；
- 证明候选Value不包含Val、Aux或Test时间戳。

若先读未来真实功率再排序、调K、调权或选视角，整个审计BLOCKED。

## 6. Retrieval-only评价

主结果为Top-K等权联合Value均值。对Wind/PV/Load分别报告MAE/RMSE/nMSE/R²、日内相关、Ramp MAE/相关、峰谷时差和幅值比；PV分开day/night/transition/boundary。

对照：
- lag96；
- WP17 E0已归档预测；
- Top-K retrieval-only Value；
- Random retrieval：K=20、固定随机种子42/3407、100次重复；
- Key-Value mismatch：保持Top-K Key排序，按预注册固定非零错配置换候选Value。

旧WP14旧split结果不是V3.1公平基线。不存在同域冻结RAFT输出时如实登记。

## 7. 特别问题：12月14日负荷谷值

不使用目标未来Load参与排序。Top-K锁定后，独立评价：
- Top-K候选未来Load是否包含显著下降/谷值响应；
- 候选Value首点与Query最后观测的水平差；
- 候选Value均值、谷值和谷值时间的离散程度；
- retrieval-only均值Value对12月14日真实Load谷值和Ramp的事后误差；
- D6与D7的候选集合差异。

由此区分：Train没有类似事件、Key没有找到类似事件、Key相似但Value不同、多个Value互相冲突。不得把任一种情况直接写成天气因果。

## 8. 解释边界与RAFT重入

七个Query不是七个独立事件，Cold-Val五日是同一过程，Aux两日不是普通天气验证。不得调参、选最优K、用Val拟合融合权重或宣称泛化。

按协议给出SUPPORT_PRESENT / SUPPORT_CONDITIONAL / SUPPORT_INSUFFICIENT。结果只决定是否值得设计下一版Cold-aware RAFT协议，不自动授权模型工程或正式Fit。

本任务书不单独授予真实数据检索计算权限；执行前必须检查EXECUTION_AUTHORIZATION_V1.0.json。