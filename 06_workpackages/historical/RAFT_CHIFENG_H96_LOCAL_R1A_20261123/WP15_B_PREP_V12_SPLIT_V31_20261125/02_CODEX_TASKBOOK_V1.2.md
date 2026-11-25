# Codex 执行任务书｜WP15-B-PREP V1.2 定点适配（仅工程准备）

目标：在现有RAFT工作区内，从已验收V1.1-PREP迁移到统一SPLIT V3.1，不从零重做准备。本包协议是本轮变更的唯一研究依据。所有日期已决定，不再审议划分。只完成准备，正式拟合由研究者另行手动运行。

## P0 原版冻结身份与最小改动计划
工作区 `D:\codex code\RAFT_CHIFENG_H96_LOCAL_R1A_20261123`，原 `WP15_B_PREP_V11_20261125` 保持不动；新建 `WP15_B_PREP_V12_SPLIT_V31_20261125`（若已存在检查身份，不覆盖不明输出）。读取原V1.1工程ZIP/RELEASE_BINDING、model.py/campaign.py/validate.py、依赖WP14 V1.1.2原实现及Phys冻结证据。读取随包原样 `SOURCE_SPLIT_V3_1` 或本地 `D:\codex code\PRDFA_H96_v121_isolated\WP_SPLIT_V1_1_FINAL`，逐文件核验原SHA256；不修改PRDFA项目。若使用不同目录，以哈希确认，不自行猜路径。冻结新数据/代码/选择规则，保留源文件差分。先给出受影响项清单，一次实施，不要求研究者反复审批。

旧源码的已知定点迁移项（不是再做一轮诊断）：
- model.py ARMS仅E1–E4，create/loss不接受E0：加入E0并调用原B0 forward及原始point MSE；保持E1–E4分支实现、初始化和损失数学不变。
- campaign.py DevelopmentInput依赖旧core.development、N/END/GRID、旧TRAIN_SCALER_AUDIT、旧WP11 stride1索引；所有受分区影响路径必须独立替换。不可通过修改全局旧模块或monkeypatch旧工程来迁移。
- 原calendar(n)基于旧GRID截断；按原公式延伸。原pack_windows可抽取纯索引/数组实现，禁用旧query_indices和旧固定长度断言；必须证明旧前缀对齐。
- frozen_hashes()旧WP14 release/旧模型检查点/旧WP11 reference不再作为新正式运行数据依赖；保留原代码来源哈希而非旧模型拟合身份。新release pin新开发资产、manifest、scaler、配置、代码和注册表。
- 原registry/fit/selection/complete/resume写死12组、764步、O/C、Ordinary/Cold、WP11 Multi-O以及旧目录。全部有目标地替换为15项、1007步、V/C、Val/Cold-Val、同Seed E0-C和独立V1.2输出；检查所有脚本、报告和恢复路径，不仅改常量。

## P1 数据资产与时间权限
用V3.1 INPUT_EVIDENCE.json登记的Sheet1及freeze_v31.py的受限前缀读取方式验证33024/192/672槽分区摘要SHA和完整性（精确到时间戳与原10数值）。读取至12-19 23:45即止，严禁解码12-20以后实际数据。不要执行旧全量加载、整表哈希或直接使用年度npz全数组；源资产仅通过受限前缀。建立只包含33888点的独立新NPZ；若本地已有完全匹配的授权前缀可复用并证明哈希。核验旧32064点时间、物理值、天气、保守night/alt逐点一致（按原精度及预先记录的容差）。原保守夜间规则通过原源码及旧mask回放确认，新增12-01—19按同规则派生，非夜间负PV归零，非夜间正值全部保留。既有正PV在严格night内按原规则归零时单列数量/幅值/差分影响，不改阈值。day评价代理与night掩码分离。核对Wind、Load未修改、小时四槽天气一致，原风向sin/cos、日历13维和Oracle接口不变。生成PV逐点差异、分区计数、原mask前缀复算、资产与源码哈希。若源或物理规则冲突，停止受影响部分、报告而非自动选择新规则。绝不重做全年标签审计。

## P2 重建scaler与窗口索引（仅监督，不建检索库）
按协议4重算Train-only power/weather/ramp尺度，保存行数及均值SD、方向通道原特殊处理。由共同Manifest派生32,209个stride1 Train监督窗口（start 0..32208），固定相位336；96个相位、尾批17；7个Val/5个Cold/2个Aux（Cold与Aux是Val子集，不是独立额外训练集）。对每个窗口保存起报、历史、目标索引及角色；检查每个Train目标槽都位于Train，Context不进入Train统计或训练，Val历史允许Context与已发生验证日。几何审计12个Test窗口与3个Cold-Test，仅用时间清单，无真实数据。保持未知标签的训练样本，不使用18/19标签。以manifest和推导计数为双校验。若实际窗口数偏离预期，指出原因，不擅自调整任务。L/H保持720/96。

