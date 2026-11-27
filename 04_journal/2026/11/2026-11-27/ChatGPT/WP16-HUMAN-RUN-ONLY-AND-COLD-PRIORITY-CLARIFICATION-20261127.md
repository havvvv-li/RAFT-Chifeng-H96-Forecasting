# 2026-11-27 | ChatGPT | WP16人工运行权限纠正与寒潮目标定位审阅

- 仓库：`havvvv-li/RAFT-Chifeng-H96-Forecasting`
- 本轮起始HEAD：`0b578313a53784fb25ce20fe05541fa0d3859a72`
- 本轮性质：科研授权纠正、WP16研究目标辨析、Codex任务书修订；未启动Codex工程或任何实验。

## 1. 研究者明确纠正

研究者明确指出WP16正式实验由本人运行，Codex只负责工程准备及交付正式运行命令。即使全部工程门禁通过，Codex也不得启动正式Fit、训练、正式推理、Val/Cold-Val评价或Checkpoint选择。此前“工程门禁通过后Codex自动运行6 Fit”的授权解释不再有效。

本轮已形成当前有效决策文件：
`05_decisions/2026-11-27_WP16_ENGINEERING_ONLY_HUMAN_RUN_CLARIFICATION.md`

该决策覆盖此前所有相反执行文字，但不改变6 Fit候选矩阵、模型设计或科学协议。Codex需交付正式PowerShell命令、dry-run/preflight、恢复、状态查询和安全停止命令；正式命令只可写入回执，不得由Codex调用。

## 2. WP16研究目标辨析

经复读WP16 START_HERE/CODEX_TASK/PROTOCOL及WP15-B V1.2/V3.1协议，当前WP16应定位为：

**全天气Train训练、寒潮Cold-Val优先选择的风光荷目标专属动态预测模型。**

Train为2022-01-01至12-10共344天，冻结标签台账有12个ECF阳性日、328个阴性日、4个未知日；所有合法Train窗口用于拟合，不进行寒潮样本加权或寒潮子集专门训练。输入包括历史功率/天气、未来Oracle天气和日历，没有显式ECF/GB事件标签、寒潮严重度或寒潮阶段状态编码。

因此寒潮天气通过Train中的真实气象/功率窗口进入学习，模型具有天气条件输入，但不是显式寒潮过程感知模型。

Cold-Val为2022-12-13至17五个连续日。七日Val为12-13至19，其中五个Cold-Val日、两个12-18/19 Aux日；Aux不能被称为广泛正常天气验证。Cold-Val五天属于同一连续留出时段，不是五个独立寒潮事件。WP16可以评价目标专属动态机制在Cold-Val时段的表现，但不能仅凭它声称跨独立寒潮事件泛化或广泛正常天气非劣化。

本轮科研审阅文件：
`11_reviews/2026-11-27_CHATGPT_WP16_COLD_PRIORITY_SCOPE_REVIEW.md`

建议保留WP16现有三个目标专属动态模块，不临时混入寒潮权重或低温过程编码；待WP16正式结果由研究者运行并审阅后，另立寒潮感知预测阶段。

## 3. 工作包修订

已更新：
- `06_workpackages/wp16_target_specific_modules/WP16-TSM-V0.1-20261127/START_HERE.md`
- `06_workpackages/wp16_target_specific_modules/WP16-TSM-V0.1-20261127/CODEX_TASK.md`
- `06_workpackages/wp16_target_specific_modules/WP16-TSM-V0.1-20261127/PROTOCOL_V0.1.md`
- `06_workpackages/wp16_target_specific_modules/WP16-TSM-V0.1-20261127/CODEX_EXECUTION_ADDENDUM_20261127.md`

所有文件已明确Codex工程准备Only、正式运行由研究者手动执行。真实Train前向仅允许有限只读接口冒烟，不得保存正式预测/计算指标；禁止Val/Cold-Val正式推理和Test访问。合成数据允许反向与optimizer step。

## 4. 实验状态与限制

本轮未启动Codex、未运行Fit/训练/正式预测/推理/指标评价，未访问Final Test。Codex本机Runner状态仍未核验，不对其作无Runner判断。Final Test持续SEALED。

## 5. 下一步

Codex按更新后的工作包一次性完成三模块正式运行前工程准备，提交工程/协议门禁回执和用户手动运行命令。研究者审阅后自行启动正式Fit。Codex后续负责结果审计、绘图、归档和科研状态更新。


## 6. 远端归档核验

本轮状态更新与工作包修订已逐文件回读。完成上述归档后的main HEAD为`ffbef9ec40936a266d20c245c8c0189d5c1fd9f2`。关键提交：
- 决策：`9a8737d40770380393a7aa76ca62f63f0ee44808`
- 寒潮目标定位审阅：`dcd41f61878f42474e3403f5e966a5143adb681c`
- WP16 START_HERE：`86a6495f395f917d7152caf5bfff16d9402a993d`
- WP16 CODEX_TASK：`51c314a0267a818c1188813cf0ca0687fd38b387`
- WP16 PROTOCOL：`c12ae5a2bf46ba32b8ed3b4641bde1237fe351f8`
- WP16执行补充：`95898dcc1e52a62962f6794591449aac2f7d56dc`
- 本轮日志初次提交：`d6e2f7b5390f8d60bf7d5b446d6ab56524f89047`
- HANDOFF：`e2aaef47fa13b20142fec713ebbbf1ebd9ecd135`
- RESEARCH_STATUS：`bffb577c8a26033db2d39e9283e946e0913adf1a`
- PROJECT_BINDINGS：`73d48a3e08b1500f2dd25bd85ae52792d57594ff`
- CURRENT_RUN_STATUS：`437f7aa245cb2ea76d1dce0611d681016f16c9ad`
- CHANGELOG：`ffbef9ec40936a266d20c245c8c0189d5c1fd9f2`

上述HEAD时点，WP16正式Fit/训练/正式推理/Val-Cold-Val评价均未启动，Final Test未访问并继续SEALED。
