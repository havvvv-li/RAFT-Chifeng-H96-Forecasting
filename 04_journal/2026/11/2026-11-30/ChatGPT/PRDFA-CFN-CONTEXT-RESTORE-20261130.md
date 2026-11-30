# PRDFA-CfN / RAFT-Chifeng-H96 新窗口接续核验
日期：2026-11-30（北京时间）
Task ID：PRDFA-CFN-CONTEXT-RESTORE-20261130
仓库：`havvvv-li/RAFT-Chifeng-H96-Forecasting`
分支：`main`
Input main HEAD：`9044e1b74c87c1b2dd5d0f75730388506cadef3c`

## 1. 本轮核验范围
已读取AGENTS.md、HANDOFF.md、RESEARCH_STATUS.md、RESEARCH_RESUME_PROMPT.md、PROJECT_BINDINGS.md、00_governance/CURRENT_RUN_STATUS.md、TURN_ARCHIVE_AND_CONTINUITY_PROTOCOL_V1.0.md、SCIENTIFIC_FIGURE_POLICY_V1.0.md，以及WP17-R1 V1.0.1入口、协议、两个任务书、Codex执行提示、授权JSON、输出/验收合同、图件合同、方法修订、RAFT重入门、授权决策和WP17正式结果审阅。依据为远端main，不把本机或其他窗口的未提交状态视为远端事实。

## 2. 仓库与HEAD
仓库Private，默认分支main，当前连接账户具备Admin/Push权限。输入HEAD为`9044e1b74c87c1b2dd5d0f75730388506cadef3c`，最新提交主题为“Update research handoff with WP17-R1 execution authorization”（2026-11-29 14:51:21 UTC）。本轮写入前再次核对该HEAD，未发现更新提交。

## 3. 当前正式研究状态
当前仓库活动入口：
`06_workpackages/wp17_cold_process_aware/WP17-R1-V1.0.1-20261129/START_HERE.md`

WP17-CPA V1.0六项正式Fit已完成（120 Epoch、120,840次更新），无模型晋级，E0仍为正式基准。Cold-Val原始nMSE双Seed均值：
- E0：0.108872874
- D：0.113188946（较E0高约3.96%）
- D+S：0.140908489（较E0高约29.42%）
- W：0.112565104（较E0高约3.39%）

只有W-Seed3407通过全部12项保护并改善C Cold-Val；单Seed结果不足以支持稳定晋级。D对PV有局部收益但伴随其他目标退化；D+S整体退化，尤其2022-12-14 Load日均水平偏差。Load局部Ramp/谷值恢复仍是重要短板。现有证据不支持预测困难与低温严重度呈简单单调关系，也不支持“寒潮导致负荷变化”的因果结论。

WP17六Fit、E0预测/Checkpoint/机制数组、Split V3.1、Release及历史结果保持冻结；不重训、不组合、不晋级。

## 4. WP17-R1 V1.0.1方法与执行状态
V1.0.1独立工作包已完成并获得研究者正式P0–P3执行授权。远端状态：
`EXECUTION_AUTHORIZED / CODEX_READY_TO_RUN / NOT_STARTED / NO_NEW_FIT / FINAL_TEST_SEALED`

授权之后的远端提交历史中没有Codex执行回执或P0–P3结果提交。因此只能确认“已授权、远端尚无执行结果”；不能推断Codex本机当前是否运行，须由Codex启动时核验。

P0：重验开发NPZ、D+S Seed42/3407 C/V Checkpoint、六Fit与E0资产、冻结源码及27项绝对路径依赖、环境和工作区。
P1：固定Checkpoint C/V预测复现；外部Hook严格关闭Q/FiLM路径及6小时块错位；Train-only历史轨迹Probe；Attention真实滞后；风光荷响应误差分解及12月14日Load根因证据链。
P2：Train-only D0–D6、D7-WP17、D7-WP14检索支持审计；TRAIN_AVAILABLE/HISTORY_DISJOINT候选池；先锁定Top-K再做Val Value评价；随机和Key-Value错配负对照。
P3：独立复算、真实科研图件、报告、RAFT重入判断及完整归档。

V1.0.1冻结修订：
1. Probe使用32,304个唯一Train时间点，输入T*、S_t、Z_t、S_t+Z_t；目标为过去6h/24h/48h/72h的24项温度轨迹描述量；5折连续时间阻断、384槽embargo、fold内标准化、Ridge alpha=1.0。核心增量比较S_t+Z_t相对S_t，不以S_t预测S_t自身。
2. D7-WP17为480×8对齐状态序列，使用固定Train尺度和等通道/等时间槽距离；D7-WP14为历史20维温度摘要。两者分别与D6比较，不同时叠加。
3. 检索库Train-only，32209个stride=1候选窗口、7个Val Query，K={1,5,10,20}。Query未来真实功率不得进入检索；必须先生成RETRIEVAL_QUERY_LOCK及SHA并通过未来真值扰动防泄漏测试，之后才可由独立评价入口读取Val未来真值。
4. 真实前向仅eval/inference_mode；Ridge Probe读出器拟合是已授权诊断，不是正式Fit，不更新ColdEncoder或Checkpoint。

