# WP17-R1 V1.0.1｜低温状态表征、条件路径依赖与能源响应失配诊断协议

日期：2026-11-29  
设计输入Commit：95a0af924d7d25be8a86fb387c3e382dc657418e  
状态：METHOD_REVISION_APPROVED / PACKAGE_READY / EXECUTION_NOT_AUTHORIZED / NO_NEW_FIT / FINAL_TEST_SEALED

## 0. 定位与不可越界原则

WP17-R1是WP17-CPA V1.0六Fit完成后的只读机制诊断和历史知识支持审计，不是新预测模型实验，不是WP17 V1.1，不是D+S+W组合实验，也不是RAFT正式复现或拟合。

本阶段只回答已产生结果的根因，不通过新增参数、重训或验证集调参追求指标改善。

固定原则：
1. 保留WP17 V1.0六Fit、E0基线、C/V Checkpoint、预测、机制数组、日志、Release和SHA，不覆盖、不重选、不重训。
2. 所有模型诊断均使用已归档D+S两个Seed的C.pt/V.pt；D、W、E0只读取已有预测和机制证据作为比较背景。
3. 固定Checkpoint前向仅用于复现和机制干预；必须eval + inference_mode，无梯度、无Optimizer、无更新。
4. Query/FiLM严格关闭必须作用于投影输出，不是把Z置零后再经过带偏置Linear。
5. Probe拟合只用Train，验证只作描述；不得使用Val拟合Probe、选择Probe超参数或调状态阈值。
6. 检索候选库严格Train-only；Val只作为Query。Query未来真实功率只能在Top-K及权重锁定之后交给独立评价函数。
7. 不将Cold-Val五日视为五个独立事件；Val-Aux两日不称普通天气验证。
8. 所有过程阈值、归一化和尺度来自Train；ECF/GB仅允许在已完成检索排序后作事后分层描述，不进入输入、排序、筛选或权重。
9. 不读取、解码、哈希、扫描或推断Final Test载荷。
10. 任何源代码、模型或数据身份不一致，立即BLOCK，不做猜测性修补。

## 1. 固定输入身份与资产范围

### 1.1 唯一当前输入锚点

main Input：47a06a9406cf90b249e9e1166b3ded3a063b53bc。执行前Codex必须重新读取main实际HEAD并与本工作包输入锚点比较；若main有后继提交，先读取、合并事实，不得回退或强推。

### 1.2 数据与任务

唯一数据资产为WP17 V1.0已核验的Phys-v1.1-PVnonneg / Split V3.1开发前缀：
- Train：2022-01-01至12-10，33024个15分钟点；
- Context：12-11至12-12，192点，只作合法历史；
- Val：12-13至12-19，672点；
- Cold-Val：12-13至12-17，连续五日、单一留出过程；
- Val-Aux：12-18至12-19，两日辅助域；
- Final Test：12-20至12-31，SEALED，禁止访问。

任务保持L=720、H=96、15min源荷、天气原生1h四槽复制、未来Oracle-weather离线条件。Oracle不等于起报时可用NWP。

### 1.3 Checkpoint与预测资产

主要诊断对象：
- 10_experiments/WP17-CPA/V1.0/SPLIT_V3.1/WP17CPA-V1-DS-S42/C.pt、V.pt、DEVELOPMENT_PREDICTIONS.npz、MECHANISM_EVIDENCE.npz、MECHANISM_SUMMARY.json、COMPLETE.json、RUN_MANIFEST.json。
- 同目录WP17CPA-V1-DS-S3407的同名资产。

比较背景：
- D-S42、D-S3407、W-S42、W-S3407已归档预测及机制证据。
- E0 Seed42/3407：10_experiments/WP15-B/V1.2/SPLIT_V3.1/2026-11-26_FORMAL/COLDVAL_QUANT_V1.2.1/assets/WP15B-V12-E0-S{42,3407}/。

