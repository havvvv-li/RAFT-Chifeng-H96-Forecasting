# WP17-R1 V1.0.1｜固定Checkpoint诊断Codex任务书

Task ID：WP17-R1.0.1-P1-FROZEN-CHECKPOINT-DIAGNOSTICS-20261129  
Input Commit：95a0af924d7d25be8a86fb387c3e382dc657418e  
状态：METHOD_FROZEN / EXECUTION_NOT_AUTHORIZED

## 1. 前置绑定与阻断

先读仓库AGENTS、HANDOFF、RESEARCH_STATUS、PROJECT_BINDINGS、CURRENT_RUN_STATUS、WP17-CPA V1.0冻结协议、P0/P1报告、Release、六Fit审阅入口和本工作包全部文件。

只读核验main实际HEAD、分支、未提交变更、活动进程和工作目录；PHYS_V31_DEVELOPMENT.npz SHA及33888行开发前缀；D+S Seed42/3407的COMPLETE、RUN_MANIFEST、C.pt、V.pt、MECHANISM_EVIDENCE和预测NPZ SHA；E0/D/W比较预测；WP17源码及全部冻结依赖；P0_SOURCE_IDENTITIES.json内27项绝对Windows路径依赖的当前存在性和SHA256；Python3.10.18、PyTorch2.2.2+cu121、CUDA和GPU身份。不打开全年母本、不读取Test。任一身份不一致立即BLOCK，不得以近似源码替换、修改Release或覆盖原资产。

## 2. Checkpoint原预测复现

对D+S两Seed分别加载C.pt和V.pt，eval + torch.inference_mode运行相同七个Val Query，逐槽对照归档C/V/raw预测及可用Z、Attention、q_condition、gamma、beta。初始容差：归一化空间atol=1e-5、rtol=1e-5。输出逐目标、逐日期max_abs、RMSE、nMSE差异。未通过时停止该Seed/slot所有Checkpoint依赖的P1干预，不得以“接近”作为通过。

若P0数据/源码身份通过，P2的D0-D6及D7-WP14可独立继续；D7-WP17须单独通过状态尺度绑定。

## 3. 严格路径干预

不得修改07_src/wp17_cpa_v1/cpa.py。使用外部Hook：
- BASE：无Hook。
- Q_OFF：每个目标zquery[k]的forward_hook将Linear投影输出替换为zeros_like(output)，使q_condition严格为零。
- FILM_OFF：每个目标film[k]的forward_hook将24维投影输出替换为零，保证gamma=beta=0、FiLM恒等。
- QF_OFF：同时执行两组Hook。
- Q_BLOCK_PERMUTE、FILM_BLOCK_PERMUTE、QF_BLOCK_PERMUTE：在对应Linear输入侧使用forward_pre_hook，将Z的96个Lead拆成4个24点块，按固定顺序[2,0,3,1]重排；不改变Checkpoint和Z本体。

必须断言：Q_OFF q_condition精确零；FILM_OFF gamma/beta精确零且hidden恒等；FILM_OFF Attention与BASE一致；Q_OFF不改变Z及FiLM投影输出；QF_OFF双路径均零；Hook在finally中清除；重复BASE结果一致；模型state_dict逐张量SHA前后不变；梯度不存在、backward=0、Optimizer更新=0。

## 4. 固定C/V Train-only历史轨迹Probe

唯一时间映射：Train目标时间t=720…33023，共32304点。t≤32928取start=t−720、lead=0；最后95点取start=32208、lead=1…95。每个t只取一次Z[:,lead,:]。

四组输入：T*（1维）、S_t（8维）、Z_t（12维）、S_t+Z_t（20维）。

24个目标：对H={24,96,192,288}槽过去温度窗口T[t−H…t]，分别计算温度标准差、极差、相邻温差绝对值均值、T<q10占比、最大6h降温幅度/σT、最大6h回暖幅度/σT。q10、σT严格复用process.fit_statistics基于Train唯一小时样本T[:33024:4]计算的参数，不得在15min窗口重复计权或重新估计。不得将S_t本身作为Probe目标。

5个连续时间折，确定性等分；每折评价该块，训练样本排除评价块前后各384槽；fold内标准化；Ridge alpha=1.0固定。四组输入使用同样本、同折、同目标。输出OOF R²/RMSE/MAE/相关及逐时间尺度增量；核心比较S_t+Z_t相对S_t。完整Train拟合后可评价Val七日作为描述性结果，Cold-Val/Aux分开。Encoder已用完整Train训练，OOF只阻断线性读出器，不代表独立Encoder泛化。

对抽样时间点扰动t之后的状态输入，Z_t必须不变；Z_t与S_t时间戳严格一致。不使用ECF/GB标签。

## 5. Attention滞后审计

读取完整MECHANISM_EVIDENCE，复核180/45/8 tokens、233总token、patch中心位置、有效mask与绝对滞后。报告scale mass、per-token enrichment、熵、有效Token数、lag均值/中位数/P10/P90，按目标/Lead/日期/状态分层。比较BASE/Q_OFF/Q块置换；FILM_OFF Attention必须与BASE一致。注意力不是物理因果证据。

## 6. 误差分解与12月14日Load根因

E0/D/D+S/W已归档预测与本轮路径干预结果统一真值、Train SD、mask。逐Seed/slot/目标/日期/固定6h时段/Train-only状态层报告MAE/RMSE/R²/nMSE/Bias、Bias²+CenteredMSE、Ramp、幅值、峰谷偏差。状态层先零/正，再对正值按Train四分位；稀疏层保留并标不稳定。

12月14日Load只做证据链：数据连续/缺失/重复/物理范围/Ramp；天气字段语义/单位/频率；日均、谷值、谷值时刻、Ramp、历史末值、24/48h均值与趋势；Train相似星期和历史Load状态比较；E0/D/D+S/W与路径干预的水平/中心误差分解。无证据时UNRESOLVED，不写寒潮因果。

## 7. 权限与交付

只有EXECUTION_AUTHORIZATION_V1.0.1.json对应字段被研究者明确授权后才执行真实前向。结果仅写10_experiments/WP17-R1/V1.0.1/SPLIT_V3.1/；不得改WP17 V1.0目录、源码、Checkpoint、Release或Split。new_fit=0、backward_calls=0、optimizer_updates=0、checkpoint_selection=0、Final_Test_payload_reads=0。