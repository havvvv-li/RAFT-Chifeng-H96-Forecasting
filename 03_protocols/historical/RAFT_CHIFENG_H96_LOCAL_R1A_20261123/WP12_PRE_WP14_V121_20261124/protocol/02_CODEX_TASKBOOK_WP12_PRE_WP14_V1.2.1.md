# Codex实现任务书：WP12-PRE + WP14（V1.2.1）

**任务性质：** 一次性完成正式拟合前的完整准备  
**当前授权：** WP12-PRE只读核验；WP14无训练检索诊断；WP14模型工程实现、合成测试和资源估计  
**正式拟合：** NO-GO  
**Final Test：** SEALED

## 给当前Codex窗口的总指令

在当前RAFT赤峰H96工程中继续工作，不新建项目，不重复WP0-WP11。完整阅读V1.2.1工作包所有文件。V1.2.1是本阶段唯一执行依据；V1.1仅用于理解历史决策，冲突时以V1.2.1为准。

本轮需要一次性完成WP12-PRE和WP14两层工作：
- WP12-PRE：开发资产和接口只读核验；
- WP14 Layer A：真实开发数据上的无训练多视角检索诊断；
- WP14 Layer B：完整模型、训练入口、评价接口、合成测试和资源估计准备。

不得在WP12-PRE与WP14之间停下来要求研究者逐项批准；但任何真实训练、梯度更新和正式拟合均禁止。

---

## WP0：工程与既有基准身份复核（只读）

1. 定位当前工程根目录和WP11已验收代码。
2. 登记Python解释器绝对路径、版本、PyTorch/CUDA、GPU及显存。
3. 复核WP11基准代码、权重、配置、任务注册表、数据指纹和结果身份。
4. 既有RAFT-Uni/Multi、R1-A、WP11首批运行资产只登记，不覆盖、不重跑。
5. 不假设存在已冻结的非检索H96预测器；发现其他代码只登记。
6. 输出`WP12_PRE/BASELINE_IDENTITY.md`及SHA256清单。

## WP1：WP12-PRE气象与日历资产核验

逐个真实文件核验，不允许从旧报告推断：
- 路径、文件名、格式、来源、SHA256；
- 数据覆盖起止；
- 字段名称、单位、缺失、重复、异常；
- 原生频率、时间戳含义、时区；
- 与15min功率索引的对齐；
- 观测、再分析、Oracle、NWP的身份区别；
- 风向必须评估sin/cos转换；
- 日历字段来源和可复现生成规则；
- 未来96点天气是否存在，来源是事后实况/再分析还是起报时可用NWP；
- 如有NWP，必须核验issue time、lead time、valid time和发布时间。

如果气象文件覆盖全年且可能含12月，禁止读取、解压、扫描或哈希该容器。请求开发期独立导出。不能因为最终只使用11月以前数据就先读取整文件。

输出：
- `WEATHER_ASSET_IDENTITY.md`
- `WEATHER_FIELD_TIME_AUDIT.csv`
- `CALENDAR_ASSET_AUDIT.md`
- `NWP_ARCHIVE_AUDIT.md`
- `WEATHER_DEVELOPMENT_ONLY_MANIFEST.csv`
- `MISSING_ASSETS_AND_BLOCKERS.md`

## WP2：WP12-PRE时间合同和数据接口核验

1. 目标日d起报为d-1日23:45，23:45观测包含在历史Query中。
2. L=720，Query首点d-8日12:00，末点d-1日23:45，共720点。
3. H=96，目标日00:00至23:45。
4. Train/Ordinary Val/Cold-Val边界严格沿用既有协议。
5. Train监督Query和候选记忆库均为stride=1；验证仍为每日23:45 Query。
6. 候选Key 720点，Value为紧随Key的96点；Key和Value及其天气元数据必须完整位于Train。
7. 验证/Cold-Val检索只能使用Train候选库；Ordinary Val不得进入Cold-Val记忆库。
8. Train Query检索必须复用WP11已验收的完整足迹重叠屏蔽，逐项核对，不另造规则。
9. 归一化器只在Train拟合。
10. 沿用WP8.1 Phys目标口径，夜间PV处理不变；不得重新生成或清洗标签。
11. ECF-B2/GB只用于事后评价，不作为输入或筛选。
12. Final Test 2022年12月不可读取、哈希、解码、扫描或计算。

输出：
- `H96_TIME_CONTRACT_AUDIT.md`
- `H96_WEATHER_ALIGNMENT_AUDIT.csv`
- `MEMORY_BANK_SCHEMA.md`
- `TRAIN_OVERLAP_MASK_REUSE_AUDIT.md`
- `DATA_BOUNDARY_ATTESTATION.md`

## WP3：天气条件化Key-Value记忆库实现

实现统一候选记录结构：

- `candidate_id`
- `split`
- `key_start`, `key_end`
- `value_start`, `value_end`
- `available_at`
- `key_power[L,3]`
- `key_weather[L,F]`
- `value_power[96,3]`
- `value_weather[96,F]`
- `value_calendar[96,G]`
- `key_calendar`（如可用）
- `cold_state_history`
- `cold_state_future`
- `feature_manifest_id`