必须通过COMPLETE、RUN_MANIFEST、Checkpoint SHA、数据SHA、Release绑定和Fit ID交叉核验。不能把LAST.pt、C.pt、V.pt或最终Epoch参数混为一谈。

### 1.4 冻结源码、本机依赖与运行环境绑定

- WP17源码快照：07_src/wp17_cpa_v1/cpa.py、process.py、diagnostics.py、campaign_wp17.py；只读，不修改。
- cpa.py通过绝对Windows路径引用冻结WP15/WP14依赖。Codex必须对P0_SOURCE_IDENTITIES.json记录的27项依赖逐一核对本机实际路径、存在性和SHA256；不得仅相信历史P0报告。
- 预期本机工作区：D:/codex code/RAFT-Chifeng-H96-Forecasting。先核验目录、分支、HEAD、未提交变更和活动进程；不得reset、clean、覆盖或终止运行任务。
- Python3.10.18、PyTorch2.2.2+cu121、CUDA12.1、RTX3050 Laptop GPU是历史P0已验证环境；执行前仍需只读复核解释器路径、版本、CUDA和GPU身份。
- 任一依赖缺失或SHA不一致，停止所有依赖该文件的计算并报告BLOCKED；不得复制近似文件、静默替换或修改冻结Release。
- 只允许使用独立开发NPZ和已归档Checkpoint/预测/机制数组；不得打开年度母本，不读取、哈希、解码、扫描Final Test载荷。

## 2. 核心问题与可检验假设

### H1：低温状态表征是否保留超越瞬时状态的历史轨迹信息

固定C槽Checkpoint的ColdEncoder输出Z_t，是否能够表征当前瞬时T*和八维物理状态S_t无法充分解释的历史温度轨迹特征？通过T*、S_t、Z_t、S_t+Z_t四组同样本、同目标、Train-only阻断Probe检验。Probe目标为过去6h/24h/48h/72h温度轨迹描述量，不再用S_t预测S_t自身，避免恒等映射。

Probe只证明固定表示对历史轨迹描述量的线性可读性，不证明模型学到正确能源响应，也不证明因果关系。

### H2：条件路径是否真实依赖低温状态

Query路径是否改变历史Attention；FiLM是否改变目标专属隐藏特征；关闭其中一条或两条路径后，风光荷预测水平、日内动态和误差结构如何变化？

路径关闭是冻结Checkpoint内的机制依赖诊断，不是重新训练的消融模型，也不代表重新训练后该路径的因果贡献。

### H3：低温状态—能源响应是否发生目标/状态错配

D+S负荷额外误差是否由整日水平偏差、局部动态、特定时段或特定过程状态主导？12月14日谷值高估能否由数据异常、输入支持不足、历史响应缺失或条件调制不当解释？

只作数据和模型响应关联诊断，不宣称寒潮导致负荷变化。

### H4：Train是否存在可迁移的低温历史案例

对12月13–19七个Query，仅使用Train Key-Value库，检索相似低温过程；检查候选多样性、历史重叠、未来联合功率Value一致性及检索-only描述性价值。目标未来真实功率不参与排序。

## 3. R1-P1：固定Checkpoint机制诊断

### 3.1 原预测复现门禁

对D+S两Seed分别加载C.pt、V.pt，在相同环境、相同数据、相同归一化和相同七日Val Query上重新执行eval/inference_mode前向。

逐槽对照：
- C.pt复现归档C/Val/raw；
- V.pt复现归档V/Val/raw；
- 若可用，复现MECHANISM_EVIDENCE对应slot的Z、attention、q_condition、gamma、beta。

建议容差在归一化空间atol=1e-5、rtol=1e-5；必须同时报告max_abs、RMSE和逐目标差异。若不能满足，停止所有干预，先定位数据/Checkpoint/代码/环境不一致。不得用容差掩盖错误。

### 3.2 严格条件路径关闭

当前cpa.py中zero模式是在Linear之前将Z置零，Linear bias仍可产生非零输出，因此旧zero-Z结果不构成严格路径关闭。R1不得修改冻结cpa.py；采用外部forward hook：