## 5. 权限与硬边界
现有授权允许Codex按P0→P1→P2→P3执行，无需再次询问：
- WP17正式新Fit=0；神经网络训练=0；
- backward=0；Optimizer更新=0；模型参数更新=0；
- Checkpoint重选=0；模型组合=0；
- Final Test载荷读取=0，2022-12-20至12-31持续SEALED；
- Val未来真实功率只允许在Top-K锁定和防泄漏测试通过后进入独立Value评价函数。
本轮没有启动任何计算或实验，也没有访问Test。

## 6. 科研绘图
图件合同预注册R1-F01至R1-F12，覆盖Probe、状态轨迹、严格路径干预、误差分解、12月14日Load、Attention滞后、状态—误差关系、候选时间线、Value一致性、检索-only价值、Load下降响应支持和RAFT重入证据。Codex须交付绘图脚本、真实输出、FIGURE_MANIFEST；未运行图件标记PENDING，合成图标记SYNTHETIC。

## 7. 项目映射待核对
用户本轮将研究称为“PRDFA-CfN极端低温风光荷H96”，并明确指定本仓库为唯一正式档案。但本仓库当前PROJECT_BINDINGS、HANDOFF和活动工作包标识为RAFT-Chifeng-H96 / WP17-CPA / WP17-R1；最近提交消息检索未发现“CPADS”或“PRDFA”命中，当前活动覆盖层也没有CPADS V2.2.1/V2.2.2执行记录。

跨窗口上下文中曾出现CPADS V2.2.1/V2.2.2讨论/结果摘要，但本轮未能在本仓库核验对应路径、Commit或Codex回执。因此不将其自动并入本仓库正式事实，不把其他窗口/其他仓库进度当作本仓库已提交记录。后续须明确PRDFA-CfN与本仓库WP17-R1的对应关系；若CPADS内容应归入本仓库，须以真实路径/Commit补齐，不猜测迁移。

## 8. 下一步
不重复设计或重签已有任务。最合理下一步是由Codex直接读取：
`06_workpackages/wp17_cold_process_aware/WP17-R1-V1.0.1-20261129/CODEX_EXECUTION_PROMPT.md`
并按现有授权在真实Windows工作区一次性执行P0→P1→P2→P3。执行启动时重新核验最新main HEAD、工作区、27项依赖、活动进程和锁；按预注册门禁阻断失败分支，继续其他独立合法分支。完成后提交真实计算证据、图件、回执和状态更新。不得再次询问已明确授权，不得启动新Fit或访问Final Test。

## 9. 本轮完成情况
已完成：仓库读取、HEAD核验、研究上下文恢复、活动任务/权限边界审阅、本轮接续日志和状态归档。
未完成：WP17-R1 P0–P3真实执行（Codex待执行）；本机实时进程状态核验；PRDFA-CfN与WP17-R1/CPADS工作包的映射确认。
本轮未执行模型前向、Probe、检索、训练、参数更新、预测或Test访问。


## 2026-11-30 · V1.0.1 authorization metadata consistency note
The current V1.0.1 package has a stale pre-authorization status string in the headers of `RESEARCH_DIAGNOSTIC_PROTOCOL_V1.0.1.md`, `CHECKPOINT_DIAGNOSTIC_TASKBOOK_V1.0.1.md`, and `TRAIN_ONLY_RETRIEVAL_SUPPORT_TASKBOOK_V1.0.1.md` (they still display `EXECUTION_NOT_AUTHORIZED`). This is superseded by the later explicit researcher authorization recorded in `EXECUTION_AUTHORIZATION_V1.0.1.json` (`AUTHORIZED_BY_RESEARCHER`, `codex_execution=AUTHORIZED`), `05_decisions/2026-11-29_WP17_R1_V1.0.1_EXECUTION_AUTHORIZATION.md`, the latest `HANDOFF.md`, and `START_HERE.md`. The effective state is P0–P3 EXECUTION_AUTHORIZED; Codex must follow the authorization JSON and unified execution prompt, must not ask again for the same authorization, and must not rewrite the frozen protocol/taskbooks merely to change their historical header labels. This note records the inconsistency; it does not change any experimental boundary.
