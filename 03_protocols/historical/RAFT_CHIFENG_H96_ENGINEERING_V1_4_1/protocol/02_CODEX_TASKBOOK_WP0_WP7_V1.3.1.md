# Codex工程实现任务书：RAFT赤峰H96完整高保真复现 WP0—WP7

**任务版本：V1.3.1（配套协议 V1.4.1）**  
**唯一科研依据：`01_PROTOCOL_V1.4.1.md`**  
**授权：仅WP0—WP7工程准备；真实数据拟合及R1/R2训练NO-GO**

## 总任务

建立完整、可复现、可审计的RAFT赤峰H96工程。不得只完成模型定义或只做数据适配。必须准备从数据输入、模型、检索库、训练入口、评价接口、消融、测试到资源预算的完整工程链条。

不得启动真实赤峰数据拟合，不得生成Cold-Val正式预测，不得读取Final Test。

## WP0：工作区、源码与数据资产盘点

1. 检查项目根目录、RAFT工作区和已有源码副本。
2. 检查H96数据适配脚本、冻结划分、ECF/GB既有标签清单。
3. 检查模型权重、配置、日志和实验目录。
4. 核对Python、PyTorch、CUDA、GPU、驱动及依赖。
5. 记录关键文件SHA256、Git状态、分支和Commit。
6. 建立独立RAFT工作目录，不覆盖已有H96研究分支。
7. 不访问Final Test文件内容；仅核对研究者提供的封存状态/文件清单元数据。

交付：`WORKSPACE_INVENTORY.md`、`DATA_ASSET_INVENTORY.csv`、`ENVIRONMENT_REPORT.md`、`EXISTING_ASSET_HASHES.csv`。

## WP1：论文、补充材料、官方源码与License审计

1. 阅读RAFT论文全文、补充材料、参数表、敏感性分析和复杂度分析。
2. 核验论文与`https://github.com/archon159/RAFT`仓库的对应关系。
3. 记录仓库地址、默认分支、实际Commit SHA、Commit日期、LICENSE全文、依赖版本和官方入口。
4. 定位模型、检索、数据加载、训练、验证、测试和评估代码。
5. 逐项映射Query、Key、Value、Offset、Pearson、Top-m、Softmax、Periods、Pooling、Projection、Prediction Head、Loss、Optimizer、Scheduler、Early Stopping、Checkpoint和Evaluation。
6. 区分论文明确参数、论文验证集选择参数、官方代码默认参数和本研究适配参数。
7. 定位所有Test访问路径：Test加载、Test Retrieval预计算、每Epoch Test Loss、训练结束自动Test。
8. 确认Top-m是否参与训练期前向传播；若参与，不同m必须独立训练。
9. 记录偏差：原始实现、适配实现、原因、是否影响核心机制/参数量/检索行为、是否需研究者批准。

交付：`PAPER_FULLTEXT_AUDIT.md`、`OFFICIAL_REPOSITORY_AUDIT.md`、`OFFICIAL_COMMIT_LICENSE_MANIFEST.md`、`PAPER_CODE_MAPPING.csv`、`IMPLEMENTATION_DEVIATIONS.md`、`OFFICIAL_TEST_ACCESS_PATHS.md`。

## WP2：赤峰H96数据适配与时间窗口审计

