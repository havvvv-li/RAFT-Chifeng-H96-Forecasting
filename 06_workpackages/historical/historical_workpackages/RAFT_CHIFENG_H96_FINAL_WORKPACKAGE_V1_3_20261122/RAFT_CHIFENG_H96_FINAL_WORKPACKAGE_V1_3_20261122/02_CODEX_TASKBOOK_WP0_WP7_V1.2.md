# Codex工程实现任务书：RAFT赤峰H96完整高保真复现 WP0—WP7

**任务版本：V1.2**  
**依据协议：RAFT赤峰H96协议V1.3**  
**授权：仅WP0—WP7工程准备；真实数据拟合及R1/R2训练NO-GO**

## 总任务

以`01_PROTOCOL_V1.3.md`为唯一科研协议，建立完整、可复现、可审计的RAFT赤峰H96工程。不得只完成模型定义或只做数据适配。必须准备从数据输入、模型、检索库、训练入口、评价接口、消融、测试到资源预算的完整工程链条。

不得启动真实赤峰数据拟合，不得生成Cold-Val正式预测，不得读取Final Test。

## WP0：工作区、源码与数据资产盘点

### 工作
1. 检查当前项目根目录、RAFT工作区和已有源码副本。
2. 检查H96数据适配脚本、数据清单、冻结划分、ECF/GB既有标签清单。
3. 检查模型权重、配置、日志和实验目录。
4. 核对Python、PyTorch、CUDA、GPU、驱动及依赖。
5. 记录关键文件SHA256、Git状态、分支和Commit。
6. 建立独立RAFT工作目录，不覆盖已有H96研究分支。
7. 不访问Final Test文件内容；仅核对由研究者提供的封存状态/文件清单元数据。

### 交付
- `WORKSPACE_INVENTORY.md`
- `DATA_ASSET_INVENTORY.csv`
- `ENVIRONMENT_REPORT.md`
- `EXISTING_ASSET_HASHES.csv`

## WP1：论文、补充材料、官方源码与License审计

### 工作
1. 阅读RAFT论文全文、补充材料、参数表、敏感性分析和复杂度分析。
2. 核验论文与`https://github.com/archon159/RAFT`仓库的对应关系。
3. 记录仓库地址、默认分支、实际Commit SHA、Commit日期、LICENSE全文、依赖版本和官方入口。
4. 定位模型、检索、数据加载、训练、验证、测试和评估代码。
5. 逐项映射Query、Key、Value、Offset、Pearson、Top-m、Softmax、Periods、Pooling、Projection、Prediction Head、Loss、Optimizer、Scheduler、Early Stopping、Checkpoint和Evaluation。
6. 区分论文明确参数、论文验证集选择参数、官方代码默认参数和本研究适配参数。
7. 定位所有Test访问路径：Test加载、Test Retrieval预计算、每Epoch Test Loss、训练结束自动Test。形成逐文件/逐函数清单。
8. 确认Top-m是否参与训练期前向传播；若参与，不同m必须独立训练。
9. 记录每一项偏差：原始实现、适配实现、原因、是否影响核心机制/参数量/检索行为、是否需研究者批准。

### 交付
- `PAPER_FULLTEXT_AUDIT.md`
- `OFFICIAL_REPOSITORY_AUDIT.md`
- `OFFICIAL_COMMIT_LICENSE_MANIFEST.md`
- `PAPER_CODE_MAPPING.csv`
- `IMPLEMENTATION_DEVIATIONS.md`
- `OFFICIAL_TEST_ACCESS_PATHS.md`

## WP2：赤峰H96数据适配与时间窗口审计

### 工作
1. 仅读取Train、Ordinary Val及完成必要接口核验所需的Cold-Val既有分区元数据；不得读取Cold-Val功率进行预测或评价。
2. 不读取Final Test源荷值、标签、窗口或检索结果。
3. 不重新划分数据，不重新计算GB/ECF标签。
4. 从现有H96正式接口确认23:45起报时Query是否包含23:45观测。若无法由权威项目资产确认，暂停窗口实现并向研究者提问，不得猜测。
5. 每个目标日只构造一个H96 Query；不得混入15分钟滚动短期预测样本。
6. 支持L96/L192/L336/L720；输出各分区合法Query数、首末时间和排除原因。
7. 构造stride=1候选Key-Value，Key长度L、Value长度96，完整位于Train。
8. 按Uni/Multi分别生成记忆库索引。
9. 逐条审计训练Query与候选Key/Value的时间重叠，按官方源码规则复现重叠屏蔽；将索引映射到15分钟绝对时间轴。
10. 验证Ordinary Val和Cold-Val只检索Train候选。
11. 审计所有归一化器是否仅Train-fit。

### 交付
- `CHIFENG_DATA_ADAPTER.md`
- `H96_TIME_INDEX_CONTRACT.md`
- `H96_SAMPLE_INDEX.csv`
- `MEMORY_BANK_INDEX.csv`
- `DATA_WINDOW_AUDIT.csv`
- `RETRIEVAL_TIME_AUDIT.md`
- `SPLIT_AND_LABEL_MANIFEST.md`

## WP3：完整RAFT模型实现

### 工作
实现Offset、Key-Value、Pearson、Top-m、Temperature Softmax、Value聚合、多尺度平均池化、各尺度独立检索、尺度投影、局部历史预测分支、检索分支、原版拼接预测头和Offset恢复。

