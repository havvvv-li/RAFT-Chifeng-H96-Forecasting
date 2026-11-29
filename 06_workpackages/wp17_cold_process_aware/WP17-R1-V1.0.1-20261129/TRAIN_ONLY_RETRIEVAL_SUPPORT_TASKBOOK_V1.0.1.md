# WP17-R1 V1.0.1｜Train-only历史检索支持性审计Codex任务书

Task ID：WP17-R1.0.1-P2-TRAIN-ONLY-RETRIEVAL-SUPPORT-20261129  
Input Commit：95a0af924d7d25be8a86fb387c3e382dc657418e  
状态：METHOD_FROZEN / EXECUTION_NOT_AUTHORIZED / NO_RETRIEVAL_MODEL / NO_FIT

## 1. 目标

不是训练RAFT，也不是证明RAFT已经有效。只回答：V3.1七个Val Query能否从Train候选库找到时间上可用、过程状态相似、未来联合功率Value具有一致性与描述性迁移价值的历史案例。重点审查12月14日Load谷值/下降响应是否有独立历史支持。

## 2. 固定数据与时间合同

Train=33024个15min点；完整L720/H96候选窗口=32209个stride=1窗口。Context=192点，只可作为Query合法历史，不得入库。Val为七个固定H96 Query；12-13至12-17为同一Cold-Val连续过程，12-18至12-19为Val-Aux两日。Final Test 2022-12-20至12-31 SEALED。

候选start=s：Key=[s,s+720)，Value=[s+720,s+816)；天气/日历与Value 96个时间戳对齐；Key、Value和元数据全部落在Train；available_at为Value最后时间戳，必须早于Query issue time。

Query含历史功率/天气720点、未来Oracle天气96点、未来Calendar96×13、WP17状态480×8。未来真实功率不得进入Query对象、rank函数、相似度、候选筛选、Top-K或权重。

候选池分开构造：
A. TRAIN_AVAILABLE：完整Train候选且Value最后时刻早于Query issue time。
B. HISTORY_DISJOINT：在A基础上，候选完整Key+Value的exclusive end不晚于Query历史窗口起点，排除已出现在Query历史中的案例。
两池都报告；HISTORY_DISJOINT是独立历史案例支持主解释。

## 3. D0-D6与D7版本

D0：共享三目标Power-only Pearson。  
D1：目标专属Power-only Pearson。  
D2：D1+Calendar。  
D3：D1+Historical Weather。  
D4：D1+Future Oracle Weather。  
D5：D1+Historical Weather+Future Oracle Weather。  
D6：D5+Calendar。  
D7-WP17（主）：D6+WP17 480×8连续低温状态序列。  
D7-WP14（历史对照）：D6+WP14原20维温度过程摘要。

K={1,5,10,20}。D7-WP17与D7-WP14是两个独立替代扩展；每次只将其中一个附加到D6，禁止二者同时进入同一融合得分。所有视角先在单个Query、单个候选池内转为百分位秩，再等权融合，不在Cold-Val学习权重。

### 3.1 D7-WP17精确480×8评分

严格复用07_src/wp17_cpa_v1/process.py的physical_states与state_window。状态通道顺序：T*、I、C24、C48、R24、R72、D、U。

Query和候选均生成480×8状态序列，严格调用process.state_window(states,start)=states[start+336:start+816]：前384槽对应start+336…start+719（目标起报前96h），后96槽对应start+720…start+815（目标日24h）。Query与候选使用相同绝对15min索引语义，不得局部reshape或平移。Query后96槽温度来自Oracle-weather；候选后96槽温度来自其Train Value对应真实天气。15min绝对时间索引连续，不按窗口局部reshape四槽。

标准化参数使用D+S C槽Checkpoint的ColdEncoder mean/sd缓冲区；q10/q20/μT/σT及状态通道统计严格复用process.fit_statistics基于Train唯一小时温度样本T[:33024:4]及其有效Train状态行计算的参数。P0核验两个Seed的C/V缓冲区一致，并与Train-only process.fit_statistics输出一致；不一致即D7-WP17 BLOCKED，不另拟尺度。

令S_q、S_c为Query与候选状态序列：
D(q,c)=mean over 480×8 of ((S_q−S_c)/σ_j)^2
score_WP17(q,c)=−D(q,c)，越大越相似。

8通道等权、480时间槽等权，不学习权重、不做DTW、不做时间平移、不在Val调尺度。额外报告历史384槽距离、未来96槽距离和8通道贡献，不改变主排序。分块计算，不一次性物化32209×480×8数组。D7-WP17作为D6一个额外视角参与等权百分位秩融合。