- Q_OFF：对每个目标的zquery[k]模块注册forward hook，将投影输出替换为torch.zeros_like(output)。此时q_condition必须严格为零。
- FILM_OFF：对每个目标的film[k]模块注册forward hook，将24维投影输出替换为零。经过0.5*tanh后gamma=0、beta=0，FiLM严格为恒等映射。
- QF_OFF：同时应用上述两组hook。
- BASE：无hook，必须与归档预测复现。

必须断言：
- Q_OFF下三个目标q_condition的max_abs=0；
- FILM_OFF下gamma/beta的max_abs=0，FiLM前后hidden一致；
- FILM_OFF不得改变attention（因为FiLM发生在Cross-Attention之后）；
- Q_OFF可以改变attention，但不得改变Z及FiLM原始输出；
- QF_OFF两条条件路径均严格为零；
- hook执行后移除，重复运行结果一致，不能残留hook。

### 3.3 时间对齐扰动（次级机制依赖，不作因果）

为区分“状态值”与“状态时间对齐”：
- 使用固定6h块置换，96点拆为4个24点块，预注册块顺序[2,0,3,1]；
- 分别只置换送入zquery的Z、只置换送入film的Z、两者同时置换；
- 可复现既有reverse-time，但它仅作旧敏感性复核，不称随机shuffle。

置换必须在各Linear输入侧完成，保持状态通道联合一致，不单独打乱通道，不重新计算或修改Checkpoint。时间置换只检验时序对齐依赖，不能解释为真实天气因果。

### 3.4 固定C/V槽

主要结论以C槽Checkpoint、Cold-Val五日为主；同一Checkpoint同时评价Val七日和Val-Aux两日。V槽Checkpoint作为独立选择槽的稳健性补充。两槽不得混合或重选。

每个Seed、每个slot、每个干预输出Wind/PV/Load逐点预测及：
- raw MAE/RMSE/R²/nMSE/Bias；
- 日均Bias²与去日均Bias后的Centered-MSE分解；
- 日内幅值比、相关、Ramp MAE/RMSE/方向；
- 峰/谷时刻及时间偏差；
- PV day/night/transition/night-boundary分段；
- 每日、每目标、Cold-Val/Aux分别报告。

重点检查12月14日Load谷值与日均水平偏差，不得仅展示整体五日均值。

### 3.5 固定Checkpoint Train-only历史轨迹Probe（V1.0.1修订）

目的：检验冻结ColdEncoder输出Z_t是否保留超越当前瞬时温度及当前八维物理状态S_t的历史低温轨迹信息。Probe不是预测功率，不是新Fit，也不证明因果。

唯一时间点映射：
- Train目标时间戳t=720…33023，共32,304个唯一时间点。
- t≤32928：窗口start=t−720，取lead=0。
- t=32929…33023：统一使用最后合法窗口start=32208，取lead=t−32928（1…95）。
- 每个绝对时间戳只保留一次；不得将重叠窗口的96个Lead重复计数。
- 每个Z_t对应ColdEncoder输入序列的目标位置；只允许使用截至t的因果状态。扰动t之后状态不得改变Z_t。

Probe输入对照（同一时间点、同一折、同一目标）：
1. T*：当前标准化温度，1维；
2. S_t：当前完整物理状态[T*,I,C24,C48,R24,R72,D,U]，8维；
3. Z_t：冻结ColdEncoder输出，12维；
4. S_t与Z_t拼接，20维，用于检验Z在已知瞬时状态之外的增量信息。