支持Uni、Multi、L96/L192/L336/L720、H96。

不得替换核心机制。Multi相似度计算必须严格映射官方代码，不得凭直觉实现。

### 交付
- 模型和模块源文件；
- `MODEL_ARCHITECTURE_AUDIT.md`
- `PARAMETER_COUNT_REPORT.md`

## WP4：R1完整实验入口与双Checkpoint准备

### 工作
1. 实现R1-A：m=20、四种模式、四种L、三个seed。
2. 实现R1-B：Ordinary Val选择各模式参考L后，比较m=1/5/10/20；m20复用R1-A结果，m1/5/10分别拟合。
3. 选择L和m均只依据Ordinary Val MSE；具体聚合按三个seed的均值。
4. 每个训练配置同时保存Checkpoint-O和Checkpoint-C。
5. Checkpoint-O由Ordinary Val MSE选择；Checkpoint-C由Cold-Val MSE选择。
6. Cold-Val不得控制训练停止、学习率调度或超参数选择。
7. Checkpoint-C的Cold-Val选择偏差必须在报告中标注。
8. 逐Epoch记录Train Loss、Ordinary Val Loss、Cold-Val诊断Loss（仅当获准读取Cold-Val进行Checkpoint-C保存时；当前工程阶段不得执行真实Cold-Val预测）、学习率、梯度状态、耗时、最佳Epoch和显存。
9. 注意：本阶段只准备代码。合成数据可测试双Checkpoint逻辑；不得对真实Cold-Val运行模型。
10. 构建Test-free Runner：移除Test加载、Test Retrieval预计算、每Epoch Test Loss和训练结束自动Test。
11. Runner默认`PREPARATION_ONLY`；没有独立授权文件时，任何真实数据训练入口直接拒绝执行。

### 交付
- `R1_TASK_REGISTRY.csv`
- `R1_CONFIGS.yaml`
- `R1_TRAINING_ENTRY.py`
- `R1_EVALUATION_ENTRY.py`
- `TEST_FREE_RUNNER_AUDIT.md`
- `CHECKPOINT_O_C_IMPLEMENTATION.md`
- `R1_OUTPUT_SCHEMA.md`

## WP5：R2消融实现

### 工作
实现：
- R2-A完整RAFT基准（复用R1，不重复拟合）；
- R2-B去检索分支；
- R2-C纯检索参考；
- R2-D单尺度`{1}`；
- R2-F Offset关闭；
- R2-H原版拼接线性预测头（复用R1）；
- R2-I简单加和预测头。

随机检索和Key-Value错配只准备接口，不自动训练。每个消融只能改变对应因素。需要训练的消融保持对应模式自己的参考L/m、seed、数据、训练预算和评价接口一致。

### 交付
- `R2_ABLATION_MODULES.md`
- `R2_CONFIGS.yaml`
- `R2_TASK_REGISTRY.csv`
- `R2_CONTROL_IMPLEMENTATION_AUDIT.md`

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
17. 23:45时间索引合同；
18. Checkpoint-O/C保存与恢复；
19. Test-free Runner不访问Test；
20. 未授权时训练入口拒绝；
21. R1/R2任务身份与配置一致；
22. 随机检索和错配接口形状。

仅用合成数据执行前向、反向和工程门禁测试。不得用真实赤峰数据启动完整Epoch训练或生成正式Cold-Val预测。

### 交付
- `UNIT_TEST_REPORT.md`
- `TEST_CASE_RESULTS.csv`
- `SYNTHETIC_SMOKE_TEST_REPORT.md`
- `ENGINEERING_ACCEPTANCE_REPORT.md`

## WP7：科研准备包

整理：
- 论文全文及补充材料审计；
- 官方Commit和License；
- 论文—源码映射；
- 实现偏差；
- 数据窗口和Query时间合同；
- 检索时间审计；
- Uni/Multi架构审计；
- 双Checkpoint实现；
- R1/R2任务注册表；
- 配置文件；
- 单元测试；
- Test-free Runner证据；
- 资源预算；
- NO-GO状态证明；
- SHA256清单。

最终ZIP至少包含：
`START_HERE.md`、`PROTOCOL_V1.3.md`、`CODEX_TASKBOOK.md`、`SOURCE_CODE_MAP.csv`、`IMPLEMENTATION_DEVIATIONS.md`、`H96_TIME_INDEX_CONTRACT.md`、`DATA_WINDOW_AUDIT.csv`、`RETRIEVAL_TIME_AUDIT.md`、`R1_EXPERIMENT_MATRIX.csv`、`R2_ABLATION_MATRIX.csv`、`CONFIG_MANIFEST.yaml`、`CHECKPOINT_POLICY.md`、`UNIT_TEST_REPORT.md`、`RESOURCE_ESTIMATION.md`、`TEST_FREE_RUNNER_AUDIT.md`、`TRAINING_READINESS_REPORT.md`、`NO_TRAINING_ATTESTATION.md`和`SHA256_MANIFEST.txt`。

## 最终状态

只能报告：
`ENGINEERING PREPARATION COMPLETE / FORMAL TRAINING NOT AUTHORIZED`。

任何协议冲突、索引歧义、数据边界异常、源码差异或资源超限，必须提交证据并暂停相关工作，不得擅自改协议。
