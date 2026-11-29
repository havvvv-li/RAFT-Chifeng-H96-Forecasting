# WP17-R1 V1.0｜固定Checkpoint诊断Codex任务书

Task ID：WP17-R1-P1-FROZEN-CHECKPOINT-DIAGNOSTICS-20261129  
Input Commit：47a06a9406cf90b249e9e1166b3ded3a063b53bc  
工作包：06_workpackages/wp17_cold_process_aware/WP17-R1-V1.0-20261129/  
状态：DESIGNED_NOT_EXECUTED

## 1. 前置绑定

执行前读取实际main HEAD、AGENTS、HANDOFF、RESEARCH_STATUS、PROJECT_BINDINGS、CURRENT_RUN_STATUS、WP17 V1.0 START_HERE、冻结协议、P0报告、P1验收报告、RELEASE_MANIFEST、WP17正式六Fit归档审阅入口和本任务书。

核对：
- 现行开发资产PHYS_V31_DEVELOPMENT.npz SHA、33888行开发前缀；
- WP17 D+S Seed42/3407的COMPLETE、RUN_MANIFEST、C.pt、V.pt、MECHANISM_EVIDENCE和预测NPZ SHA；
- cpa.py/process.py/diagnostics.py及其依赖文件SHA；
- Python3.10.18、torch2.2.2+cu121、CUDA及原本地FROZEN源码路径；
- 不打开全年母本、不读取Final Test。

任一身份不一致则BLOCK。不得修改Release manifest以绕过哈希。

## 2. 预测复现

对每个D+S Seed的C.pt、V.pt分别：
- create('D+S',seed,device,stats)；
- load_state_dict对应Checkpoint；
- eval、torch.inference_mode；
- 对Val七日运行相同输入；
- 复现归档C/Val/raw、V/Val/raw及可用机制数组。

必须输出逐目标、逐日期的max_abs、RMSE、nMSE差异。归一化空间atol=1e-5、rtol=1e-5为初始门限。未通过时立即停止后续路径干预并报告原因，不允许继续以“差不多”比较。

## 3. 严格路径干预实现

新增独立模块，不修改07_src/wp17_cpa_v1/cpa.py。

每个目标k注册：
- model.zquery[k] forward hook：返回zeros_like(output)，严格Q_OFF；
- model.film[k] forward hook：返回zeros_like(output)，严格FILM_OFF；
- 两类同时注册为QF_OFF。

hook必须在forward结束后清除；异常也要finally清除。

实现六小时块错位：
- Z时间轴96；
- 分成4块，每块24点；
- 固定顺序[2,0,3,1]；
- 对zquery或film注册forward_pre_hook，只置换其输入Z，不改变Checkpoint参数；
- Q_BLOCK_PERMUTE、FILM_BLOCK_PERMUTE、QF_BLOCK_PERMUTE。

BASE、Q_OFF、FILM_OFF、QF_OFF、三类块置换都必须保留完整逐点预测及机制数组。可选复核旧reverse-time，但明确标记SECONDARY_LEGACY_DIAGNOSTIC。

自动断言：
- Q_OFF的q_condition精确零；
- FILM_OFF的gamma/beta精确零；
- FILM_OFF attention与BASE相同；
- Q_OFF的Z、gamma/beta与BASE相同；
- QF_OFF两路径均零；
- hook全部清理；
- 模型state_dict前后SHA一致；
- 没有梯度、Optimizer、backward、更新或Checkpoint重选。

## 4. 固定C Probe

对两个Seed C.pt（V.pt次级）只调用model.cold(state)。对Train中可由完整L720历史支持的唯一目标时间戳t=720..33023，共32304个时间点，构造不重叠映射：t<=32928时取窗口start=t-720、lead=0；t>32928时取最后合法窗口start=32208、lead=t-32928（1..95）。分Batch构建对应480×8 state_window，取Z[:,lead,:]。必须输出32304条唯一时间戳，无重复；不得将96个重叠Lead重复计数。

Probe目标为对应时间戳的八维物理状态S。标准化统计只在Train计算。固定Ridge alpha=1.0，不调参。输入比较：
- 当前T*单通道；
- C槽Z 12维。

输出每个状态通道的R²、RMSE、相关和相对T*基准的增益；T*身份通道单列。Val七日仅作描述性评价，Cold-Val和Aux分开。

验证所选Lead的因果性：对每个被抽查的目标时刻t，只扰动其后的状态输入，Z_t必须不变。Probe只描述状态可读性，不解释为能源响应因果。不得用ECF/GB标签。

## 5. 误差与Attention

### 误差
用已归档E0/D/D+S/W原始预测，加本轮严格路径干预结果。对每Seed、slot、目标、日期、四个固定6h时段计算：
- MAE/RMSE/R²/nMSE/Bias；
- Bias² + CenteredMSE恒等式；
- Ramp MAE/RMSE/相关/方向；
- 日内幅值比、峰谷时差；
- PV day/night/transition/boundary。

状态分层阈值从Train-only状态分布计算；先零/正，再正值四分位；报告点数，不合并稀疏层。

### Attention
对233 Tokens按实际位置映射到720历史槽：
- 4/16/96 patch分别180/45/8；
- 计算token实际中心、有效mask和对应时间戳；
- 报告scale mass、每Token enrichment、熵、有效Token数、历史滞后均值/中位数/P10/P90；
- 按目标、Lead、日期、状态层分组；
- BASE、Q_OFF、Q_BLOCK_PERMUTE对照；
- FILM_OFF理论上不得改变Attention，需程序断言。

## 6. 12月14日负荷诊断

只用开发NPZ、Train统计和已归档预测：
- 检查时间轴、缺失、重复、有限值、物理范围和极端Ramp；
- 追溯天气字段单位/语义/原生频率；
- 对比12-14 Load实际和E0/D/D+S/W及严格干预预测的日均、谷值、谷值时间、Ramp、水平偏差与CenteredMSE；
- 与Train相似星期、相似历史Load状态做描述性对照；
- 逐条列出支持/反对证据；没有足够证据时标记UNRESOLVED。

不得写“寒潮导致负荷骤降”等因果结论。

## 7. 权限与输出

本任务书不单独授予执行权限。只有EXECUTION_AUTHORIZATION_V1.0.json经研究者更新为授权后，方可执行真实Checkpoint前向。

执行时必须：
- torch.inference_mode、eval；
- optimizer_updates=0、backward_calls=0、gradient_tensors=0；
- no new Fit、no checkpoint selection；
- Test payload reads=0；
- 只在10_experiments/WP17-R1/V1.0/SPLIT_V3.1/写新结果；
- 不改WP17 V1.0目录或源码。

详见OUTPUT_AND_ACCEPTANCE_CONTRACT_V1.0.md。