Probe目标不是S_t自身，而是过去温度轨迹描述量。对每个t及H∈{24,96,192,288}个15分钟槽（分别对应6h、24h、48h、72h），定义历史窗口W_H(t)={T_(t−H),…,T_t}，生成六项目标：
- 温度标准差；
- 温度极差max(T)−min(T)；
- 平均总变差：窗口内相邻15分钟温差绝对值的均值；
- 低温占比：T<q10的时间点比例；
- 最大6h降温幅度：窗口内所有相隔24槽的T_(j−24)−T_j正部最大值，再除以Train温度标准差σT；
- 最大6h回暖幅度：窗口内所有相隔24槽的T_j−T_(j−24)正部最大值，再除以σT。
H=24时各只有一个完整24槽比较；更长窗口在窗口内部滑动取最大值。共24个历史轨迹目标。q10与σT严格复用process.fit_statistics基于Train唯一小时样本T[:33024:4]计算的参数，不得在15min窗口重复计权或重新估计。气象原生1h、四槽复制；描述量是15min对齐表示，不宣称存在独立15min气象观测。

拟合与评价：
- 主分析：两个Seed的C槽Checkpoint；V槽作为次级复核。
- 将32,304个时间点按时间顺序分为5个连续折，确定性等分，不随机打散。
- 每折以该连续块为OOF评价块；Probe训练样本排除评价块前后各384个时间槽（96h embargo），其余Train时间点用于拟合。
- 四种输入对照在相同折、相同训练样本、相同24个目标上运行。
- 输入和目标标准化参数均只从该折Probe训练子集拟合；固定Ridge alpha=1.0，含截距，不在Val选择alpha或特征。
- 拼接S_t+Z_t是关键增量检验：比较其相对S_t的OOF ΔR²、RMSE变化。Z单独优于T*但S_t+Z_t不优于S_t时，不得声称Z包含超越瞬时状态的额外历史信息。
- 报告逐描述量、逐时间尺度、逐Seed/Checkpoint的OOF R²、RMSE、MAE、相关系数及增量；同时报告按四个时间尺度聚合的结果。
- 用完整Train拟合固定Probe后，可对Val七日做描述性迁移评价；Cold-Val五日与Val-Aux两日分开报告，不调参、不选择输入方案。

解释边界：冻结ColdEncoder本身已在完整Train上训练；5折OOF只对线性读出器做时间阻断，不是独立训练出的Encoder泛化实验。Probe证明固定表示对历史轨迹描述量的线性可读性，不证明模型学到正确能源响应或因果关系。

因果索引检查：
- 对预注册抽样时间点，扰动目标时刻之后的状态序列，Z_t必须逐位不变；
- 检查Z_t与S_t绝对时间戳严格一致；
- 记录32,304个唯一时间戳、折边界、384槽embargo、去重数、Train q10/σT、标准化参数来源及Probe源码SHA。
- 不使用ECF/GB标签，不访问Final Test。

### 3.6 Attention真实历史滞后审计

读取MECHANISM_EVIDENCE中的逐目标、逐Query、逐Head注意力；按token实际中心位置恢复时间戳与滞后，不只汇报尺度总质量。

必须：
- 复核180/45/8个Tokens的索引与有效mask；
- 报告每尺度attention mass及除以Token数量后的单Token enrichment；
- 报告熵、有效Token数、历史滞后加权均值/中位数/P10/P90；
- 按Wind/PV/Load、Lead、日期和低温状态分层；
- 比较BASE与Q_OFF/Q块置换的attention变化；
- FiLM_OFF的attention应与BASE一致。

不得把注意力权重解释为物理因果或“模型一定需要该历史片段”。

## 4. R1-P1：能源响应与12月14日失配诊断

### 4.1 统一误差分解

对E0/D/D+S/W全部已归档模型、两个Seed和严格路径干预结果，统一同日期、同真值、同Train SD、同mask：

MSE_d = Bias_d² + CenteredMSE_d

其中Bias_d为当日预测误差均值，CenteredMSE为误差去除当日均值后的均方值。

分别按：
- 目标Wind/PV/Load；
- 日期；
- 00–06、06–12、12–18、18–24四个固定时段；
- Train-only物理状态分层；
- PV日照/夜间/过渡/昼夜边界；

报告样本量、水平偏差、中心动态误差和Ramp。

### 4.2 状态分层

