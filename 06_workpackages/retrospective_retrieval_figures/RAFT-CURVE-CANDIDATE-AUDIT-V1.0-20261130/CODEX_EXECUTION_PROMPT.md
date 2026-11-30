# Codex执行指令：RAFT H96预测曲线候选筛选 V1.0.1（轻量核心任务）

Task ID：RAFT-CURVE-CANDIDATE-AUDIT-V1.0-20261130
Repository：havvvv-li/RAFT-Chifeng-H96-Forecasting（Private）
Branch：main
工作包：06_workpackages/retrospective_retrieval_figures/RAFT-CURVE-CANDIDATE-AUDIT-V1.0-20261130/
本轮执行范围：06_workpackages/retrospective_retrieval_figures/RAFT-CURVE-CANDIDATE-AUDIT-V1.0-20261130/EXECUTION_SCOPE_REFINEMENT_V1.0.1.md
任务类型：只读现有预测输出；不训练、不新增推理、不制作最终六图/七图。

## 任务目标

**本轮只做一件核心工作：找到1–2组真实、身份清楚、最适合汇报展示的无检索/有检索预测曲线对比（真实值＋两组预测）。** 尽量利用已存在的预测数组和配对指标，快速筛选，不做全面科研资产审计。

开始时读取最新main、AGENTS.md、HANDOFF.md、当前工作包START_HERE.md和本文件；再按需要读取WP15-A/WP10/WP15-B的相关协议或资产说明。无需重复通读所有治理文件或全仓库历史日志。检查本机工作区现状，不要打断其他任务，不要自动下载LFS。

## 只按以下顺序做核心检查

### 1. WP15-A（第一优先级）

这是本轮最重要的来源：B0为无检索基线，B1/B2为检索模型臂。

- 先利用已有Cold-Val配对汇总，优先PV，选出最值得检查的目标/日期。
- 只检查该候选对应的现成逐点最终预测和共同真实值文件。
- 若有同Seed、同C槽、同目标、同日期、同H96时间轴的B0/B1/B2曲线，制作对比预览。
- 准确标注这是同Seed实验臂对照还是严格同Checkpoint干预；不得夸大因果含义。
- 若逐点预测不存在、只有汇总指标或中间状态，立即记为不可绘制，不运行Forward补齐。
- 现有汇总结果显示Cold-Val整体不一定有检索收益。若只找到某日局部改善，必须同时说明整体指标背景，不能说检索整体有效。

### 2. WP10（第二优先级）

仅在WP15-A没有可绘制配对时检查。

- 检查现有WP10预测输出中是否同时存在真正的最终H96预测和合法无检索对照。
- 只有在必要时才查看对应分支定义，判断Local branch能否合法作为无检索预测；不得默认它就是无检索反事实。
- 不要把纯检索Value、Top-K候选未来轨迹或中间分支张量称为最终预测。
- 只核对最可能形成对照的少量文件/候选，不全面扫描全部模型与中间输出。

### 3. WP15-B（按需）

仅当WP15-A和WP10无法提供可用曲线、但仍需要独立无检索参考曲线时，检查一个最相关的WP15-B预测资产即可。

注意：WP15-B E0–E4均不使用相似检索。只能作为无检索预测案例，不能作为检索模型，也不能与其他实验拼接后声称严格检索开关对照。

WP17-CPA本轮默认不检查。

## 候选筛选和绘图

- 优先Cold-Val、PV；若没有合格PV案例，再看Wind或Load。
- 只挑1–2组最有展示价值的候选；不要求穷举全部日期/Seed。必要时查看另一个Seed或邻近日期作简单稳健性核对。
- 曲线必须来自已保存的真实预测和真值，时间轴、目标、单位和逆归一化口径一致。
- 视觉上关注日内形状、峰谷位置、幅值和Ramp差异。
- 只对入选候选复核必要的MAE/RMSE；整体指标直接引用已有归档结果。
- 若没有真实配对或没有正向案例，如实报告，不得通过跨实验拼接制造检索收益。

## 最小交付

- `CURVE_CANDIDATE_AUDIT.md`：简明结论、来源、是否有合法配对、推荐候选和限制。
- `CURVE_CANDIDATE_TABLE.csv`：仅记录实际核验的候选。
- 最多1–2张候选预览图。
- `AUDIT_RECEIPT.json`：记录入选源文件路径、必要身份信息和任务边界。

不要求全量SHA清单、通用化审计脚本、合成测试、全部模型/日期/Seed的完整资产盘点。对实际入选的源文件记录SHA即可。

## 禁止边界

Fit=0；训练=0；model forward/inference=0；新预测=0；retrieval recomputation=0；Top-K search/reorder=0；Final Test access=0。Final Test保持SEALED。不得为了补齐曲线而重跑推理。

## 归档和停止

把简明报告、候选表、预览和Receipt提交到GitHub main；更新HANDOFF、RESEARCH_STATUS、RESEARCH_RESUME_PROMPT、CURRENT_RUN_STATUS中的当前任务状态。只核验本次新增/修改文件和最新HEAD，不做无关的全仓库审计。

完成后停止，等待研究者选择案例。**本轮不制作最终HRET六图/七图，不启动任何新训练或推理。**

若本文件与V1.0原始任务书中超出核心范围的检查要求冲突，以本V1.0.1轻量执行指令和EXECUTION_SCOPE_REFINEMENT_V1.0.1.md为准；V1.0关于预测身份、配对语义和Final Test隔离的科研规则继续有效。
