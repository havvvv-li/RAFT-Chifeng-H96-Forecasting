# WP17-CPA V1.0｜Codex P1完整工程实现与正式运行前验收任务书

Task ID：WP17-CPA-P1-ENGINEERING-READY-V1.0  
输入Commit：P0通过后的main HEAD  
前置门禁：P0_READONLY_AUDIT_REPORT.md必须为P0_PASS；研究协议必须标记FROZEN。  
唯一协议：06_workpackages/wp17_cold_process_aware/WP17-CPA-V1.0-20261128/RESEARCH_EXPERIMENT_PROTOCOL_V1.0_CANDIDATE.md（P0通过后更新为FROZEN副本或发布冻结标记；不得改动研究内容）

## 1. 授权边界

研究者授权Codex完成D/D+S/W完整工程实现、合成测试、资源benchmark、训练/恢复/评价/绘图接口和人工启动命令。

允许：新增WP17源码、配置、测试、合成forward/backward、合成数据100–200步benchmark、开发资产读取与特征索引审计、真实数据数值/形状/掩码检查（不做模型前向）。

禁止：任何真实Train/Val模型forward、backward、Optimizer.step、预测、Checkpoint选择、正式Fit；不得启动6 Fit；不得访问Test载荷；不得改V3.1、WP15-B冻结源码或E0资产；不得调整Fit矩阵/Seed/模型机制/训练预算；不得自动增加超参搜索、Seed或实验臂。

若某机制无法按协议实现，标记BLOCKED，不得用静态拼接、均值池化、单尺度、单头残差、末端修正、二元权重或减少模块替代。

## 2. 必须实现的六个Fit身份

唯一新增Fit注册表：
- WP17CPA-V1-D-S42
- WP17CPA-V1-D-S3407
- WP17CPA-V1-DS-S42
- WP17CPA-V1-DS-S3407
- WP17CPA-V1-W-S42
- WP17CPA-V1-W-S3407

E0仅引用WP15B-V12-E0-S42和WP15B-V12-E0-S3407。不得新增E0 Fit。

## 3. 工程目录与冻结隔离

新增代码/配置/测试/实验输出使用WP17独立版本目录，建议：
- 07_src/wp17_cpa_v1/
- 08_configs/wp17_cpa_v1/
- 09_tests/wp17_cpa_v1/
- 10_experiments/WP17-CPA/V1.0/SPLIT_V3.1/
- 12_figures/wp17_cpa_v1/
- 13_reports/wp17_cpa_v1/

所有源依赖SHA写入release manifest。禁止改写WP15-B历史源文件、数据、Checkpoint、V3.1 manifest、PV物理资产。

## 4. 模型实现硬要求

### D
- 复用B0完整骨干和三个独立目标Decoder。
- 保留B0历史power/weather TCN沿720槽的输出。
- 构造4/16/96槽三尺度Tokens，180+45+8=233。
- 末尾48槽partial patch使用有效mask；不丢弃720槽尾部。
- Tokens含power/weather两种模态、scale embedding、相对时间位置编码。
- 历史K/V共享，未来每个目标各96个Query，3头×4维cross-attention，逐时刻输出。
- Attention context通过协议规定的残差路径进入预测头之前隐藏特征。
- 不得把Tokens池化成单一静态向量；不得仅可视化attention却不参与预测。

### D+S
完整复用D结构并实现：
- 480槽低温过程输入，含最近96h历史384槽和未来24h Oracle 96槽；状态公式与15分钟全局时间对齐严格按协议。
- 冲击、累积/持续、恢复三分支因果TCN；指定输入通道组、dilation、width12、kernel3、残差结构和36→12融合。
- 输出Z[B,96,12]。
- Z逐时刻条件化Wind/PV/Load各自Query。
- Z逐时刻生成Wind/PV/Load各自gamma/beta，零初始化输出层、有界调制。
- 保存Z、Query调制、注意力权重、gamma/beta及机制诊断；确保所有分支梯度可达预测损失。
- 不得删掉Query条件路径或FiLM路径，不得改成简单拼接或静态日级向量。

### W
- 原始B0预测网络及输入完全不变。
- 只实现连续严重度逐预测时刻加权point normalized MSE。
- alpha=2，尺度为Train正值P90，权重归一化按实际训练窗口出现次数全局计算。
- 不得改变采样、Batch、Epoch、Optimizer更新、损失中其他项或推理结构。

## 5. 训练/恢复/选模Runner