不把饱和Ssev=1当作丰富的多级严重度。对T*/I/C24/C48/R24/R72/D/U使用Train-only分布：
- 先单独报告零值与正值；
- 对正值部分使用Train-only固定四分位阈值；
- 每个验证层报告点数，稀疏层标记不稳定；
- 不依据Cold-Val误差重新分箱，不合并出有利结论。

### 4.3 12月14日Load根因检查

只使用PHYS_V31_DEVELOPMENT.npz开发前缀与已归档预测：
- 检查时间连续、有限值、重复、缺失、量纲/缩放、物理范围及相邻变化；
- 追溯天气通道真实字段语义、单位、原生频率与时间戳；
- 对比Load日均、谷值、谷值时刻、Ramp、历史末值、最近24h/48h均值与趋势；
- 与Train中相同星期/相似日历位置及相似历史Load状态作描述性比较；
- 检查Wind、PV、温度、湿度、风速/风向和已存在的辐照通道；缺失字段标记不支持；
- 将真实未来Load仅用于事后误差/响应分析，不用于Query排序或模型输入。

结论必须区分：数据异常证据、历史支持不足、条件路径敏感性、目标水平映射失配、局部动态失配。没有证据时标记UNRESOLVED，不得归因于寒潮因果。

## 5. R1-P2：Train-only历史检索支持性审计

### 5.1 查询和候选

查询固定为V3.1 Val七个H96日Query：
- 12-13至12-17：Cold-Val连续五日；
- 12-18至12-19：Val-Aux两日。

每个Query使用合法L720历史功率/天气、未来96点Oracle天气、未来日历及WP17八维低温状态。未来Oracle仅为离线上限，不等同NWP。

候选库严格来自Train的32209个stride=1窗口：
- Key：[s,s+720)；
- Value：[s+720,s+816)，真实联合Wind/PV/Load；
- 候选未来天气、日历与Value的96个时间戳严格对齐；
- 候选Key/Value及全部元数据完整属于Train；
- available_at为候选Value最后时间戳，必须早于Query起报时刻。

候选集合报告两种：
1. TRAIN_AVAILABLE：所有完整Train候选且available_at早于Query起报；
2. HISTORY_DISJOINT：进一步要求候选完整Key+Value结束时间不晚于Query历史窗口起点，排除已经出现在Query历史中的候选。

两者均报告，主“独立历史案例支持”以HISTORY_DISJOINT为重点；TRAIN_AVAILABLE作为现实可用但可能与Query历史重叠的对照。

### 5.2 多视角诊断矩阵与D7版本

严格继承WP14 Layer-A视角定义，所有视角在Query内部做百分位秩归一化，不在Cold-Val上学习融合权重：
- D0：共享三目标Power-only Pearson；
- D1：目标专属Power-only Pearson；
- D2：D1 + Calendar；
- D3：D1 + Historical Weather；
- D4：D1 + Future Oracle Weather；
- D5：D1 + Historical Weather + Future Oracle Weather；
- D6：D5 + Calendar；
- D7-WP17（主）：D6 + WP17完整480×8连续低温状态序列；
- D7-WP14（历史对照）：D6 + 原WP14 20维温度过程摘要。

K={1,5,10,20}。D7-WP17与D7-WP14是两个独立的D6扩展，不得同时作为两个冷状态视角加入同一次融合，以免重复加权。主结论使用D7-WP17；D7-WP14只作历史实现对照。

Power Pearson保留RAFT原始相似性基准；另行报告水平偏差、Ramp/差分相似性，不能把Pearson高直接等同Value可迁移。天气按实际字段、单位和Train尺度逐字段比较；风向使用已冻结sin/cos；日历按已冻结13维生成规则独立比较。PV仅可使用源文件证实的diffuse_radiation通道，不得称为GHI/DNI或泛称云辐照。

