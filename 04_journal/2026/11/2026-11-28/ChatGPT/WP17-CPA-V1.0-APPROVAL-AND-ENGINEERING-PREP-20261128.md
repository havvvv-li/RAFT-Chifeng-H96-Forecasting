# 2026-11-28 ChatGPT｜WP17-CPA V1.0研究者批准、协议深化与Codex工程任务书

输入main HEAD：74f4fa6e17ae3a7aafd62dbc74db79038fc08872  
状态：DESIGN_APPROVED / P0_P1_ENGINEERING_PREP_AUTHORIZED / FORMAL_FIT_NOT_STARTED / HUMAN_RUN_REQUIRED / FINAL_TEST_SEALED

## 研究者决定
研究者批准完整研究主线“多尺度极端低温过程表征＋连续严重度感知学习＋低温过程条件化的多尺度动态协同预测”，RAFT保留为后续低温知识检索增强方向。批准第一阶段D、D+S、W各Seed42/3407共6个新增Fit，E0复用WP15-B V1.2正式结果。批准Codex进行P0只读审计和P1工程准备；正式Fit由研究者本人手动启动。

## 本轮仓库核验
读取最新main HEAD、AGENTS、HANDOFF、RESEARCH_STATUS、RESEARCH_RESUME_PROMPT、PROJECT_BINDINGS、CURRENT_RUN_STATUS、逐轮归档/绘图规范、V3.1、WP15-B V1.2、双Seed addendum、正式E0结果、B0源码与V0.3工作包。确认Train=33024、Context=192、Val=672、Train windows=32209、L720/H96、15分钟、Oracle-weather、20 Epoch、Batch32、20140更新/Fit；E0两个Seed正式结果可复用。Cold-Val为12-13至17连续5天，Val-Aux为12-18/19两天，Final Test SEALED。

## 研究设计深化
将V0.3深化为V1.0工程准备候选：
- 内容一：I/C24/C48/R24/R72/D/U/T*八维状态；15分钟全局时间索引计算，避免stride1任意相位窗口错误reshape；480状态槽（历史384＋未来96），另用历史288槽warmup；三分支因果TCN输出Z[B,96,12]。
- 内容二：正值Train P90尺度构造连续严重度Ssev=max(fI,fC24,fC48,fR72)，alpha=2；按32209×96实际训练窗口出现次数归一化，W只改变point normalized MSE。
- 内容三：D保留B0历史时间轴，patch4/16/96共233 Tokens，未来96 Query逐时刻cross-attention；D+S额外包含共享状态编码、条件Query、目标专属FiLM；W不增加网络。
- 六Fit严格为D/D+S/W双Seed，E0复用；第二阶段D+S+W不提前运行。

## 新增工作包
- RESEARCH_EXPERIMENT_PROTOCOL_V1.0_CANDIDATE.md
- FIT_REGISTRY_V1.0.csv
- P0_READONLY_AUDIT_TASKBOOK_V1.0.md
- P1_ENGINEERING_TASKBOOK_V1.0.md
- MECHANISM_EVIDENCE_AND_FIGURE_CONTRACT_V1.0.md
- RAFT_REENTRY_NOTE.md
- START_HERE.md

## 授权和边界
P0只读审计与P1工程准备已获批准。Codex不得真实模型forward/backward、Optimizer.step、预测、Checkpoint选择或正式Fit；P1只允许合成forward/backward及100–200步合成benchmark。P1通过后交付唯一人工PowerShell命令，由研究者启动6 Fit。不得读取Test载荷，Final Test持续SEALED。若P0/P1发现冲突必须阻断，不得简化/替代机制。

## 本轮执行状态
本轮仅读取GitHub文本/代码与提交新协议工作包；未执行P0本机数据审计、Codex工程、真实模型前向/反向、Fit或Test访问。Codex工作区连接未能通过本轮workspace_info核验，因此不声称Codex已启动或工程已完成。


## P0任务书执行锚点澄清
修正P0任务书中设计依据Commit与Codex实际执行InputCommit的区别：74f4fa6e为研究设计依据；Codex执行时必须读取当时最新main HEAD。本任务书签发时HEAD为22ae89e9，修订后的最新HEAD为93a7f026。不得要求执行时HEAD等于设计依据Commit；须确认实际HEAD包含当前V1.0工作包和治理覆盖层。


## Codex一键执行提示
新增CODEX_EXECUTION_PROMPT.md，供研究者一次性提交Codex执行P0只读审计与P0 PASS后的P1工程准备。明确六Fit矩阵、完整机制不可简化、真实模型forward/backward/正式Fit/Test访问禁止，P1通过后由研究者手动启动。
