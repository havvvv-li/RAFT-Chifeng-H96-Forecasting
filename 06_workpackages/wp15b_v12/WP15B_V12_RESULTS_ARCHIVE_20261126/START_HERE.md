# WP15B-V12-RESULTS-ARCHIVE-20261126

## 任务身份
Task ID：WP15B-V12-RESULTS-ARCHIVE-20261126  
输入 main Commit：23795a01f33e14681dcba61d33798515a98b9a76  
仓库：havvvv-li/RAFT-Chifeng-H96-Forecasting（Private）  
目标：对研究者报告已结束的 WP15-B V1.2 / SPLIT V3.1 十项正式 Fit 进行独立只读核验、正式结果后处理、科研证据整理及合规 GitHub 提交。

## 先读文件
1. 根目录 AGENTS.md、HANDOFF.md、RESEARCH_STATUS.md、PROJECT_BINDINGS.md、RESEARCH_RESUME_PROMPT.md。
2. 05_decisions/2026-11-26_WP15B_V12_FORMAL_RUN_AUTHORIZATION.md。
3. 06_workpackages/wp15b_v12/WP15B_FORMAL_RUN_MONITOR_AND_ACCEPTANCE.md。
4. 03_protocols 中 WP15-B V1.2 正式协议、SPLIT V3.1、V1.2_DUAL_SEED_ADDENDUM.md、FIT_REGISTRY.csv、RELEASE_BINDING.json、SELECTION_CONTRACT.md、RUN_CONFIG.json、SHA256 清单。
5. 08_configs/wp15b_v12_figures/OUTPUT_CONTRACT.md；07_src/wp15b_v12_figures/render.py；12_figures/wp15b_v12/README.md、FIGURE_MANIFEST.csv、SYNTHETIC_RECEIPT.json。
6. 00_governance/SCIENTIFIC_FIGURE_POLICY_V1.0.md、REPOSITORY_DIRECTORY_POLICY.md、TURN_ARCHIVE_AND_CONTINUITY_PROTOCOL_V1.0.md。
先检查实际最新 main HEAD，若与输入Commit不同，先读取新提交并合并，不覆盖他方内容、不强推。

## 研究者授权及任务边界
研究者于2026-11-26报告：“WP15-B V1.2 的10项正式拟合运行完了”，并要求Codex归档提交GitHub。该陈述是任务触发信息，不替代本地证据。授权范围为原冻结矩阵 E0–E4 × Seed 42、3407 共10项；SPLIT V3.1；Final Test 始终 SEALED。
本任务仅授权：读取已完成正式运行产物、核验、读取已保存开发域预测与指标、运行已批准的独立后处理绘图脚本、生成科研报告/清单、按权限提交合法成果。**不授权重新训练、恢复训练、任何新推理、改模型/损失/参数/数据划分/选模规则、增加Seed/Fit、访问Final Test、读取测试真值/预测或外传受限原始数据。**
任何缺项只登记，不得自动重跑Fit或补做推理。若发现正在运行的Runner，不干扰、不终止，只读已提交检查点；本任务以用户报告结束为起点，但仍须实际核验进程与收据。

## 本机原始运行位置
冻结运行根目录：
    D:\codex code\RAFT_CHIFENG_H96_LOCAL_R1A_20261123\WP15_B_PREP_V12_SPLIT_V31_20261125\manual_runs_v12_v31_seed42_3407\
冻结工程根目录：
    D:\codex code\RAFT_CHIFENG_H96_LOCAL_R1A_20261123\WP15_B_PREP_V12_SPLIT_V31_20261125\
独立归档工作区：
    D:\codex code\RAFT-Chifeng-H96-Forecasting\
运行根目录及其子目录不可移动、重命名、清理或覆盖。先核对本机路径实际存在及目录身份；不从其他旧版本目录拼接缺失结果。

## A. 十项Fit完整性与身份审计
唯一合法Fit注册表：
- WP15B-V12-E0-S42
- WP15B-V12-E0-S3407
- WP15B-V12-E1-S42
- WP15B-V12-E1-S3407
- WP15B-V12-E2-S42
- WP15B-V12-E2-S3407
- WP15B-V12-E3-S42
- WP15B-V12-E3-S3407
- WP15B-V12-E4-S42
- WP15B-V12-E4-S3407