严格继承协议的V1.2训练配置、20Epoch、Batch32、32209窗口、1007步/Epoch、20140更新/Fit、Seed42/3407。
实现：
- 确定性Fit registry、seed和训练窗口排列；
- B0公共模块同Seed初始化一致，D与D+S共享D模块初始化一致，新增模块独立随机流；
- AdamW与冻结cosine LR；
- 每Epoch完整日志、finite loss/gradient检查；
- 原子LAST事务、模型/optimizer/RNG状态恢复、独占锁；
- V/C两个独立Checkpoint槽、最早最低Epoch选择；
- 12项七日Val保护和E0同Seed配对；
- 完成回执绑定源码、配置、数据、split、Seed、Checkpoint与输出SHA；
- 只生成手动启动入口，默认拒绝启动正式Fit，除非研究者本人运行唯一人工命令。

不得在P1中运行真实训练、真实验证前向或真实预测。

## 6. 评价、机制证据和绘图

实现完整METRICS_LONG、逐日/逐目标/双Seed配对、严重度分层、Persistence描述性基线、PV raw/nonnegative/night_projected、Ramp/峰谷/幅值/相位指标。

图件至少包括：
1. 多尺度低温过程轨迹与严重度/权重分布；
2. 低温编码Z时间序列与Probe；
3. D/D+S历史多尺度Tokens及未来Query Cross-Attention热图；
4. D+S三个目标gamma/beta时间变化及分布；
5. Wind/PV/Load逐日H96预测曲线，全部5个Cold-Val日期、两个Seed；
6. 连续5日趋势、Ramp与幅值/相位诊断；
7. 七日Val保护、逐日指标和严重度分层对比；
8. 六个新增Fit的训练收敛和配对摘要。
绘图脚本与训练解耦。合成图必须标记SYNTHETIC，不生成伪正式图。所有图遵循SCIENTIFIC_FIGURE_POLICY_V1.0并生成FIGURE_MANIFEST。

## 7. 合成验收与资源benchmark

必须覆盖：
- 温度阈值、C24/C48滞后、R24/R72窗口、D重置、U滞后、边界索引和15分钟相位；
- 全部96个起报相位，证明状态时间戳对齐；
- 480输入、96输出、233历史Tokens、partial patch mask；
- causal property：扰动未来时刻t之后的温度不能改变Z_t；
- D不包含S/W；D+S含完整S/Query/FiLM；W只改变loss；
- 所有目标的attention与FiLM参数有梯度；zero-init路径初始接近恒等；
- weighted loss全局均值归一化、Batch切分不改变权重常数；
- optimizer/LAST原子恢复、随机状态、完成回执、重复启动保护；
- synthetic forward/backward、非有限值阻断、全部输出形状；
- 100–200步synthetic benchmark，报告GPU/CPU、峰值显存、步时、预估六Fit总耗时。
若显存/速度不足，先优化实现效率，不改协议结构和训练预算；仍不足则阻断并报告。

## 8. P1验收标准

必须全部PASS：
- P0证据和协议冻结绑定；
- 六Fit注册表精确；
- D/D+S/W完整机制逐项实现；
- 无未声明的结构/输入/损失变化；
- 训练配置与V1.2一致；
- 合成测试全部PASS；
- benchmark与资源预算可用；
- 训练/恢复/评价/图件脚本齐全；
- 唯一人工PowerShell启动、状态、恢复命令已提供；
- P1真实Optimizer updates=0，真实模型forward=0，真实模型backward=0，正式Fit=0，Final Test payload reads=0。

输出ENGINEERING_ACCEPTANCE_REPORT.md、TEST_MATRIX.csv、SYNTHETIC_BENCHMARK.json、RUN_COMMANDS.md、RUN_MANIFEST_TEMPLATE.json、FIGURE_MANIFEST_TEMPLATE.csv、SHA256_MANIFEST.txt、CODEX_RECEIPT.json。状态只能为ENGINEERING_READY / HUMAN_RUN_REQUIRED / FIT_COMPLETE=NO，或ENGINEERING_BLOCKED。

## 9. 研究者人工运行交付

只有P1全部PASS后，Codex提供一条普通PowerShell唯一启动命令，依次执行六个Fit，不允许自动启动E0。另提供只读status、同Fit安全resume和停止建议。命令必须绑定本工作包输入Commit、release SHA、Fit registry、环境指纹和独占锁；任何身份不符拒绝启动。

Codex不得运行该命令，不得代替研究者启动Fit。

## 10. 提交与回执

新增源码、配置、测试、脚本、合成日志、benchmark、图件模板、验收报告和SHA全部提交私人GitHub main并远端回读。更新HANDOFF、RESEARCH_STATUS、PROJECT_BINDINGS、CURRENT_RUN_STATUS、CHANGELOG及本轮日志。回执必须包含输入/输出Commit、Task ID、分支、本机路径、改动文件、测试结果、资源预算、未完成项、真实更新=0、Fit=0、Test读取=0。
