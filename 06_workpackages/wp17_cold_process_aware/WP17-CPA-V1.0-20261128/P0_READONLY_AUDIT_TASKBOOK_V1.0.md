# WP17-CPA V1.0｜Codex P0只读审计任务书

Task ID：WP17-CPA-P0-READONLY-AUDIT-V1.0  
仓库：havvvv-li/RAFT-Chifeng-H96-Forecasting  
Branch：main  
设计依据Commit：74f4fa6e17ae3a7aafd62dbc74db79038fc08872  
Codex执行输入Commit：执行时重新读取main HEAD；本任务书签发时main HEAD为22ae89e9c33ddaa39868ecc85f5bc386a5ce0ee4。该值是当前执行锚点，不要求未来HEAD仍等于此值。  
唯一协议候选：06_workpackages/wp17_cold_process_aware/WP17-CPA-V1.0-20261128/RESEARCH_EXPERIMENT_PROTOCOL_V1.0_CANDIDATE.md

## 1. 授权与任务目标

研究者已批准WP17主线、第一阶段6 Fit矩阵，以及P0只读审计和P1工程准备。当前任务只执行P0只读审计，为协议最终冻结与P1实现提供真实证据。

P0不是模型实验，不是预测，不是训练，不是正式Fit。严禁：
- 真实模型forward、backward、Optimizer.step或预测；
- 读取、解码、物化、打印、统计或通过其他路径访问Final Test 2022-12-20至12-31任何载荷；
- 改动WP15-B历史代码、数据、模型、Checkpoint、scaler、V3.1 split或冻结资产；
- 重算/修改ECF/GB标签；
- 擅自更换温度通道、状态公式、网络结构、Fit矩阵、Seed、训练预算或评价合同；
- 启动任何正式Runner。

若本机工作区或资产不可访问，必须报告具体缺失路径和证据，不得猜测、模拟真实值或宣称通过。

## 2. P0核验范围

### A. 仓库与本机绑定
1. 读取执行时实际最新main HEAD，将其记录为P0 InputCommit；确认该HEAD包含本V1.0工作包和当前治理覆盖层。74f4fa6e为设计依据Commit，不是Codex执行时必须匹配的HEAD。若当前HEAD缺少任务书或存在未合并冲突，先停止并报告。检查工作区分支、dirty/untracked和正在运行的正式任务。不得覆盖未提交内容或活跃冻结目录。
2. 读取AGENTS、HANDOFF、RESEARCH_STATUS、PROJECT_BINDINGS、CURRENT_RUN_STATUS、WP15-B V1.2协议、V3.1 split、V1.2 dual-seed addendum、V1.2 RUN_CONFIG、release binding和本工作包。
3. 确认WP15-B正式源码路径、V3.1开发资产路径、Python环境、PyTorch/CUDA/GPU信息。只读查询，不安装/升级依赖。
4. 对本协议引用的历史源文件和资产核对SHA；不得修改或重新序列化。

### B. 数据身份与温度通道
1. 只读取已授权Phys-v1.1-PVnonneg开发资产，确认33888行开发时间轴、Train33024、Context192、Val672；不得打开Test载荷。
2. 确认weather.shape=(33888,8)、power=(33888,3)、calendar=(33888,13)，源荷和天气有限，时间严格15分钟连续。
3. 核验weather通道顺序及temperature为第0通道；追溯源字段、物理单位、时区、原始小时边界、四槽复制规则。必须提供源文件/代码证据，不能仅按变量名推断摄氏度。
4. 对Train区间验证小时天气四槽复制是否严格成立，并确认复制组锚定全局整点，而非任意训练窗口起点。
5. 核验15分钟起报全部96相位与32209个Train窗口身份。