逐Fit核验并形成逐项证据表：
1. COMPLETE.json 存在，状态、Fit ID、arm、seed、scope、release、split及输入数据身份均与冻结发行一致。
2. COMPLETE.json 的同Seed E0 receipt SHA绑定正确；E0自身按合同处理。
3. 按注册表逐一核对，不得把目录存在、进程退出或日志末尾epoch当作Fit完成。
4. 20个Epoch日志完整、连续、有限；记录每Epoch训练损失、验证V/C raw nMSE、LR、最佳Epoch和实际耗时。按Runner日志核对更新次数；201,400为计划更新总数，断点重放更新另行报告，不得混为一谈。
5. 七项输出逐个核验并计算SHA256，和COMPLETE回执内声明一致：LAST.pt、V.pt、C.pt、EPOCH_LOG.json、DEVELOPMENT_PREDICTIONS.npz、VALIDATION_METRICS.json、COLD_CURVES.svg。不得因某个回执引用存在就跳过真实字节哈希。
6. 对每项记录开始/结束时间、实际运行时长、恢复/重放、错误/告警、CUDA/设备信息（有证据才记录）、最佳V/C Epoch、最终训练状态。
7. 验证开发资产严格为V3.1：Train 01-01至12-10；Context/Purge 12-11至12-12；Val 12-13至12-19；Cold-Val 12-13至12-17；Val-Aux 12-18至12-19。不得出现12-20以后目标或任何Test数据访问。
8. 核对每个Fit的预测数组字段、形状、日期、昼夜掩码、Train-only尺度、三目标及三投影。不得将NPZ复制到GitHub或其他外部位置。

如果10项并非全部完整，明确给出 COMPLETE / PARTIAL / FAILED，逐Fit逐文件列缺失或哈希错误，停止全矩阵选模及正式绘图；只提交合法的部分回执，不补训。

## B. 选择规则和结果复算
严格读取冻结 SELECTION_CONTRACT.md 与 V1.2_DUAL_SEED_ADDENDUM.md，禁止自行简化或替换规则：
- V、C槽分别使用各自正式定义及最早最低 raw normalized MSE checkpoint。
- 每个候选arm在Seed 42和3407中，分别相对同Seed E0-C，在完整七日Val的全部12项保护指标逐项复算1.05门槛；必须两个Seed各自通过，不能用双Seed平均掩盖单Seed失败。
- 主排序使用五日Cold-Val（12/13–17）C槽 raw normalized MSE 的双Seed算术均值；同时报告两个Seed原始值、差值、均值和样本标准差。
- E0始终保留为候选；如果其他候选不满足保护/未严格胜过E0，按冻结合同回退E0。
- 18–19日Val-Aux只纳入Val整体七天，不纳入Cold-Val专项；未知ECF日不当普通日。
- 分目标Wind/PV/Load及raw、nonnegative、night_projected投影分列。主选择口径不可由物理投影结果替换。
独立复算并与正式SELECTION.json、MECHANISM_EVIDENCE.json、PAIRED_METRICS.json、PAIRED_SUMMARY.json核对。若文件不存在、计算不一致或定义歧义，记录差异并停止宣称选模结论，不能改合同。

## C. 真实科研绘图
只有在10/10 Fit身份、输出哈希、开发域日期/尺度/掩码与同Seed E0配对全部通过后，才执行已冻结的独立绘图器：
07_src/wp15b_v12_figures/render.py
从独立归档工作区运行。脚本固定读取上述冻结运行目录，验证release及所有10项回执；不导入模型、不训练、不产生新预测。输出目录必须新建且位于Git工作区、冻结工程树之外，例如：
    D:\codex code\RAFT_WP15B_V12_REAL_FIGURES_LOCAL_20261126\
若该目录已存在，选择新的不冲突名称；不得覆盖。
调用参数按脚本原有接口 --output <new_local_directory>。**不得修改绘图脚本绕过其身份、日期、数组键、配对或完整性检查。**脚本失败时保存原始stderr、异常和FIGURE_RECEIPT（若生成），分析根因；不重训、不新增预测、不伪造图件。
按 OUTPUT_CONTRACT 与脚本实现验收：
- forecast_dynamics：10 Fit × V/C × Val7/Cold-Val5/Val-Aux2 × raw/nonnegative/night_projected，共180个图件记录；全部目标、全部日期、真实值/同Seed E0/候选、日内Ramp、PV白天/过渡、逐日与整体指标。
- convergence：10项逐Epoch loss、point、V/C nMSE、LR、最佳Epoch。
- E1水平/动态日志：仅呈现冻结日志真实保存字段；E1独立分支轨迹未保存的既有缺项继续标记 PENDING_FIELD_NOT_SAVED，不补造。
- mechanism：E1去均值误差、E2 Ramp（PV白天）、E3振幅、E4软相位机制证据；明确E4相位图是协议权重示意，不是测得的训练相位响应。
- 每张图有唯一ID、Fit/Seed/Checkpoint/domain/date/target/projection/source SHA/脚本/配置/输出SHA。真实图必须标记 REAL，合成样图保留 SYNTHETIC，不混用。
绘图脚本的真实输出含观察真值和逐点预测，是受限混合载荷；**PDF/图件默认留在本机，不上传GitHub**。提交真实FIGURE_MANIFEST.csv、FIGURE_RECEIPT.json、图件清单、逐图SHA256、准确本机路径和限制说明。只有已有明确数据外传许可才可例外；本任务不授予这种许可。

