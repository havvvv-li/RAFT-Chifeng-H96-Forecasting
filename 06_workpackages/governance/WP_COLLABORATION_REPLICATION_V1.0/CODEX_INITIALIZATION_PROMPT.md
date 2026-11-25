# 交给另一研究路线现有Codex窗口的指令
研究者批准为当前独立研究路线建立GitHub私人科研仓库、迁移已有合法科研资产并复现PRDFA-CfN管理制度。当前任务是WP-GITHUB-INIT，不是启动新实验。
母版仓库：https://github.com/havvvv-li/PRDFA-CfN-Cold-Source-Load-Forecasting
母版工作包目录：06_workpackages/governance/WP_COLLABORATION_REPLICATION_V1.0/
规则来源Commit：471df2669731493979d568a3bfa6dd7b52f0db63；工作包在后续提交中，先同步/读取main并核对实际工作包Commit。读取START_HERE、SOURCE_AND_ADAPTATION_REGISTER、ACCEPTANCE_MATRIX、templates。

## 执行任务
1. 识别本窗口现有研究及实际本地根目录、冻结运行目录、现有Git/GitHub远端和权限。用本机已授权CLI建立新独立Private仓库，默认main；先检查同名或已存在仓库，避免覆盖/重复创建，若已有仓库需核对用途及研究者意图。建立独立归档工作区，不改变原运行路径、不干扰已批准运行。不推送母版仓库研究内容。
2. 将templates/内文件按相对路径复制为目标根目录及治理目录，填PROJECT_BINDINGS.md和万能接续指令中的实际项目/URL，依据本项目真实已冻结协议填写评价域、步长、目标、种子等。不得将母版研究专属字段当作当前事实。按目录规范创建真实索引、.gitignore及必要LFS规则，不制造空实验结果。记录母版工作包实际Commit和差异表；未决项PENDING。
3. 只读恢复本地全部历史科研资产：协议/任务书/工作包、代码/脚本、配置、测试、验收、训练日志、逐Epoch、全部指标/图件、预测/生成/状态及Checkpoint、失败中断恢复、已废止版本。保留原始实验身份、数据划分、种子与来源；按SHA去重但保留来源映射。原始数据、封存测试、秘密、未确认许可、受限混合观测及签发件遵守原权限；合法大型资产LFS/授权存储，不能提交登记原因与取用方式；不要盲目上传或读取封存载荷。只迁移，不重新训练/预测/计算测试指标。
4. 建立00_governance/HISTORICAL_ASSET_INVENTORY.csv、HISTORICAL_EVIDENCE_INDEX.csv、LOCAL_TO_REPOSITORY_PATH_MAPPING.csv、MIGRATION_MANIFEST.csv、UNRESOLVED_EVIDENCE_REGISTER.md、CURRENT_RUN_STATUS.md、WP_GITHUB_INIT_COMPLETION_REPORT.md。逐条登记原路径/仓库路径/阶段/协议/split/seed/run/size/SHA256/evidence/migration status/notes。实际核实运行授权、进程、任务完成数、最新Epoch/Checkpoint、失败、结果和测试访问，不能以准备状态冒充完成。缺文件如实报告，不重做实验补档。
5. 私仓首次提交并验证远端HEAD、路径、清单与LFS上传事实；建立初始化日志、HANDOFF工程事实、研究状态和CHANGELOG。将实际URL、Owner、repo、main、Commit、文件与LFS数量、清单路径、缺口、当前运行状态、ChatGPT优先读取路径返回研究者。核查目标ChatGPT连接器需研究者授权，不声称代为授予。
6. ChatGPT随后补充独立科研历史和研究决策；下一次任务先同步其最新HEAD，读AGENTS/HANDOFF/万能接续和历史专题，提交同步日志。按ACCEPTANCE_MATRIX核对共同制度，不缩减条款。所有后续任务每轮都归档，包括文字、所有新建文件、源码、结果、图件、失败、恢复、HANDOFF；实际提交后返回Commit及仓库路径。写前同步，禁止强推；冲突先合并有效事实。
7. 实验准备必须包含独立绘图脚本、输出合同及合成测试；完成必须有真实结果图、对照与FIGURE_MANIFEST。旧图保持原路径，缺图待授权用已有合法结果补绘，不因迁移重训。
本次只建立与迁移仓库、核查真实工程状态、落实管理制度。禁止启动未经批准训练、修改冻结协议或测试权限。完成后返回真实回执，不仅返回本机ZIP。
