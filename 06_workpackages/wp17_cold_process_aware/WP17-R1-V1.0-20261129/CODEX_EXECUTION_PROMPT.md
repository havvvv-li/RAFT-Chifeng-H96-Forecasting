# Codex执行指令｜WP17-R1完整诊断工作包

唯一仓库：https://github.com/havvvv-li/RAFT-Chifeng-H96-Forecasting  
Branch：main  
工作包入口：06_workpackages/wp17_cold_process_aware/WP17-R1-V1.0-20261129/START_HERE.md  
设计输入Commit：47a06a9406cf90b249e9e1166b3ded3a063b53bc

你负责按工作包完成授权后的工程诊断、数据审计、脚本、结果和图件归档。ChatGPT负责科研分析和协议；研究者负责执行授权。先读AGENTS、HANDOFF、RESEARCH_STATUS、PROJECT_BINDINGS、CURRENT_RUN_STATUS、TURN_ARCHIVE_AND_CONTINUITY_PROTOCOL、SCIENTIFIC_FIGURE_POLICY，以及本工作包全部文件。

## 重要：当前执行门禁

研究者本轮批准的是制定和归档WP17-R1工作包，尚未批准真实Checkpoint前向或真实Train-only检索计算。先读取EXECUTION_AUTHORIZATION_V1.0.json。

若其中real_checkpoint_forward、train_only_retrieval_audit、codex_execution均不是true：
- 只做仓库同步、文件阅读、工作区保护和报告当前授权状态；
- 不运行模型、不读取/处理开发数据、不运行检索、不生成真实诊断结果；
- 不修改任何执行授权字段；
- 将当前任务记为WAITING_RESEARCHER_EXECUTION_AUTHORIZATION。

只有研究者另行明确授权并更新该文件后，才可执行对应阶段。不能将本工作包设计批准当作运行授权。

## 获批后一次性执行顺序

1. R1-P0：资产、Checkpoint、源码、环境和数据身份只读绑定；验证WP17 V1.0文件未变化。
2. R1-P1：先Checkpoint原预测复现；通过后才做严格Q_OFF/FILM_OFF/QF_OFF、固定6h块错位、C/V Probe、Attention lag和12月14日Load误差分解。
3. R1-P2：构建Train-only候选库，执行D0–D7和K={1,5,10,20}检索支持审计；先锁定Top-K，再单独评价Val未来Value。
4. R1-P3：按OUTPUT_AND_ACCEPTANCE_CONTRACT进行独立复算、图件、RAFT re-entry判断和完整归档。

## 不可偏离

- 不新增正式Fit，不训练，不backward，不Optimizer.step，不Checkpoint重选。
- 不组合D+S+W，不调整WP17 V1.0结构。
- 不修改WP17 V1.0冻结源码、数据、Checkpoint、Release、Scaler或split。
- 严格路径关闭必须hook投影输出，不能将Z置零冒充关闭。
- Probe按32304个唯一Train目标时刻t=720…33023去重，前段使用对应窗口Lead0，最后95个时刻使用最后合法窗口Lead1…95；每个目标时刻仅一次，Train-only拟合。
- 检索Key/排序函数不能接收Query未来真实功率；必须通过未来真值扰动单测。
- 候选库只有Train；Val不入库；Context仅按合法历史使用。
- 12月13–17是一个Cold过程，18–19为Aux，不是普通天气验证。
- Final Test 2022-12-20至12-31载荷永远SEALED。
- 任一身份/复现/防泄漏门禁失败，立即BLOCK，不要猜测修复。

## 资源与结果

先复用已有NPZ和MECHANISM_EVIDENCE；只补充必要的冻结Checkpoint前向。按目标/Seed/日期保留结果。所有新增源码、测试、脚本、派生CSV/JSON/NPZ、图件、清单、失败回执均提交main。遵循最小核心证据包，不按文件数量堆砌。

最终更新HANDOFF、RESEARCH_STATUS、PROJECT_BINDINGS、CURRENT_RUN_STATUS、CHANGELOG和04_journal。提交后远端回读核验。回执必须含Task ID、Input/Output Commit、branch、实际本机路径、文件SHA、测试、是否真实Checkpoint前向、是否检索、Fit=0、optimizer updates=0、Test payload reads=0、未完成项及原因。