其中：
- `value_weather`必须与`value_power`逐时间点对齐；
- `value_calendar`必须与`value_power`逐时间点对齐；
- 候选完整Key+Value均属于Train；
- 未来天气元数据不替代真实功率Value；
- 缺失字段不得伪造或用无依据代理变量补齐。

对Query建立对应结构：
- `query_origin`
- `query_history_power`
- `query_history_weather`
- `query_future_weather_oracle`
- `query_future_calendar`
- `query_cold_state`
- `query_target_power`仅用于检索完成后的离线评价，不允许进入相似度输入。

输出：
- `MEMORY_BANK_SCHEMA.json`
- `MEMORY_BANK_INDEX.csv`
- `QUERY_INDEX.csv`
- `CANDIDATE_TIME_AUDIT.csv`
- `FEATURE_AVAILABILITY_MATRIX.csv`

## WP4：WP14 Layer A——无训练多视角检索诊断

### 4.1 视角与诊断组

至少实现：
- D0：原版共享Power-only检索；
- D1：目标专属Power-only；
- D2：目标专属Power+Calendar；
- D3：目标专属Power+历史天气；
- D4：目标专属Power+未来Oracle天气；
- D5：目标专属Power+历史天气+未来Oracle天气；
- D6：D5+Calendar；
- D7：D6+连续低温状态（字段支持时）。

每组Top-K：1、5、10、20。不得把这些诊断组合自动转成正式训练任务。

### 4.2 相似度实现

- Power：RAFT Pearson作为基准；另报告目标通道功率水平/变化差异。共享三目标与目标专属评分分开。
- 历史天气：按字段处理；尺度仅Train拟合；风向sin/cos；不要将所有字段机械套Pearson。
- 未来天气：Query的目标日Oracle未来天气，与每个候选Value时段的历史天气逐时对齐比较。
- Calendar：星期、节假日、季节位置、目标日96点时段等独立评分。
- Cold state：仅从连续温度序列构造6h/24h/72h连续数值状态；阈值只从Train估计；不得读取ECF/GB标签生成特征。

先单视角排序，再采用每个Query内百分位秩归一化进行简单等权融合。不要训练相似度权重。不得利用Cold-Val调权。

### 4.3 目标专属字段映射

按实际字段清单映射：
- Wind：风电功率、风速、风向、温度等实际可用字段；
- PV：光伏功率、辐照、云量、温度等实际可用字段；
- Load：负荷、温度、湿度、日历等实际可用字段。

字段不存在就标记不支持，不得编造。每个目标可以有独立Top-K，但候选Value仍保留96×3联合功率轨迹。

### 4.4 评价

报告：
- 相似度、Top-K权重、熵、Neff；
- 候选日期多样性、Top-K窗口重叠；
- 检索Value的MAE/RMSE/NRMSE、日内相关、一阶差分相关、Ramp MAE；
- 与lag96、冻结RAFT输出、随机检索、Key-Value错配对照；
- Wind/PV/Load分别报告；PV全天与有效白天分开；
- Ordinary Val为开发选择；Cold-Val在方案冻结后一次性有限确认。

目标日真实未来功率只用于排序完成后的评估，任何代码不得将其传入检索打分函数。

输出：
- `RETRIEVAL_VIEW_RESULTS.csv`
- `RETRIEVAL_TOPK_CASES.csv`
- `RETRIEVAL_VALUE_METRICS.csv`
- `RETRIEVAL_SUPPORT_DIVERSITY.csv`
- `RETRIEVAL_NEGATIVE_CONTROLS.csv`
- `WP14_LAYER_A_RESEARCH_REPORT.md`

## WP5：WP14 Layer B——模型工程准备（不训练）

准备新RAFT-Weather模型模块：
1. 历史功率/历史气象上下文编码；
2. 未来Oracle天气与日历编码；
3. 多视角检索与目标专属Top-K；
4. 96×3联合Value读取；
5. Wind/PV/Load三个目标专属预测头；
6. 原版RAFT冻结基准兼容；
7. 检索候选、相似度、Top-K、权重可追溯导出。

预测头首版采用轻量、可解释结构，不直接堆叠复杂Cross-Attention。WP14不实现WP15可靠性门控；可靠性门控接口只留明确定义，不训练。

模型必须支持：
- 某个天气视角关闭；
- Oracle未来天气关闭；
- 日历关闭；
- 连续低温状态关闭；
- shared retrieval / target-specific retrieval；
- K=1/5/10/20配置；
- 完整联合Value保留。

不得把相似度权重描述为通过预测损失端到端学习。Top-K/相似度可预计算，预测头学习如何使用检索Value。

输出：
- 模型源代码；
- `MODEL_ARCHITECTURE.md`
- `MODEL_PARAMETER_AUDIT.csv`
- `RUNTIME_CONFIGS.yaml`
- `TRAINING_ENTRY.py`（带NO-GO门禁）
- `EVALUATION_ENTRY.py`
- `PREDICTION_OUTPUT_SCHEMA.md`

