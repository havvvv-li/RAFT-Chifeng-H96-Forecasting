# 2026-11-26 | ChatGPT | WP15B-REVIEW-ARCHIVE-CORRECTION

- Repository: `havvvv-li/RAFT-Chifeng-H96-Forecasting`
- Branch: `main`
- Input main HEAD: `2617e1d183379931bef993053dcf44d159c413b0`
- Task ID: `CHATGPT-WP15B-REVIEW-ARCHIVE-CORRECTION-20261126`
- Scope: 补记前一轮科研审阅建议的遗漏，纠正图件外传建议，并确认逐轮GitHub归档制度继续有效。

## 1. 研究者反馈与制度复核

研究者指出，前一轮ChatGPT回复仅提供了Codex指令，没有看到对应科研日志、HANDOFF、研究状态及GitHub提交，询问是否遗忘“每轮工作及回复都进行科研记录和GitHub提交”的强制原则。

重新读取并核对：
- `AGENTS.md` 第3、4、8条；
- `00_governance/TURN_ARCHIVE_AND_CONTINUITY_PROTOCOL_V1.0.md` 第1、3节；
- `00_governance/RESEARCH_COLLABORATION_PROTOCOL_V1.0.md`。

制度明确要求：每轮（包括简短讨论、文字回答和确认）均凝练记录至 `04_journal`，更新 `HANDOFF.md` 及必要状态/索引；核对最新HEAD，提交并回读远端；不得把未提交内容称为已归档。

## 2. 对前一轮回复的纠正

前一轮ChatGPT建议Codex将10份Cold-Val真实预测诊断PDF及其PNG预览上传GitHub。该建议未充分遵循仓库中的资产访问边界，现明确撤回。

根据：
- `10_experiments/WP15-B/V1.2/SPLIT_V3.1/2026-11-26_FORMAL/RESTRICTED_ASSET_ACCESS_REGISTER.csv`；
- `12_figures/wp15b_v12/REAL_RESULTS_20261126/README.md`；

真实PDF标记为 `REAL_RESTRICTED_LOCAL`，可能包含真实观测与逐点预测；访问清单中真实图件的 `transfer_permission=none`。预测NPZ、Checkpoint及相关混合资产同样没有外传许可。因此：
- 不得将真实PDF上传GitHub；
- 不得转换为PNG、截图或其他格式规避禁止外传；
- 不得上传预测NPZ、Checkpoint或其他权限为none的资产；
- 仅可提交访问政策明确允许的非敏感汇总、索引、哈希和审计元数据；
- 后续如需审阅真实曲线，必须先核实存在被允许的访问/分享路径，不能由ChatGPT自行假定。

此前建议中的“10份PDF+PNG上传包”不再有效，不能作为Codex执行指令。

## 3. 当前科研事实基线

本轮依据输入HEAD中的正式结果报告及图件索引：
- WP15-B V1.2 / SPLIT V3.1：10/10 Fit完成，200 Epoch，201,400次已提交更新；
- 独立复算正式选择：`E0 / NO_ENHANCEMENT`；
- 真实图件：本机196份PDF、1753页；180/180预测诊断图验收；E1独立分支轨迹两项未保存，保持已登记缺项；
- 真实图件和逐点预测资产保留本机，未获外传许可；
- Final Test继续SEALED；
- 本轮没有新增训练、推理、测试读取、测试预测或测试指标；
- 本轮没有改变WP15-B冻结协议、模型选择结果或实验授权。

## 4. 本轮结论与后续动作

1. 研究者关于逐轮归档原则的提醒成立；该原则仍然强制有效。
2. 前一轮未提交的科研记录由本轮补记，不能声称前一轮当时已经完成归档。
3. 纠正真实图件上传建议；遵守 `transfer_permission=none`。
4. 后续每轮继续执行：读取最新main HEAD和相关制度/证据 → 科研判断 → 写逐轮日志 → 更新HANDOFF和必要状态 → 原子提交 → 回读核验 → 向研究者报告真实Commit。
5. 本轮无新科研决策、无新增Fit授权、无Test访问授权。

Final Test: `SEALED`.