## D. GitHub可提交内容与本机受限内容
目标仅为Private仓库main。按真实内容逐文件检查，不能只看扩展名：
可提交（确认无受限原始/逐点载荷后）：
- 十项身份与完成汇总、每项COMPLETE元数据/哈希回执的脱敏副本；
- EPOCH_LOG.json（确认不含逐点真值/预测、敏感路径/凭据）；
- VALIDATION_METRICS.json或经精确筛选的逐日/全域指标CSV/JSON（仅统计量，无真值/预测序列）；
- SELECTION、MECHANISM、PAIRED指标及摘要；
- 复算脚本、后处理脚本（如果本轮有新增，另做测试；既有冻结脚本不得静默修改）、配置和环境摘要；
- 真实图件Manifest、Receipt、SHA256及本机路径说明；
- 科研结果事实报告（不替ChatGPT做未完成的科研解释；区分Fit验收与机制结论）。
必须本机保留并登记：
- DEVELOPMENT_PREDICTIONS.npz及任何包含逐点真值/预测/天气/功率混合载荷；
- LAST.pt、V.pt、C.pt等模型Checkpoint/权重和受限大文件；
- COLD_CURVES.svg以及含观测/预测混合轨迹的PDF/PNG真实图件；
- 原始数据、Test载荷、任何Final Test文件；
- 含凭据、个人信息、未授权路径或其他敏感内容的日志/文件。
本机保留项记录相对原始运行目录的文件路径、大小、SHA256、保留原因、是否存在LFS/获准外传许可（没有则明确none）。不得把受限文件先上传再删除。不得用LFS规避权限；不得访问Final Test。
提交前扫描所有新增文件内容，特别检查JSON/日志是否嵌入数组、真值、预测、绝对本机路径、凭据或Test信息。绝对路径可在本机访问登记中保留；远端使用经脱敏相对路径，另将原路径映射留本机受限清单。
如果实际结果目录非常大，不要整体复制或打ZIP上传。按文件权限逐项归档，必要时仅上传合法汇总；LFS只用于已经获准上传的大型资产。

## E. 正式结果归档结构
按仓库现有目录政策，建议新增：
- 10_experiments/WP15-B/V1.2/SPLIT_V3.1/2026-11-26_FORMAL/：合法训练日志、脱敏Fit回执、指标、选模、配对、复算和事实报告。
- 12_figures/wp15b_v12/REAL_RESULTS_20261126/：真实图件Manifest、Receipt、SHA清单和本机受限图件访问说明；不提交真实PDF二进制。
- 13_reports/WP15-B_V1.2_FORMAL_RESULTS_20261126.md：科研结果事实报告、数据口径、运行完整性、选择复算、缺项与限制。
- 04_journal/2026/11/2026-11-26/Codex/WP15B-V12-RESULTS-ARCHIVE.md：工程运行与提交日志。
以上目录如已有同名身份，不覆盖；创建新批次目录并注明原因。更新12_figures索引、HANDOFF、RESEARCH_STATUS、CHANGELOG、CURRENT_RUN_STATUS及必要证据索引。保留历史授权和NO-FITTING证明，不重写历史；更新当前状态必须注明时间与证据来源。

## F. 最终回执
完成后先回读GitHub main，确认输出Commit、父Commit、每个新增/修改路径、实际提交内容及远端SHA；禁止force push。Codex回复必须给：
1. Task ID、Input Commit、Output Commit、branch/main、仓库路径。
2. 10 Fit逐项PASS/PARTIAL/FAIL表，200 Epoch、计划/实际更新、每项耗时及恢复次数。
3. 所有哈希和选择规则复算结果，最终被选arm/Seed（如不能确定则明确PENDING）。
4. 图件生成数量、180条预测图记录核验、收敛/机制图状态、E1未保存轨迹缺项。
5. GitHub已提交文件清单及链接；本机保留文件路径/大小/SHA256和原因。
6. 测试/Final Test权限确认：Final Test SEALED、Test读取0、Test预测0、Test指标0。
7. 任何未提交/失败/未知事项及具体原因。
8. 更新后的HANDOFF/RESEARCH_STATUS/CHANGELOG/CURRENT_RUN_STATUS实际路径。
完成科研归档后停止，交ChatGPT基于已提交的合法指标、日志和报告进行科研审阅。**不得在本任务中自行启动WP15-C/D、增加Seed、重训、改协议或解封Test。**
