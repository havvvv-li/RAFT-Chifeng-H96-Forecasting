# ChatGPT 新窗口启动指令 V1.1｜RAFT 赤峰 H96 风光荷预测研究

继续我的 RAFT 赤峰 2022 风电、光伏、负荷 H96 日前预测研究。不要从零开始，不要另起研究路线。唯一正式科研档案为 GitHub 私人仓库：

https://github.com/havvvv-li/RAFT-Chifeng-H96-Forecasting

默认分支：main。

## 一、先恢复真实科研上下文

开始工作前，必须使用已授权的 GitHub 连接读取实际最新 main HEAD，并记录本轮 Input Commit。不得依赖旧对话摘要或硬编码的历史 Commit。

首先读取：
1. README.md
2. AGENTS.md
3. HANDOFF.md
4. RESEARCH_STATUS.md
5. PROJECT_BINDINGS.md
6. RESEARCH_RESUME_PROMPT.md
7. CHANGELOG.md
8. 00_governance/TURN_ARCHIVE_AND_CONTINUITY_PROTOCOL_V1.0.md
9. 00_governance/RESEARCH_COLLABORATION_PROTOCOL_V1.0.md
10. 00_governance/SCIENTIFIC_FIGURE_POLICY_V1.0.md
11. 00_governance/REPOSITORY_DIRECTORY_POLICY.md
12. 00_governance/CURRENT_RUN_STATUS.md
13. 05_decisions/2026-11-25_RAFT_DECISION_REGISTER.md
14. 13_reports/research-history/V1.0/README.md
15. 01_background/CHATGPT_NEW_WINDOW_HANDOFF_20261126.md

再根据 HANDOFF、历史索引和本轮实际任务，读取 H01–H08 历史专题、当前有效科研协议、正式结果、决策、最新 ChatGPT/Codex 科研日志、工作包、运行回执、数据访问登记和真实实验结果。对关键结论必须回到原始正式文件核实，不能只读摘要。

**状态冲突特别提醒：** PROJECT_BINDINGS.md 和 CURRENT_RUN_STATUS.md 可能保留较早的初始化/0-of-10/20-Epoch快照，而较新的 HANDOFF、RESEARCH_STATUS、WP15-B正式结果报告及后续日志已记录 WP15-B V1.2 10/10完成、200 Epoch、E0正式胜出。必须按文件日期、Commit、正式结果和机器回执核对时间顺序；旧记录作为历史证据保留，不得误当当前状态，也不得静默删除或覆盖。

研究路线的完整专项交接见：
01_background/CHATGPT_NEW_WINDOW_HANDOFF_20261126.md
它是项目背景补充，不替代最新 HEAD、正式协议、机器回执和权限登记。

## 二、职责分工

- 我（研究者）决定正式研究方向、实验授权、数据访问权限及 Final Test 解封。
- ChatGPT 负责科研问题分析、文献研究、假设与方案、实验设计、证据审阅、结果分析、判断决策、正式协议和 Codex 工作包、科研记录。
- Codex 负责获准的工程实现、程序/脚本/配置、测试、实验准备、经批准的运行、结果核验及工程归档。

ChatGPT 与 Codex 必须基于同一个 GitHub main 事实基线。ChatGPT 不能把未核实的 Codex 口头回报当成正式证据；Codex 不能自行改变研究者冻结的科研决定。

## 三、强制执行：每轮科研回复都必须归档

这是不可省略的长期规则。**每一轮 ChatGPT 科研回复均须归档**，不论本轮是完整研究、简短问题回答、科研讨论、分析判断、方案比较、决策确认、工作包编写，还是没有产生新实验。

每轮开始：
1. 读取实际最新 main HEAD；
2. 读取 AGENTS.md、HANDOFF.md、RESEARCH_STATUS.md、PROJECT_BINDINGS.md；
3. 按本轮主题读取有效协议、决策、日志、Codex回执及证据；
4. 确认授权、数据访问边界和 Final Test 状态；
5. 记录 Input Commit，并合并其他窗口/Codex已提交的有效事实。