### 3.2 D7-WP14原版历史摘要对照

精确保留归档WP14 retrieval.py原始20维温度摘要：
- 历史Key末端6h/24h/72h窗口各5项：均值、最小值、首末变化、低温正部暴露均值、相对窗口最小值的恢复量；
- 候选Value未来24h同样5项。
q10阈值和20维候选均值/标准差只由Train拟合。Query由720历史温度与96点Oracle未来温度按原函数生成。score_WP14为负标准化均方距离。
D7-WP14单独作为D6一个额外视角进行等权秩融合，不与D7-WP17同时加入。

### 3.3 其余视角字段合同

必须追溯冻结source mapping、INPUT_EVIDENCE和V3.1派生源码：
- Wind：风电功率、ground_wind、direction_sin/cos、temperature；
- PV：PV功率、源文件确认语义的diffuse_radiation、temperature；不得假设GHI/DNI/云量；
- Load：负荷功率、temperature、humidity、Calendar。
天气原生1h、四槽复制；不得把复制值当成独立15min天气观测。字段语义或单位不能证实则排除主视角并标记UNSUPPORTED。

Power Pearson是形状相似度；另报水平偏差、Ramp/一阶差分差。Top-K Value主结果采用等权均值；不得搜索或在Val调Softmax温度。归档WP14代码存在τ=0.1辅助函数，但V1.2正式协议未将其冻结为本任务主权重规则，R1不将其称为正式RAFT权重。

## 4. 候选多样性与Value质量

逐Query/目标/视角/候选池/K报告Top-K ID、Key/Value日期与起止、available_at、原始分数、秩、融合分数、不同日期数、低温段数、时间足迹重叠、相邻窗口聚集、贪心非重叠Top-K数、Value水平/幅值/峰谷/Ramp/边界跳变、Top-K Value离散度。Load另报候选Value覆盖向下Ramp/低谷的比例，阈值只由Train Value分布确定。

D7-WP17额外输出逐通道、历史384/未来96距离贡献；D7-WP14输出20维字段和Train标准化参数。连续低温段只按Train q10物理温度阈值构造，不使用ECF/GB标签。

## 5. 防泄漏硬门禁

retrieve.py和evaluate_values.py必须是两个独立入口：
1. retrieve只读Query历史功率/天气、未来Oracle天气、Calendar、WP17状态、Train Key/Value库；函数签名和Query对象不含Query未来真实功率。
2. Top-K、分数、秩、融合分数和权重保存后写RETRIEVAL_QUERY_LOCK.json及SHA。
3. 独立评价函数只能在锁定后读取Val未来真实功率。
4. 自动测试：扰动评价端未来真实功率，锁定SHA、Top-K ID、分数、排名、权重逐位不变；retrieve接口拒绝future_power字段。
5. 证明候选Value所有时间戳均在Train；Val/Aux/Test绝不入库。
任何真值先参与排序、调K、调权、选视角，整个审计BLOCKED。

## 6. Retrieval-only评价与负对照

主结果为Top-K等权联合Value均值。Wind/PV/Load分别报告MAE/RMSE/nMSE/R²、日内相关、Ramp MAE/相关、峰谷时差、幅值比；PV另分day/night/transition/boundary。

对照：lag96；WP17 E0已归档预测；D0-D6、D7-WP17、D7-WP14 retrieval-only；Random retrieval（K=20，每个Query使用Seed42和3407各100次无放回随机抽样）；Key-Value mismatch（保持原Top-K Key排序，Value ID按合法候选数组循环偏移floor(N/2)位，固定且可复现）。负对照不参与主融合或参数选择。旧WP14旧split结果不是V3.1公平基线。

## 7. 12月14日Load谷值支持

目标未来Load不参与排序。锁定Top-K后独立评价候选未来Load是否包含显著下降/谷值响应、Value首点与Query最后观测的水平差、候选均值/谷值/谷值时间离散程度、retrieval-only均值Value对真实谷值和Ramp的事后误差，以及D6/D7-WP17/D7-WP14候选集合差异。

区分Train没有类似事件、Key没找到类似事件、Key相似但Value不同、多个Value互相冲突。不得归因于天气因果。

## 8. 解释边界与权限

七个Query不是七个独立事件；Cold-Val五日是同一过程；Aux两日不是普通天气验证。Oracle天气检索只是离线条件上限，不等于业务NWP。D7结果仅作开发域描述性支持审计。

本任务书不单独授予执行权限。只有EXECUTION_AUTHORIZATION_V1.0.1.json对应字段获研究者明确授权后，方可读取开发NPZ并运行真实检索。