1. 仅使用Train和Ordinary Val完成工程窗口核验；Cold-Val仅可在正式训练授权后用于真实预测及Checkpoint-C。工程阶段不生成Cold-Val预测。
2. 不读取Final Test源荷值、标签、窗口或检索结果。
3. 不重新划分数据，不重新计算GB/ECF标签。
4. 按V1.4.1勘误版冻结合同：目标日前一日23:45起报，23:45为瞬时观测且在起报时可用，Query必须包含23:45观测；预测目标从次日00:00开始。
5. 对L96/L192/L336/L720分别实现Query：末点为23:45，首点为起报时刻减去(L-1)×15分钟。目标日为d时，四种首点依次为d-1日00:00、d-2日00:00、d-4日12:00、d-8日12:00。
6. 每个目标日只构造一个Query，不混入15分钟滚动短期预测样本。
7. 输出各分区合法Query数量、首末时间和排除原因。
8. 构造stride=1候选Key-Value，Key长度L、Value长度96，完整位于Train。
9. 按Uni/Multi分别生成记忆库索引。
10. 逐条审计训练Query与候选Key/Value的时间重叠，按官方源码规则复现屏蔽；映射到15分钟绝对时间轴。
11. 验证Ordinary Val和Cold-Val只检索Train候选。
12. 审计所有归一化器是否仅Train-fit。
13. 用合成时间索引测试证明：23:45包含在Query；目标首点次日00:00；目标末点次日23:45；H=96；各L首点正确。

交付：`CHIFENG_DATA_ADAPTER.md`、`H96_TIME_INDEX_CONTRACT.md`、`H96_SAMPLE_INDEX.csv`、`MEMORY_BANK_INDEX.csv`、`DATA_WINDOW_AUDIT.csv`、`RETRIEVAL_TIME_AUDIT.md`、`SPLIT_AND_LABEL_MANIFEST.md`。

## WP3：完整RAFT模型实现

实现Offset、Key-Value、Pearson、Top-m、Temperature Softmax、Value聚合、多尺度平均池化、各尺度独立检索、尺度投影、局部历史预测分支、检索分支、原版拼接预测头和Offset恢复。

支持Uni、Multi、L96/L192/L336/L720、H96。不得替换核心机制。Multi相似度计算必须严格映射官方代码，不得凭直觉实现。

交付模型源文件、`MODEL_ARCHITECTURE_AUDIT.md`、`PARAMETER_COUNT_REPORT.md`。

## WP4：R1双目标配置选择与双Checkpoint工程入口

1. 实现R1-A：m=20、四种模式、四种L、三个seed，共48次计划拟合。
2. 每个配置准备Checkpoint-O和Checkpoint-C两个独立保存槽位；当前只用合成数据测试。
3. R1-A每个模式分别计算L_O（Checkpoint-O/Ordinary Val）和L_C（Checkpoint-C/Cold-Val）。
4. 实现R1-B：在每种模式的去重参考集合`{L_O,L_C}`上比较m=1/5/10/20。
5. m20复用R1-A同模式、同L、同seed结果；m1/5/10分别独立拟合。新增拟合的路线覆盖量分别为 O 路线 36、C 路线 36（每路线 4 模式 × 1 个所选 L × 3 个新增 m × 3 个 seed）。仅当 (模式, L, m, seed) 完全相同时共享一次拟合。设 k 为 L_O=L_C 的模式数（0–4），共享新增拟合数为 9k，唯一实际新增拟合数为 72−9k（36—72）。m=20 在每条路线覆盖 12 个 R1-A 复用引用，不计入新增拟合。路线覆盖量保持各 36，共享拟合单独记录。单独交付 R1B_UNIQUE_FIT_LEDGER.csv。
6. O路线用Checkpoint-O的Ordinary Val MSE选择m_O；C路线用Checkpoint-C的Cold-Val MSE选择m_C。
7. 对每个训练配置同时保存O、C及最终Epoch Checkpoint；C不控制早停或学习率。
8. Ordinary Val控制Early Stopping及学习率调度；Cold-Val只用于Checkpoint-C和C路线预注册选择。
9. 明确Cold-Val选择偏差并记录完整候选比较表。
10. 不自动扩展Epoch，不自动扩大候选范围。
11. 实现Test-free Runner：移除Test加载、Test Retrieval预计算、每Epoch Test Loss和训练结束自动Test。
12. Runner默认`PREPARATION_ONLY`；没有研究者另行签发的有效授权文件时，真实数据训练入口直接拒绝执行。

