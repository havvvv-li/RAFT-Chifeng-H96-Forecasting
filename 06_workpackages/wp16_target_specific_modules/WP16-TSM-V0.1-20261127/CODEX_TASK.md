
> **SUPERSEDING EXECUTION INSTRUCTION (2026-11-27): CODEX ENGINEERING PREPARATION ONLY — HUMAN RUN REQUIRED.** Do not launch any formal Fit, training, formal inference, Val/Cold-Val evaluation or checkpoint selection, even if all gates pass. The researcher personally runs the formal experiment. The original instructions below that say “directly execute 6 Fits” are superseded. See `05_decisions/2026-11-27_WP16_ENGINEERING_ONLY_HUMAN_RUN_CLARIFICATION.md` and `CODEX_EXECUTION_ADDENDUM_20261127.md`.

## 当前任务范围（强制覆盖下文旧执行步骤）

Codex完成三模块全部正式运行前准备：源码映射、独立实现、配置、单元/合成测试、Train-only统计与窗口合同审计、有限真实Train只读前向冒烟、资源与恢复测试、绘图脚本与合成图验收、运行注册表和正式启动/恢复脚本。

**不允许**运行6个正式Fit、正式训练、真实Val/Cold-Val推理评价、Checkpoint选择或任何Test访问。真实Train前向仅允许小批次接口冒烟，不得保存正式预测、计算指标或执行Backward/Optimizer.step。

最终必须交付：
1. `ENGINEERING_READY / HUMAN_RUN_REQUIRED / FIT_COMPLETE=NO`或逐模块明确阻断状态；
2. 一条正式PowerShell启动命令（仅写入回执，不执行）；
3. dry-run/preflight命令；
4. 中断恢复、状态查询和安全停止命令；
5. 运行前冻结清单、预计资源/时间、输出结构、图件合同和完整审计回执。

Codex完成后停止并等待研究者本人审阅及手动运行，不得以后台、Actions或其他方式自动触发正式入口。

**研究定位：**全天气Train训练、寒潮Cold-Val优先选择的目标专属动态预测。不是寒潮专属模型；七日Val=五个Cold-Val日+两个Aux日，不是广泛正常天气验证。详见当前决策文件。
# Codex单次执行任务｜WP16-TSM三目标专属模块工程准备（正式运行由研究者本人执行）

输入main Commit：执行前必须读取main实时HEAD；本次澄清形成于决策Commit 9a8737d40770380393a7aa76ca62f63f0ee44808及审阅Commit dcd41f61878f42474e3403f5e966a5143adb681c
仓库：`havvvv-li/RAFT-Chifeng-H96-Forecasting`
工作包：`06_workpackages/wp16_target_specific_modules/WP16-TSM-V0.1-20261127/`
任务ID：`WP16-TSM-ENGINEERING-AND-6-FITS-20261127`

## 必须先读取
AGENTS.md、HANDOFF.md、RESEARCH_STATUS.md、PROJECT_BINDINGS.md、00_governance/CURRENT_RUN_STATUS.md、00_governance/RESEARCH_DATA_ARCHIVE_AND_CHATGPT_REVIEW_POLICY_V1.2.md、00_governance/SCIENTIFIC_FIGURE_POLICY_V1.0.md、Universal Research Standard V2.1，以及WP15-B V1.2/V3.1正式协议、源代码、窗口审计、正式Fit回执、WP15-B PV投影完整审计和本工作包PROTOCOL。

## 研究者本轮正式授权
2026-11-27明确授权三个模块工程准备通过后执行6个正式开发域Fit：LD-1、WD-1、PV-1分别使用Seed42/3407。不得再要求逐模块重复批准。该授权不包括Test访问、超参数搜索、追加Seed或自动组合模型。

## 执行方式：一个端到端任务，不要拆成多轮等批准
1. 核对实际HEAD、工作区、运行进程与资源；不得覆盖或中断既有冻结运行。
2. 完成三模块源码映射和协议核对，确认B0实现与工作包设计无接口冲突。
3. 在独立WP16目录实现三模块、配置、训练入口、恢复机制、预测导出、指标、绘图脚本。
4. 运行所有单元测试、合成训练/反向/优化器/恢复测试、Test访问哨兵、真实数据只读前向、资源测试。
5. 若某模块的合成门禁或真实前向门禁失败，仅阻断该模块；其余独立且通过门禁的模块继续。
6. 通过门禁的模块直接执行对应两个正式Seed Fit，无需再等待研究者逐模块批准。6 Fit按资源情况串行执行，支持中断恢复；不允许复用其他Seed的权重/优化器/scaler。
7. 执行Val保护、Cold-Val专项评价及完整逐Seed/逐日/逐目标报告。
8. 生成精选真实科研图、FIGURE_MANIFEST、指标表、运行清单、SHA256、审计收据、复现命令。
9. 更新HANDOFF、RESEARCH_STATUS、CHANGELOG、CURRENT_RUN_STATUS、逐轮科研日志和工作包索引，提交main并逐文件回读核验。

## 强制科学边界
- Train only用于拟合/scaler/差分统计；Val用于选模与保护；Cold-Val只评价；Test 12-20—12-31完全封存。
- 固定L720/H96、15min、未来Oracle-weather、V3.1 split、Train-only统计。
- 训练预算严格继承V1.2实际冻结配置；如协议/源码/注册表不一致先查清，不能静默变更。
- 正式Fit必须有真实Backward/Optimizer.step，但只作用于授权Train窗口。
- 不使用Cold-Val调参；不在运行中挑最好Seed；不以Cold-Val选择损失权重。
- PV物理投影必须在物理单位下执行，transition不得粗暴归零。
- 不自动把三个模块组合；每个模块独立Fit与报告。
- 禁止Test载荷读取、Test预测、Test指标或Test图件。
- 不修改WP15-B历史结果、E0正式选择、原协议及原始资产。

## 停止条件
真实数据访问越界、窗口或scaler来源不一致、PV物理掩码语义不一致、训练配置无法确认、Checkpoint/恢复事务损坏、Test哨兵触发、输出SHA不一致时，立即停止受影响模块并保存失败证据。不要通过放宽断言继续运行。

## 最终回执必须包含
Task ID；输入/输出Commit；每模块工程门禁；合成测试；正式Fit完成矩阵；Seed/Checkpoint/epochs/updates；Val保护逐项结果；Cold-Val关键指标；真实图件；SHA远端核验；未完成项；Fit/推理/Test访问统计；Final Test封存状态；一条可复现PowerShell入口和恢复命令。
