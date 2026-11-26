# 2026-11-26 | ChatGPT | WP15-B真实PDF外传决策与本机诊断工作包

- Task ID: `WP15B-V12-PDF-TRANSFER-DECISION-20261126`
- Input main HEAD: `4dd10bd71732e88c6dd77a04353fffe4d91f4118`
- Repository: `havvvv-li/RAFT-Chifeng-H96-Forecasting`
- Decision: REAL_PDF_UPLOAD_NOT_APPROVED / LOCAL_ONLY_DIAGNOSTIC_PROPOSED
- Work package: `06_workpackages/wp15b_v12/WP15B_V12_CURVE_DIAGNOSTIC_LOCAL_ONLY_V1.0/START_HERE.md`
- Execution status: PREPARED_NOT_AUTHORIZED

## 1. 研究者问题

研究者询问是否批准Codex把10份真实Cold-Val预测PDF提交GitHub，再由当前ChatGPT审阅分析。

## 2. 实际制度与证据核验

本轮核验main HEAD `4dd10bd71732e88c6dd77a04353fffe4d91f4118`，读取：
- `10_experiments/WP15-B/V1.2/SPLIT_V3.1/2026-11-26_FORMAL/RESTRICTED_ASSET_ACCESS_REGISTER.csv`；
- `06_workpackages/wp15b_v12/WP15B_V12_RESULTS_ARCHIVE_20261126/DATA_ACCESS_AND_ARCHIVE_POLICY.md`；
- `12_figures/wp15b_v12/REAL_RESULTS_20261126/README.md`；
- `00_governance/SCIENTIFIC_FIGURE_POLICY_V1.0.md`；
- 已提交的 `WP15B-V12-CURVE-DIAGNOSTIC-PLAN.md`。

正式访问登记中真实图件的 `transfer_permission=none`，原因是可能包含真实观测/预测序列；数据访问政策明确禁止上传含观测/预测的真实PDF/PNG、截图、逐点数组、NPZ和Checkpoint。私人仓库不构成权限豁免。图件README明确真实PDF为REAL_RESTRICTED_LOCAL并保留本机。科研绘图政策要求尊重既有外传规则。

此外，当前GitHub连接器的fetch_file/fetch仅提供UTF-8文本读取，二进制PDF不可直接由该连接器作为视觉内容读取。因此即使上传GitHub，也不能据此保证当前对话能直接看图。不得把PDF转成PNG、截图或其他形式规避限制。

结论：**不支持当前直接上传10份真实PDF至GitHub，也不支持上传到当前对话。** 本轮不修改访问登记，不推定研究者已取得数据源/单位/项目管理方外传许可。

## 3. 推荐替代方案

支持 Codex 在研究者本机对10份真实PDF进行只读视觉诊断。原PDF、页面渲染、缩略图、接触表、逐页详细观察及任何含真实曲线的派生物全部留在本机。只把经逐文件脱敏审计的跨日期/Seed/目标聚合文字报告、审计回执和合法代码提交GitHub；当前ChatGPT审阅该报告与已归档合法聚合指标。当前ChatGPT不声称直接看过原PDF。

准确10份figure_id为E0–E4 × Seed42/3407，每份均为C checkpoint、Cold-Val、raw、all。详见工作包。Codex必须通过LOCAL_ACCESS.json、FIGURE_MANIFEST、FIGURE_SHA256_AUDIT和访问登记解析/核对路径及SHA，不得猜路径或换图。

## 4. 任务授权状态

本轮仅形成并提交工作包，状态为 `PREPARED_NOT_AUTHORIZED`。研究者尚未明确批准Codex执行本机只读诊断，因此不得启动实际PDF读取/渲染/分析。无训练、推理、Test读取或预测授权；Final Test继续SEALED。

## 5. 变更

新增：
- `06_workpackages/wp15b_v12/WP15B_V12_CURVE_DIAGNOSTIC_LOCAL_ONLY_V1.0/START_HERE.md`
- `06_workpackages/wp15b_v12/WP15B_V12_CURVE_DIAGNOSTIC_LOCAL_ONLY_V1.0/CODEX_TASK.md`
- `06_workpackages/wp15b_v12/WP15B_V12_CURVE_DIAGNOSTIC_LOCAL_ONLY_V1.0/SANITIZED_REPORT_TEMPLATE.md`
- 本逐轮科研日志

更新：
- HANDOFF
- RESEARCH_STATUS
- CURRENT_RUN_STATUS
- CHANGELOG

未上传PDF/PNG/截图/NPZ/Checkpoint；未更改访问登记、数据划分、协议、模型、结果、权限或实验授权。