D7-WP17精确定义：
- 对Query和每个Train候选，均使用WP17 process.py的physical_states及state_window，生成S_seq∈R^(480×8)。严格索引为state_window(states,start)=states[start+336:start+816]：前384槽对应start+336…start+719（目标起报前96h），后96槽对应start+720…start+815（目标日未来24h）。Query和候选不得自行调整起点或局部reshape。
- Query侧未来温度来自96点Oracle-weather；候选侧未来温度来自对应Train Value时段真实天气。两侧使用同一全局15min时间轴、同一q10/q20/μT/σT和同一状态公式。
- 标准化均值μ_j、标准差σ_j使用D+S C槽Checkpoint的ColdEncoder mean/sd缓冲区；P0核验两个Seed的C/V槽缓冲区彼此一致，并与Train-only process.fit_statistics输出一致。任一不一致则D7-WP17 BLOCKED，不得另拟尺度。
- 对Query q和候选c，定义逐槽逐通道标准化距离D(q,c)=mean over r=1…480,j=1…8 of (((S_q[r,j]−S_c[r,j])/σ_j)^2)。相似度score_WP17(q,c)=−D(q,c)，越大越相似。8通道等权、480个时间槽等权，不学习通道权重，不做DTW、不做时间平移、不在Val调尺度。
- 另行报告历史384槽距离、未来96槽距离及8通道距离贡献，便于识别分数由何种状态/区段主导；这些分解不改变主排序分数。
- 按分块方式计算候选距离，禁止一次性物化32209×480×8完整浮点张量造成无谓内存峰值。

D7-WP14历史对照：
- 精确保留归档WP14 retrieval.py中的20维温度摘要：历史Key末端6h/24h/72h窗口各5项（均值、最小值、首末变化、低温正部暴露均值、相对窗口最小值的恢复量），加Value未来24h同样5项。
- q10阈值及20维候选均值/标准差只由Train候选拟合；Query侧由其720历史温度与96点Oracle未来温度按原函数生成。
- 使用负标准化均方距离作为D7-WP14分数。保留原函数/源码SHA，不改写成WP17状态序列。
- D7-WP14与D7-WP17分别与D6做等权百分位秩融合，分别报告Top-K和Value差异。

### 5.3 字段真实性和目标专属视角

必须从冻结source mapping、INPUT_EVIDENCE及V3.1派生源码追溯字段：
- Wind：风电功率、风速、风向sin/cos、温度等实际字段；
- PV：PV功率、已验证语义的辐照字段、温度；不得假设存在GHI/DNI/云量；
- Load：负荷功率、温度、湿度、日历等实际字段。

如果diffuse通道语义/单位不能被源文件证实，不得称为辐照，不得进入“PV辐照相似”主结论；只能作为未解释通道独立审计或排除。

所有天气字段必须注明原生1h分辨率；四槽复制不是15min独立气象信息。

### 5.4 案例多样性与Value质量

对每个Query、目标、视角、候选池、K报告：
- Top-1/Top-K分数及候选日期；
- 候选Key/Value起止、available_at；
- Top-K不同日期数、不同连续低温段数；
- 候选完整时间足迹两两重叠率、相邻窗口聚集程度；
- 贪心非重叠Top-K保留数量；
- 候选Value均值、标准差、范围、峰谷、Ramp、与Key末值边界跳变；
- Top-K候选Value之间的离散度/分歧；
- 对Load，报告候选Value是否覆盖Train定义的显著向下Ramp/谷值变化，而非只看Key相似度。

低温事件段只按Train温度与q10形成连续低温段描述；不使用ECF/GB标签定义检索候选，不把重叠窗口视为独立事件。

### 5.5 严格防泄漏：先锁定检索，后评价Value

必须将检索与评价分成两个独立入口：
1. Query构建和rank函数只能接收历史功率/天气、未来Oracle天气、日历、物理低温状态及Train候选；不得接收Query未来真实功率。
2. 保存Top-K、分数、权重和候选身份后，写入RETRIEVAL_QUERY_LOCK.json及SHA256。
3. 只有锁定完成后，独立Value评价函数才可读取Val未来真实功率。
4. 自动化单元测试：修改Query未来真实功率数组，Top-K ID、相似度、融合分数、权重必须逐位不变。
5. 任何候选Value都来自Train，Val未来功率只作为锁定后的评价标签。