交付：`R1_TASK_REGISTRY.csv`、`R1_CONFIGS.yaml`、`R1_TRAINING_ENTRY.py`、`R1_EVALUATION_ENTRY.py`、`TEST_FREE_RUNNER_AUDIT.md`、`CHECKPOINT_O_C_IMPLEMENTATION.md`、`DUAL_SELECTION_IMPLEMENTATION.md`、`R1_OUTPUT_SCHEMA.md`。

## WP5：R2消融实现

实现：
- R2-A完整RAFT基准（复用R1，不重复拟合）；
- R2-B去检索分支；
- R2-C纯检索参考；
- R2-D单尺度`{1}`；
- R2-F Offset关闭；
- R2-H原版拼接线性预测头（复用R1）；
- R2-I简单加和预测头。

对每种模式分别注册O配置和C配置；相同(L,m)去重，不同配置分别执行。随机检索和Key-Value错配只准备接口，不自动训练。每个消融只能改变对应因素，其他条件一致。

交付：`R2_ABLATION_MODULES.md`、`R2_CONFIGS.yaml`、`R2_TASK_REGISTRY.csv`、`R2_CONTROL_IMPLEMENTATION_AUDIT.md`。

## WP6：单元测试与工程验收

至少测试：
1. Uni输入输出；
2. Multi输入输出；
3. 四种L；
4. H96输出；
5. Offset减除/恢复；
6. Pearson数值；
7. Top-m排序；
8. Softmax权重；
9. 多尺度池化；
10. 尺度投影；
11. 原版预测头；
12. 梯度传播；
13. Key-Value索引；
14. Train记忆库边界；
15. Val Train-only检索；
16. 候选窗口合法性；
17. 23:45 Query末点包含测试；
18. 次日00:00—23:45目标对齐测试；
19. Checkpoint-O/C保存与恢复；
20. Test-free Runner不访问Test；
21. 未授权时训练入口拒绝；
22. R1/R2任务身份与配置一致；
23. 随机检索和错配接口形状。

仅用合成数据执行前向、反向、Checkpoint和门禁测试。不得用真实赤峰数据启动完整Epoch训练或生成正式Cold-Val预测。

交付：`UNIT_TEST_REPORT.md`、`TEST_CASE_RESULTS.csv`、`SYNTHETIC_SMOKE_TEST_REPORT.md`、`ENGINEERING_ACCEPTANCE_REPORT.md`。

## WP7：科研准备包

整理论文/源码审计、Commit/License、实现偏差、时间合同、窗口统计、检索审计、Uni/Multi结构、双目标选择实现、双Checkpoint、R1/R2注册表、测试、Test-free Runner、资源预算、NO-GO证明和SHA256清单，形成ZIP。

必须包含：`START_HERE.md`、`PROTOCOL_V1.4.1.md`、`CODEX_TASKBOOK.md`、`SOURCE_CODE_MAP.csv`、`IMPLEMENTATION_DEVIATIONS.md`、`H96_TIME_INDEX_CONTRACT.md`、`DATA_WINDOW_AUDIT.csv`、`RETRIEVAL_TIME_AUDIT.md`、`R1_EXPERIMENT_MATRIX.csv`、`R2_ABLATION_MATRIX.csv`、`CONFIG_MANIFEST.yaml`、`CHECKPOINT_POLICY.md`、`DUAL_SELECTION_REPORT.md`、`UNIT_TEST_REPORT.md`、`RESOURCE_ESTIMATION.md`、`TEST_FREE_RUNNER_AUDIT.md`、`TRAINING_READINESS_REPORT.md`、`NO_TRAINING_ATTESTATION.md`和`SHA256_MANIFEST.txt`。

## 最终状态

只能报告：
`ENGINEERING PREPARATION COMPLETE / FORMAL TRAINING NOT AUTHORIZED`。

任何协议冲突、索引异常、源码差异、数据边界异常或资源超限，必须提交证据并暂停，不得擅自改协议。
