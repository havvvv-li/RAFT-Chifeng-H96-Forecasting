# WP-COLLABORATION-REPLICATION V1.0
通用科研协同体系复用工作包 | 2026-11-25

母版：havvvv-li/PRDFA-CfN-Cold-Source-Load-Forecasting，main，固定规则来源 Commit 471df2669731493979d568a3bfa6dd7b52f0db63。本包迁移管理制度，不迁移PRDFA-CfN研究事实、数据、模型、结果、授权或当前任务。另一研究方向使用自己的现有ChatGPT/Codex窗口和独立Private仓库。

## 使用流程
1. 研究者将 CHATGPT_INITIALIZATION_PROMPT.md 发给目标研究已有ChatGPT；将 CODEX_INITIALIZATION_PROMPT.md 发给目标研究已有Codex。两端可分别整理历史，但不得相互猜测缺失事实。
2. Codex识别目标工程、检查现有仓库、建立新Private仓库（已有适用私仓则先核实并报告，不误覆盖），将 templates/ 按相对路径实例化到目标仓库根目录，填 PROJECT_BINDINGS.md，恢复历史资产和真实运行状态；执行门禁、敏感资产检查、实际提交与远端验收。
3. Codex返回目标URL、main、实际Commit及证据路径；研究者交给目标ChatGPT并确认连接器读写权限。ChatGPT从当前对话恢复历史全过程，以真实源文件补证；构建独立历史专题、研究总HANDOFF、科研日志和决策档案；提交并核验。
4. Codex读取目标仓库最新HEAD及ChatGPT历史提交，提交接续日志、更新工程事实；双方完成 ACCEPTANCE_MATRIX.md 的相应验收并返回真实Commit。以后每轮均提交，不需要每次另发初始化指令。

## 使用文件
- CHATGPT_INITIALIZATION_PROMPT.md / CODEX_INITIALIZATION_PROMPT.md：两端可复制指令（读取本包最新可验证提交）。
- templates/：直接复制的通用正式制度；仅替换项目绑定及项目具体评价要求；不复制母版HANDOFF和研究结果。
- ACCEPTANCE_MATRIX.md：制度等价与实际初始化验收。
- SOURCE_AND_ADAPTATION_REGISTER.md：母版固定来源、允许改动和保真核对方法。
- templates/PROJECT_BINDINGS.md：目标项目真实身份与研究特定参数、授权记录。

不必等待另一端才开始历史整理，但先完成仓库初始化并确认权限，才能宣布已提交。禁止为归档重新训练、改分区、解封测试或外传未授权数据。模板中未填写内容保持 PENDING，不得虚构。母版固定路径可作为审阅依据；实例化后新仓库内自包含规则，不依赖跨仓权限。