## P3 15项任务注册和最小模型改动
严格采用 `03_FIT_REGISTRY.csv`：E0优先三个Seed，其余E1—E4各三Seed。新E0 fresh init（旧权重仅历史归档），不继续训练旧模型。E1—E4完全保持V1.1实际代码机制，loss系数0.1及软相位公式不变；重算E4归一化权重。所有组同Seed初始化共享部分和每epoch sample order一致，保持原配置、20 epochs、Batch32、尾批保留、训练预算1007×20×15；对新增E0验证模型输出和point loss与原B0相同输入/同初始权重时数值一致。E1分支零均值、原参数预算、目标专属head检查；共享编码器不宣称完全梯度隔离。禁止真实数据Backward，禁止生成检索缓存。

## P4 选择与评价定点迁移
按协议6精确实现：7日Val每轮一次raw预测，复用数组取5日Cold；V/C各自严格最低normalized MSE，原同分规则；原子LAST包含两槽、优化器和RNG。C槽全7天raw相对新E0同Seed C槽12指标（Wind/PV/Load各MAE/RMSE/Ramp MAE + PV day三项）1.05保护。E0完成及身份验证后才运行/选择候选；判定必须同日期、同目标、同mask、同scaler及raw口径。若E0存在零参考，直接≤比较，不除零。E0纳入最终排名，未超过E0不得称增强成功；不可仅选E1–E4最佳。测试三Seed门槛、候选失败/E0回退、同分、缺失回执、零参考、PV白天退化但总体改善、raw与projected排名不同时只按冻结raw选。更名V非O；保存每轮V/C loss和最终选择全部字段。生成全体逐日、分目标、逐Seed及配对结果；PV投影及边界Ramp、水平/动态误差分解按协议7；Cold主报告5天、Aux2天单列，不把其称普通天气。禁止利用Test或新结果自动扩大实验。

## P5 针对性测试、恢复与资源（不重做无关审计）
复用旧已通过的合成单测，并只重跑受新接口/矩阵影响的回归：数据前缀/权限、窗口边界、E0 point、E1–E4同输入数值、相位、scaler、掩码、V/C和E0保护/选择、15任务注册、完成跳过、恢复及双进程锁、路径及hash。真实数据只读Dry-run覆盖5组满尺寸前向/损失计算、尾批17、7/5/2日评价接口、有限性，确保无真实backward/update。可以合成数据Backward/Optimizer.step验证真实shape和恢复事务；测试输出隔离。原RNG/恢复测试通过不意味着新身份可沿用旧LAST，必须阻止旧分区恢复。对变更后的原子事务至少一次合成中断恢复和锁回归（不重复全套故障组合）。保存资源实测：同设备RTX3050、各组短合成满尺寸计时、尾批、7日评估及I/O，分别估计每Fit/合计/保守预算；区分主机打包/传输、验证、热降频余量，不承诺实际耗时。旧V1.1 0.086–0.095秒/步、12项4.63h仅参考；新302100步预计约7.2–8.0h纯步耗时，实际以新实测及开销为准。不要为估时真实训练，不启动新长期性能试验；不重复90分钟检索资产构建。

## P6 发布与交付（停止于准备完成）
新独立目录、配置、`FIT_REGISTRY.csv`、release binding、完整输入SHA256、执行日志、原子恢复与锁、资源预算。唯一普通PowerShell命令绑定新campaign.py及唯一明确CLI启动标志，未传标志时拒绝运行；必须在创建正式输出/读取训练值和真实训练前核验新release及身份，拒绝错误版本或旧resume。原命令保持历史，明确V1.1 NOT FOR V3.1；新版本不要求签名Grant/管理员/重复许可。正式启动时只读取已核验开发资产，不再从原Excel重复重建数据。若中断，使用同一命令按冻结回执恢复；不得清理不明临时文件。未执行命令。
交付一个审计ZIP（含必要代码、配置、manifest身份和证据，不需要打包所有原始功率/权重），附 `START_HERE.md`, `V12_CHANGE_MATRIX.md`, `ENGINEERING_AUDIT.md`, `DEVELOPMENT_ASSET_MANIFEST.json`, `PV_EXTENSION_AUDIT.csv`, `TRAIN_SCALER_AUDIT.csv`, `WINDOW_INDEX_AUDIT.csv`, `FIT_REGISTRY.csv`, `SELECTION_CONTRACT.md`, `COMPLETION_MATRIX.csv`, `SYNTHETIC_REGRESSION_RECEIPT.json`, `REAL_READ_ONLY_RECEIPT.json`, `RESOURCE_BUDGET.md`, `RELEASE_BINDING.json`, `NO_FITTING_ATTESTATION.md`, `FORMAL_RUN_COMMAND.md`, `SHA256_MANIFEST.txt`。可用已有等价文件，写明路径映射。真实数据更新/Backward/测试访问计数0。只有关键项全部通过才标记：
`WP15-B-PREP V1.2 READY / SPLIT V3.1 PINNED / 15 FITS FROZEN / NEW E0 FROM SCRATCH / COLD-PRIORITY V/C / REAL DATA UPDATES 0 / FORMAL FITTING NOT AUTHORIZED / FINAL TEST SEALED`
若关键项未通过，标记BLOCKED或PARTIAL，说明具体阻断，不自行启动拟合。A3缺失与无关事件审计不阻断本阶段。完成提交后停止，研究者审阅后手动启动正式15项拟合。
