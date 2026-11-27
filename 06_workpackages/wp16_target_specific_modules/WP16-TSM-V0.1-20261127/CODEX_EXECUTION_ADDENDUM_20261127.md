# WP16-TSM Codex执行补充说明｜2026-11-27

任务ID：`WP16-TSM-ENGINEERING-AND-6-FITS-20261127`  
仓库：`havvvv-li/RAFT-Chifeng-H96-Forecasting` · 分支：`main`  
本轮实际输入HEAD：`2afa78c3226b8298fda540b000089431b6f0ff86`  
工作包：`06_workpackages/wp16_target_specific_modules/WP16-TSM-V0.1-20261127/`

## 1. 输入版本

原 `CODEX_TASK.md` 中的 `0de0a55bef41e9199a0fdd6862370790c2c41501` 是工作包编写时的历史锚点，不是本轮执行基线。Codex必须先同步当前main；若main继续前进，使用执行时最新HEAD并记录。不得回退到旧Commit。

最新相关事实：
- `95f52752da897445f9588932fe3800da6c28c27b`：完成WP15-B PV投影全分区配对审计，并记录研究者对WP16三个模块及6个Fit的条件授权。
- `2afa78c3226b8298fda540b000089431b6f0ff86`：修正PV夜间Ramp宏平均值，正确值为2.465，旧值2.435不再使用。

## 2. 已有正式授权

研究者已于2026-11-27明确授权：LD-1、WD-1、PV-1分别使用Seed42/3407，共6个正式Train-only Fit；前提是相应模块的工程门禁、合成测试、真实数据只读前向及科研协议门禁通过，无需逐模块重复申请。

授权仅覆盖上述6个开发域Fit、冻结Val选择/保护和Cold-Val开发评价；不覆盖Test访问、超参数搜索、追加Seed或自动组合模型。V3.1、L720/H96、15min、Oracle-weather、Train-only scaler/差分统计不变。Final Test 2022-12-20—12-31继续SEALED。

**授权不允许Codex自行补写未定义的科研超参数。** 只有当某模块的结构、损失、权重、输出约束、Checkpoint选择和评价口径均能由已冻结协议/源码唯一确定时，该模块才可通过协议门禁。存在歧义时不得猜测、调参或用Val/Cold-Val反向选权重；保留工程准备成果并标记 `ENGINEERING_READY / FIT_BLOCKED_PROTOCOL_GAP`。

## 3. 正式Fit前的协议完整性核验

以下问题必须对照当前main源码和冻结协议逐项核验。若已有唯一冻结定义，Codex须给出文件路径、行号和代码证据；若没有，不得自行决定。

### 3.1 PV-1选模口径冲突
`PROTOCOL_V0.1.md`统一评价段要求按冻结WP15-B规则使用raw C槽指标；PV专属段又要求训练损失、Val/C选择和推理均使用同一物理投影。两者不能同时作为唯一Checkpoint选择规则。

必须追溯WP15-B选择合同、E0 raw/nonnegative/night_projected资产和实际选模源码，分别说明raw/投影输出用于训练损失、V槽保护、C槽Checkpoint选择、Cold-Val主排序和最终推理的确切口径。若无法唯一消除冲突，PV-1不得启动正式Fit，提交最小协议修订建议供科研审阅。

### 3.2 PV-1辅助损失未定义
PV专属段要求可微raw违规辅助项，但未给出明确公式、固定权重、主投影损失计算坐标/归一化口径及其与Train-only scaler的梯度衔接。不得自行搜索权重或依据Val/Cold-Val调节。未找到唯一冻结定义时，PV-1 Fit阻断。

### 3.3 LD-1趋势—残差和Ramp监督
核实低通滤波器、窗口/截止尺度、边界处理、趋势/残差监督权重、Ramp辅助损失定义/权重是否已有唯一规定。若仅有概念描述，可完成接口、配置字段、合成测试及候选实现说明；不得把未冻结选择当成正式实验配置。

### 3.4 WD-1天气条件与动态辅助头
核实未来Oracle天气通道索引/变换、条件注入位置、Ramp方向/幅值辅助目标与损失权重，以及相位输出是否仅作诊断。必须映射到真实B0接口；若辅助监督定义或权重缺失，不得自行调参。

### 3.5 通用训练配置
逐项核对实际冻结源码/配置/注册表与V0.1所列Batch32、20 Epoch、AdamW、LR 3e-4至3e-5 cosine、weight decay 1e-4、gradient clip 1、width12、原dropout、每Fit 20,140 committed updates。任何不一致先定位并阻断受影响模块，不得静默修改。