### C. 低温过程指标的只读支持审计
仅用Train温度计算并报告：
- 唯一小时温度q10、q20、μT、σT；
- I/C24/C48/R24/R72/D/U的Train有效分布、零值比例、正值数量、有限性、极值和相关性；
- a_I、a_C24、a_C48、a_R72的正值P90；
- 各通道Train-only标准化均值/标准差及退化检查。
状态计算必须在全局15分钟时间轴上对齐；滞后96/192、滚动96/288、持续时间上限288槽。每个窗口构造480槽（历史384＋未来96），其最早状态额外需要288槽warmup；核验672≤720及所有32209窗口的首尾索引。未来96槽只可取开发Train窗口内真实未来气象作训练输入，Val仅用Oracle未来天气作开发评价条件；P0不得对真实模型做前向。
必须通过边界单元测试证明C/R/D/U在t时刻不使用t之后气象；不得用未来功率或ECF标签。
报告温度单位/缺失/极值和所有计算身份；若单位无法证实、q20≤q10、σT≤0、P90尺度退化、时间错位或索引越界，标记BLOCKED。

### D. 连续严重度与权重支持
1. 按协议Ssev=max(fI,fC24,fC48,fR72)，alpha=2计算Train-only候选权重分布。
2. 精确按32209×96个训练窗口监督槽出现次数计算全局均值归一化常数；不得用唯一时间点均值替代。
3. 报告权重min/mean/max/P50/P90/P95/P99、ESS及ESS/N、权重集中度、按日期/连续ECF事件段的贡献、阳性/阴性/未知标签覆盖。
4. ECF/GB标签只允许事后覆盖核对，不得作为状态输入、权重或筛选条件。
5. 对Cold-Val五日和Val-Aux两日仅做支持量描述，不用Val改变任何尺度或权重参数。Final Test禁止访问。
若严重度几乎恒为零、P90尺度不可用、权重集中于极少数训练时刻或ESS异常低，标记BLOCKED并给出证据；不得自行改alpha或融合公式。

### E. D多尺度历史Tokens索引审计
1. 以L720×12的B0历史power/weather TCN输出为接口设计依据。
2. 对patch=4/16/96核验token数180/45/8，总233。
3. 核验720在96尺度的最后一个48槽有效patch，mask、均值分母和位置编码定义。
4. 对所有窗口证明覆盖720历史槽，无丢弃、重复、跨窗越界；无需真实模型forward。

### F. E0正式基线身份
1. 核验E0 Seed42/3407正式Fit PASS、20 epochs、20140更新/fit、V/C槽Checkpoint、NPZ和SHA。
2. 核验E0 C槽选择Epoch：Seed42=15、Seed3407=6；V槽：Seed42=2、Seed3407=7。与正式CHECKPOINT_SELECTION和回执一致。
3. 核验E0预测、truth、日期、Train SD、PV mask与V3.1身份。
4. 记录E0正式结果及七日12项保护基准。不得重训E0、重算选择或修改Checkpoint。

### G. 训练合同与资源
核验WP15-B V1.2实际配置：width12、dropout0.05、Batch32、20 epochs、AdamW、LR3e-4至3e-5 epochwise cosine、weight_decay1e-4、clip1.0、32209 windows、1007 steps/epoch、20140 updates/Fit。
报告D/D+S/W新增参数量估算、注意力张量大小、合成benchmark预估资源需求。P0不运行benchmark、不做模型forward。

## 3. P0输出与判定

必须在新工作包报告目录输出：
- P0_READONLY_AUDIT_REPORT.md：逐项PASS/BLOCKED及证据；
- P0_DATA_SUPPORT.csv：Train-only温度/状态/严重度/权重统计；
- P0_WINDOW_ALIGNMENT_AUDIT.csv：全96相位窗口边界核验摘要；
- P0_E0_BASELINE_BINDING.csv：E0两个Seed的checkpoint、预测、指标和SHA身份；
- P0_ENVIRONMENT.json；
- P0_RECEIPT.json：input HEAD、文件SHA、读取范围、模型forward=0、backward=0、optimizer_updates=0、test_payload_reads=0；
- SHA256_MANIFEST.txt。

P0只有在A–G均PASS时才为P0_PASS。任何关键项BLOCKED，停止P1受影响部分，提交精确证据与建议研究者决策。不得以“代码能运行”替代科学定义核验。

## 4. 归档与交接
只在本工作包新路径写入P0报告，不修改历史冻结文件。完成后提交GitHub并远端回读SHA，更新HANDOFF、RESEARCH_STATUS、CURRENT_RUN_STATUS和逐轮日志。返回输入/输出Commit、branch、Task ID、实际本机路径、文件SHA、PASS/BLOCKED、未完成项、正式Fit=0、Test读取=0。
