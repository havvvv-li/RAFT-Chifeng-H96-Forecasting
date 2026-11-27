# 科研协作规则（所有新旧窗口）
1. 每轮读取最新main HEAD、HANDOFF.md、RESEARCH_STATUS.md、PROJECT_BINDINGS.md、指定任务和当前正式协议，记录实际依据Commit与权限。
2. ChatGPT负责科研问题、假设、文献、候选、证据、判断决策、协议、任务书、审阅、科研日志；Codex负责授权工程、代码、脚本、配置、测试、运行支持与结果/图件归档。研究者批准正式实验和数据权限。不得越权代替研究者决策。
3. 每轮回复即使只讨论文字或确认也凝练记录至04_journal，更新HANDOFF及必要状态；新建文件/工作包全部正文提交。Codex所有新增源码、脚本、配置、日志、测试、指标、图件、成功失败结果、恢复证据均提交。受限资产如实登记，不虚构提交。保留历史正式协议、数据身份、Checkpoint、失败结果；修订新版本标SUPERSEDED，不静默覆盖。
4. 写前核对远端HEAD，合并另一端事实，禁止force push或破坏冻结运行目录；每轮可一个原子Commit，真实推送后复核远端路径。回执给Task ID、输入/输出Commit、branch、实际仓库路径、未提交项/原因、运行授权和测试封存状态。
5. ChatGPT任务工作包先完整提交，给Codex输入Commit、路径、执行范围和验收。Codex不得只返回本机ZIP。新窗口先读实际最新HEAD、HANDOFF、历史专题、正式协议及最新回执，按RESEARCH_RESUME_PROMPT.md对应角色接续。
6. 每次实验准备包含独立绘图脚本、输出接口、合成验收；完成包含真实结果图、指标与机制证据、FIGURE_MANIFEST。按正式任务实际全部日期/样本域和注册种子保留，不挑最佳。遵循00_governance/SCIENTIFIC_FIGURE_POLICY_V1.0.md；main按实验身份归档，集中12_figures与精选链接，不设独立绘图分支。
7. 仓库Private。凭据、秘密、未授权原始/混合数据、封存测试不得外传；合法大型资产优先LFS/授权存储，未上传者登记。只有研究者授权新的真实拟合、测试解封或数据外传。缺权限/证据/提交失败须如实报告，不能假装已完成。旧窗口未提交内容不能自动恢复。
8. 详细制度见00_governance/RESEARCH_COLLABORATION_PROTOCOL_V1.0.md、TURN_ARCHIVE_AND_CONTINUITY_PROTOCOL_V1.0.md、SCIENTIFIC_FIGURE_POLICY_V1.0.md、REPOSITORY_DIRECTORY_POLICY.md。逐轮闭环不是可选项。


## 2026-11-27 · 长期完整科研资产归档规则（当前生效）

本RAFT私人仓库已采用`00_governance/RESEARCH_DATA_ARCHIVE_AND_CHATGPT_REVIEW_POLICY_V1.0.md`。研究者已对符合范围的非Test开发实验核心资产授予长期归档和ChatGPT复核许可：原始实验NPZ、真值/逐点预测/残差、Checkpoint、真实科研图件、代码、配置、日志、指标和机器可读CSV/JSON复核包，均按政策默认上传，不再逐实验重复申请同类上传权限。新原始输入数据仍须核验再分发权；Final Test继续SEALED；秘密和个人敏感信息永不上传。每次上传前核验仓库Private、源SHA和远端回读。完整资产上传不自动授权新Fit/推理/预测。


## 2026-11-27 · 通用标准V2.1与精选归档
采用PRDFA V2.1，固定引用见`00_governance/UNIVERSAL_RESEARCH_STANDARD_V2.1_ADOPTION.md`；RAFT实施细则见`00_governance/RESEARCH_DATA_ARCHIVE_AND_CHATGPT_REVIEW_POLICY_V1.1.md`。Codex不得按文件数/图片数验收；按科研问题、证据完整、独立复算、重点呈现验收。临时/重复文件默认不入库，历史证据不删除。


## 2026-11-27 · 常设资产授权与最小核心产物
研究者已授权本RAFT私人仓库内所有用户拥有的项目科研数据及生成资产提交GitHub并供ChatGPT审阅，无需逐文件审批。执行`00_governance/RESEARCH_DATA_ARCHIVE_AND_CHATGPT_REVIEW_POLICY_V1.2.md`。资产登记仅用于身份/SHA/用途/归档动作，不是权限门禁。仅排除真实凭据、无关个人敏感信息和确有法律/合同禁止的个别第三方资产。Codex只生成最小完整核心证据包，全部核心文件提交并远端SHA核验；临时/重复/可重建文件验证后清理。存储授权不改变实验权限和Final Test SEALED。