## 4. Codex执行范围

1. 同步最新main，记录输入HEAD、工作区dirty状态、运行进程、资源和冻结目录状态；不得覆盖/中断既有工作。
2. 阅读AGENTS、HANDOFF、RESEARCH_STATUS、PROJECT_BINDINGS、CURRENT_RUN_STATUS、V2.1采用说明、归档政策V1.2、科研绘图规范、V3.1/V1.2协议、WP15-B源码/回执/PV审计及本工作包全部文件。
3. 完成B0源码映射、三模块接口/损失/输出/Checkpoint/评价映射和配置差异审计。
4. 在独立WP16目录实现模块代码、配置、训练入口、恢复、预测导出、指标、独立绘图脚本和FIGURE_MANIFEST接口；不得污染WP15-B正式目录。
5. 完成单元测试、仅合成数据的反向/optimizer step/save/resume、确定性、Test访问哨兵、真实数据只读前向、资源测试和绘图合成验收。真实数据预检不得Backward或Optimizer.step。
6. 未冻结的科研参数列入阻断清单和最小候选方案；不得通过扩大范围解决。
7. 仅对工程门禁与协议门禁均通过的模块，按已有授权执行对应两个Seed Fit。单模块失败只阻断该模块；其他独立且全部通过门禁的模块可继续。
8. 若启动正式运行，完成Val保护、Cold-Val逐日/pooled/macro-daily评价，生成真实预测-真值曲线、指标图、趋势/Ramp图、机制图和FIGURE_MANIFEST。合成图标记SYNTHETIC；未运行真实图标记PENDING。
9. 更新日志、HANDOFF、RESEARCH_STATUS、CURRENT_RUN_STATUS、CHANGELOG和工作包索引；提交main并逐文件远端回读/SHA核验。

## 5. 绝对边界

- 不读取、预测、评估或绘制Final Test。
- 不修改V3.1、WP15-B E0正式选择及历史结果。
- 不做超参数搜索、第三Seed或自动组合模型。
- 不使用Cold-Val训练或选择损失权重。
- 不把真实前向预检变成真实训练。
- PV transition定义为`~night & ~day`，允许非负正向输出，不得强制归零。
- 不虚构Runner状态、结果、图件或提交。

## 6. 最终回执

报告Task ID、实际输入/输出Commit、branch、各模块工程/协议门禁、源码映射、固定配置、合成测试、真实只读前向、资源/恢复测试、正式Fit矩阵（如启动）、Val保护、Cold-Val指标、真实图件/FIGURE_MANIFEST、SHA远端回读、未完成项、Fit/推理/Test访问统计和Final Test状态。若只完成工程准备，明确写 `ENGINEERING_READY`、`FIT_COMPLETE=NO`。

 
---

# 2026-11-27最新研究者澄清｜本补充文件当前控制条款

本节覆盖本文件前文、原`CODEX_TASK.md`、`START_HERE.md`及`PROTOCOL_V0.1.md`中任何允许Codex自动启动6个正式Fit的文字。

**Codex只做工程准备。正式运行由研究者本人手动执行。** Codex不得启动正式训练、正式Fit、正式Val/Cold-Val推理评价或Checkpoint选择。工程门禁通过后必须停止，状态为`ENGINEERING_READY / HUMAN_RUN_REQUIRED / FIT_COMPLETE=NO`。

允许：源码映射、模型实现、配置、单元测试、合成训练/反向/optimizer/save/resume、Train-only统计/窗口审计、有限Train只读前向接口冒烟、资源/恢复测试、绘图脚本/合成图验收、正式运行和恢复脚本编写、dry-run/preflight、命令文档及GitHub归档。

禁止：任何正式Fit或训练；真实Val/Cold-Val正式推理、指标评价、模型选择；Test访问；后台/Actions/自动任务触发正式入口。有限真实Train前向不得Backward、Optimizer.step、保存正式预测或计算指标。

Codex必须交付研究者本人运行的PowerShell正式启动命令、dry-run、恢复、状态查询和停止命令。正式启动命令只写入回执，Codex不得执行。

WP16准确定位为“全天气Train训练、寒潮Cold-Val优先选择的目标专属动态预测”。不是寒潮专属/寒潮过程感知模型。七日Val由5个Cold-Val日和2个Aux日组成，不能称为广泛正常天气验证；Cold-Val五天是一个连续留出时段，不是五个独立寒潮事件。详见决策文件`05_decisions/2026-11-27_WP16_ENGINEERING_ONLY_HUMAN_RUN_CLARIFICATION.md`。