### 5.6 检索-only Value评价与负对照

Top-K Value主结果固定采用等权均值。归档WP14 retrieval.py虽有τ=0.1的weights辅助函数，但WP14 V1.2正式协议未将该温度冻结为本任务的正式权重规则，因此R1不使用该Softmax权重、不搜索tau，也不将其称为RAFT正式权重。评价Wind/PV/Load的MAE、RMSE、NRMSE、R²、日内相关、Ramp MAE/相关、峰谷/幅值；PV另报日照、夜间、过渡和边界。

比较：
- 同Query的lag96；
- WP17 V1.0 E0已归档预测；
- Top-K retrieval-only Value；
- 固定种子Random retrieval（K=20，100次重复）；
- Key-Value mismatch（保留Key排名，使用预注册固定错配置换Value）。

不得将旧WP14旧split结果当作V3.1公平基线；没有同域冻结RAFT输出时如实标记不存在。

### 5.7 Val域限制

V3.1当前没有独立普通天气验证域：五日Cold-Val是单一连续过程，Aux只有两日。D0–D6、D7-WP17与D7-WP14与K结果只能作描述性支持审计，不能用这些七个Query选择正式模型超参数、宣称跨事件泛化或做显著性推断。

## 6. RAFT重新进入主线的证据门槛

R1不训练RAFT，不自动启动WP14/WP15/WP16或任何正式Fit。

结论只允许三种：
- SUPPORT_PRESENT：严格Train-only候选库存在多个非重叠、跨日期的相似案例；低温状态视角相对D6带来有解释力的候选变化；候选Value有合理一致性；检索-only结果优于随机/错配基线，并在目标层面显示可迁移潜力。可进入Cold-aware RAFT正式协议设计。
- SUPPORT_CONDITIONAL：仅某些目标/状态有历史支持，或支持主要依赖Oracle未来天气/近期历史重叠；只允许提出目标专属、带回退的候选方案，不得称统一RAFT有效。
- SUPPORT_INSUFFICIENT：候选不足、Top-K由重叠窗口主导、Key相似但Value不一致，或Value效果不优于负对照；暂不进入RAFT训练，先解决数据支持或Key-Value错配。

这些是开发域描述性决策门，不是统计显著性或普遍泛化证明。即使SUPPORT_PRESENT，也只授权进入下一份RAFT设计协议，不自动授权Fit。

## 7. 不允许的操作

- 新增任何正式Fit、Seed、Epoch、模型臂或超参数搜索；
- D+S+W组合训练或模型晋级；
- 任何真实数据backward、Optimizer.step、梯度更新；
- 修改WP17 V1.0冻结源码、配置、Release、Checkpoint、Split、Scaler、历史结果；
- 将Query未来真实功率传给检索rank函数；
- 将Val/Aux加入候选记忆库；
- 用ECF/GB标签构造输入、候选筛选、权重或检索相似度；
- 访问Final Test任何载荷；
- 将Oracle天气称为NWP或业务可用预报；
- 将单个Cold过程内五天当作五个独立寒潮事件。

## 8. 本轮状态

WP17-R1协议与Codex任务书已由研究者批准制定并归档；真实Checkpoint前向、Train-only检索计算、工程实现和结果图件尚未执行。所有执行需以EXECUTION_AUTHORIZATION_V1.0.1.json为门禁；Final Test持续SEALED。

## 9. V1.0.1修订记录

本版只修订诊断方法与执行合同，不改变WP17 V1.0六Fit、Checkpoint、模型源码、数据、Split或Release。三项修订：Probe改为历史轨迹描述量并增加S_t及S_t+Z_t对照；Probe使用32,304个唯一Train目标时间点和5折时间阻断/384槽embargo；检索D7明确区分WP17 480×8状态序列主视角与WP14 20维温度摘要历史对照，并冻结WP17距离公式。真实诊断执行仍需独立授权。