## WP6：合成测试、资源估计与运行准备

必须用合成数据验证：
- Uni/Multi与目标专属输出形状；
- 天气缺失字段关闭；
- Key/Value/未来天气对齐；
- 候选完整位于Train；
- Query目标未来功率不进入检索函数；
- Top-K排序可复现；
- 目标专属检索确实允许不同候选；
- 联合Value仍为96×3；
- 训练重叠掩码与WP11一致；
- 预测头梯度传播；
- Checkpoint保存/恢复；
- 授权门禁拒绝真实拟合。

资源估计必须基于实际RTX 3050 Laptop 4GB及WP11核验环境，区分：
- 无训练检索诊断耗时；
- 真实模型训练预计耗时；
- CPU/GPU峰值显存；
- 检索预计算磁盘占用；
- 不确定性和保守估计。

禁止真实数据optimizer step。

输出：
- `UNIT_TEST_REPORT.md`
- `SYNTHETIC_SMOKE_TEST_REPORT.md`
- `RESOURCE_ESTIMATION.md`
- `NO_FITTING_ATTESTATION.md`

## WP7：最终科研审计包

交付ZIP至少包含：
- START_HERE.md
- V1.2.1协议
- WP12-PRE全部资产和时间审计
- WP14 Layer A检索诊断报告和逐Query轨迹
- WP14 Layer B模型代码与接口
- R1/WP11基准身份映射
- 配置与任务注册表
- 单元测试和合成测试
- 资源估计
- SHA256清单
- NO-FITTING回执

仅在所列模块均通过时使用下列状态：
`WP12-PRE COMPLETE / WP14 LAYER-A COMPLETE / WP14 ENGINEERING READY FOR REVIEW / FORMAL FITTING NOT AUTHORIZED / FINAL TEST SEALED`

## 硬性停止条件

出现以下情况立即停止受影响模块并报告：
- 气象文件可能触及12月封存数据；
- 时间戳或时区无法确认；
- Oracle与NWP身份混淆；
- 未来天气与Value无法逐点对齐；
- Train候选Key/Value越界；
- 无法复用WP11重叠屏蔽；
- 缺失字段被静默填补；
- ECF/GB被作为输入或筛选；
- 检索打分代码接收到目标未来功率；
- 真实数据发生optimizer step；
- 任务配置与V1.2.1冲突。

遇到问题先提交证据，不得自行改协议。

---

# V1.2.1 研究者勘误

## 生效范围
本补充覆盖 V1.2 中与目标口径或选择制度相抵触的条款。执行 WP12-PRE、WP14 A/B，WP13 已取消。Final Test SEALED。正式拟合权限为零。

## PV
审计三分区原始 PV 正负值、日间负值幅度和连续长度、对应太阳高度、原有夜间掩码、地理坐标及时间/算法来源。必须核实正向发电计量语义，厂用电净计量不能被默认当作错误。Phys-v1 为既有冻结档；候选 Phys-v2 夜间几何高度 ≤0° 置零，昼间负值置零，保留昼间正值及 Wind/Load。独立派生、逐点比对、图、清单及 SHA256。如语义或站点未经证实，暂停 v2 正式采用，保留候选敏感性资产。任何 WP14 同组的历史功率、Value、Train scaler、基线与评价共用版本。历史 WP11/R1-A 为 v1。PV 报告全天和有效白天评价；仅对达到已声明正阈值的分母算 MAPE。

## 开发选择与 Checkpoint
Layer A 保留 Ordinary 开发、冻结后 Cold 一次有限确认；不得从该次 Cold 反馈调视角、K、融合或尺度。此纪律未被后续正式模型选择条款改变。
未来正式模型配置及有限预注册超参数以 Cold-Val 为主，Ordinary 为辅助与各目标非劣化约束。C 同域指标是选择性开发证据。C/O 依据各自域独立保存及恢复，并进行两域交叉评价。预算、调度、检查点间隔与候选矩阵预先登记。Ordinary 不得单独决定寒潮最终轮次或配置。Cold 三天仅一个连续事件；基于 Train 连续气温检查事件级替代验证可行性，不用 ECF/GB 构造状态或候选过滤。选择规则为待研究者审阅的可复现提案，尚无正式拟合配置或指令。

## 交付
增加 PV_PHYS_V1_V2_COMPARISON.md、PV_SOLAR_ALTITUDE_AUDIT.csv、PV_NEGATIVE_VALUE_AUDIT.csv、PHYS_V2_DATA_MANIFEST.csv、COLD_PRIMARY_SELECTION_PROTOCOL.md、CHECKPOINT_O_C_SELECTION_RULES.md、COLD_EVENT_CV_FEASIBILITY.md 和本勘误。各子模块按证据标记准备度。真实数据无 backward、optimizer step 和拟合。既有标签、WP11、GitHub 不改动。