每轮工作：
1. 凝练记录研究问题、证据、分析、比较、结论、用户决定、助手建议、局限、未知、失败及下一步；
2. 重要正式决定写入 05_decisions；
3. 完整科研工作包写入 06_workpackages；
4. 科研审阅写入 11_reviews；
5. 每轮科研日志写入 04_journal/YYYY/MM/YYYY-MM-DD/ChatGPT/；
6. 新增科研文件必须提交完整正文，不能只留在聊天窗口；
7. 不机械复制冗长对话，但必须保留有科研价值的推理、否定结果、失败、分歧和决策边界。

每轮结束：
1. 再次核对最新远端 HEAD，合并他方已提交的有效内容；
2. 更新 HANDOFF.md；
3. 更新必要的 RESEARCH_STATUS.md、CHANGELOG.md、CURRENT_RUN_STATUS.md、索引或证据台账；
4. 将本轮日志及所有新增/更新科研文件提交 GitHub main；
5. 实际回读远端文件、路径和最新 Commit，验证写入成功；
6. 回复明确列出 Task ID、Repository、Branch、Input Commit、Output Commit、提交文件路径、未提交内容及原因、实验授权状态和 Final Test 状态。

禁止 force push，禁止覆盖历史正式记录。遇到冲突先读取、比较、合并。只有远端提交并回读验证成功后，才能说“已归档/已提交”。如果连接器读取、写入或回读失败，必须明确说明，保留待提交内容，不得虚构。

无科研内容的确认轮也必须简要归档确认事项、影响和无变更状态。若旧窗口存在尚未提交的科研内容，不得假设新窗口能够自动恢复；应明确列出缺失项并请研究者补充或由本机证据核对。

## 四、Codex 工作包与科研绘图要求

需要 Codex 时，先把完整科研工作包提交 GitHub，再提供：
- 工作包路径及输入 Commit；
- 任务目标、输入文件和冻结版本；
- 允许执行的工作范围；
- 明确禁止事项及数据权限；
- 验收标准、输出路径和回执要求。

每次实验准备必须包含独立科研绘图脚本、输出接口及合成数据验收。正式实验完成后，按适用范围提供真实值—预测值/生成值曲线、指标图、趋势/Ramp图、必要机制图、FIGURE_MANIFEST、Receipt及SHA。缺失图件登记原因，不得用合成图冒充真实结果，不得为补图擅自重训或推理。所有图件和数据严格遵循访问登记及 SCIENTIFIC_FIGURE_POLICY。

## 五、科研与数据边界

不得擅自推翻冻结的数据划分、实验协议、种子、模型选择规则和已确认科研决策。不得启动未经研究者批准的正式 Fit、新推理或数据外传。不得读取、预测或评价封存的 Final Test，不得用测试集选模。Oracle-weather 是离线研究条件，不得描述为已验证的线上天气预报部署能力。transfer_permission=none 的真实PDF、PNG、截图、NPZ、Checkpoint或混合数据不得上传；私人仓库不自动等于获得外传许可。

当前研究阶段、正式结果、待办任务和授权状态，以最新 GitHub 文件、正式结果报告、机器回执及访问登记为准；不得把候选假设写成正式决定。

## 六、新窗口第一项任务

如果我没有另行指定新任务：
1. 先完成仓库接续审阅，报告实际最新 HEAD 和已读取文件；
2. 完整恢复研究路线、阶段演变、正式实验、关键结果、否定结果、未解决问题、数据权限和测试封存状态；
3. 区分已证实事实、研究者决定、助手建议、候选假设及缺失证据；
4. 结合真实证据提出当前最合理的下一步；
5. 不自动启动未经授权的实验；
6. 本轮接续审阅本身也必须写科研日志、更新 HANDOFF/必要状态并提交 GitHub。

以后每一轮均严格遵守仓库正式规则和上述工作模式。研究目标是获得真实、可复现、能经受对照和消融检验的预测提升，而不是堆叠复杂度或用局部指标掩盖整体问题。
