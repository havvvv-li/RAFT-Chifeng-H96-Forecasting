# RAFT科研总 HANDOFF（2026-11-25，待目标仓库合并）
状态：HISTORY_RECONSTRUCTION_STAGED / TARGET_REPO_PENDING / NO_NEW_FIT / FINAL TEST SEALED（最后已知）。本文件是ChatGPT科研事实草稿，合并时以实际Codex运行回执更新工程事实，不覆盖更晚合法证据。

## 先读
AGENTS.md、PROJECT_BINDINGS.md、RESEARCH_STATUS.md、RESEARCH_RESUME_PROMPT.md（目标仓库由Codex实例化）；[历史专题](13_reports/research-history/V1.0/README.md)；最新正式协议及双seed补充条款（真实路径待迁移）；证据、决策、图件索引。

## 科研主线
面向极端低温稀缺工况的检索增强风光荷日前预测与可信知识迁移。以ICML 2025 RAFT高保真复现为起点，验证真实历史案例是否提供强基础预测器之外的增量；解决日内动态、低温状态、候选支持/多样性、Value表示、可靠拒绝与负迁移。不与PRDFA-CfN或A3的实验事实混合。

## 历史关键节点
R1-A 48 Fit完成，L720全模式O/C最优；WP9缺收敛历史，WP10发现每日监督仅80步且融合失真；WP11 stride1首12项完成，改善但不充分；WP12/WP14 Layer A冻结D4 Wind/PV和D0 Load，原始参考有信号不等于最终增益；WP14-FIT V1.1.2 9 Fit完成，B0 Cold C nMSE .20989优于B1 .21456和B2 .22357；WP15-A确认动态不足、低温候选未选、重复、相位、权重和Value问题，PV检索依赖强但净增益不成立。严谨区分冻结诊断/真实训练/选择偏差/假设。完整H01–H08及源索引保留。

## 当前有效协议
V3.1共同日期；Train1/1–12/10，Context11–12，Val13–19（Cold13–17、Aux18–19），Test20–31（Cold20–22），ECF12/5/3，未知保留。WP15-B V1.2+双seed补充：E0–E4×42/3407，10Fit；E0从头；L720/H96，32209 stride1窗，全96相位，Batch32/Epoch20，201400步；V/C raw选模，C对同seed E0-C七天12项1.05保护，Cold五日双seed均值主排序，E0可回退。Oracle天气只离线，PV原物理规则，Final Test单独授权。原V1.1未执行、停用；旧结果不可与新域混作公平比较。Seed2026/123未注册。详细见H08及原件。

## 工程与运行状态
最新已读PREP审计2026-11-25为READY、真实更新0、Final Test封存，上一轮ChatGPT科研审阅GO并建议手动启动。未获得任何随后正式运行回执，不能断言已运行/未运行或已完成。新治理任务不启动、重跑、修改、终止训练；由Codex迁移时查真实状态。

## 决策与下一步
先完成独立私仓迁移、模板实例化及18项验收；ChatGPT核HEAD/权限/原件，合并待提交档案并实际提交；Codex同步提交回执。再按冻结WP15-B实际状态接续（已有结果则只审阅，无结果依原授权由研究者运行），完整真实图件和动态证据；WP15-C检索重构、WP15-D低温过程编码待后续另行协议。没有增益允许E0保留，第三seed仅在后续确认中使用。禁止为了历史补档重训、测试解封或伪造结果。
