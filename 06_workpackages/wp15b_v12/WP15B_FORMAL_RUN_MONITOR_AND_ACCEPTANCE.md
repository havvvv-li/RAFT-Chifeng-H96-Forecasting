# WP15-B V1.2 正式运行监控与验收
读取最新HEAD、AGENTS、HANDOFF、STATUS、05_decisions/2026-11-26_WP15B_V12_FORMAL_RUN_AUTHORIZATION.md及冻结协议/双Seed补充/注册表/发行绑定/选择合同。仅支持研究者手动运行后的只读检查、恢复与合法结果归档；不改训练程序、不自动训练。
## 唯一入口
```powershell
$pyV31 = 'D:\ProgramData\anaconda\envs\pytorch'
$env:PATH = "$pyV31;$pyV31\Library\bin;$pyV31\Scripts;$env:PATH"
& "$pyV31\python.exe" -B 'D:\codex code\RAFT_CHIFENG_H96_LOCAL_R1A_20261123\WP15_B_PREP_V12_SPLIT_V31_20261125\campaign.py' --researcher-launch-wp15b-v12-v31
```
原运行工程输出 manual_runs_v12_v31_seed42_3407。非Git归档目录运行。接电、防休眠、无重复进程、磁盘空间充足；Runner核冻结身份、CUDA、独占锁。E0先两Seed，E1–E4依注册表串行。
## 按需监控
首个epoch后/E0两项完成/异常/全部完成时可请Codex只读检查，不需逐epoch人工审批或依据中途结果改参/早停。记录时间、PID/命令行、实际设备、Fit ID、已提交epoch与Fit数、最近loss/LR/V/C nMSE及耗时、GPU利用率/显存/温度（可取得时）、按实际速度估算剩余时间。控制台每epoch打印Fit ID和epoch；LAST含已提交epoch状态；EPOCH_LOG.json在Fit结束后才必需。仅读已提交文件，不干扰活跃事务。5.32小时外推、8.15小时保守预算不是硬时限。异常CUDA、非有限值、身份冲突、残留事务、越界访问须报告并保留现场；原进程退出后研究者用同一命令恢复，最近未提交epoch整体重放，完成Fit核哈希跳过；不删除LAST/临时文件。重放的实际更新另记，不混同201400计划更新。无后台监控承诺。
## 完整验收
10唯一Fit ID，200提交epoch，每轮1007计划更新，每Fit20140，合计201400（重放另计）。10 COMPLETE.json核identity/release/候选同Seed E0回执与7个输出SHA：LAST.pt、V.pt、C.pt、EPOCH_LOG.json、DEVELOPMENT_PREDICTIONS.npz、VALIDATION_METRICS.json、COLD_CURVES.svg。逐轮连续、有限loss/LR/V/C；V/C最早严格最低raw nMSE复算；两槽、三域7/5/2、三投影raw/nonnegative/night_projected、日期/真值/尺度/掩码同Seed核对。重算七天12项1.05保护、两Seed均通过与五日Cold双Seed平均排名、E0回退；核 SELECTION.json、MECHANISM_EVIDENCE.json、PAIRED_METRICS.json、PAIRED_SUMMARY.json。未完成/失败如实登记。
## 科研结果与图件
三目标逐日/全域 MAE/RMSE/MSE/R²/nMSE、WAPE/MAPE有效计数、去均值误差/相关、Ramp、幅度比、峰谷、PV白天/过渡，投影分列；C五日主、V辅助、Aux单列；同Seed E0差、两Seed均值及样本SD，不挑Seed。E1去均值MSE、E2 Ramp（PV白天）、E3负荷日幅度偏离1、E4固定日前raw nMSE。排名与机制证据分开，E0允许胜出；五日非五独立事件，不能宣称长期Ordinary或Test泛化。
10项完整后按08_configs/wp15b_v12_figures/OUTPUT_CONTRACT.md运行现有07_src/wp15b_v12_figures/render.py，输出到Git和冻结运行工程外独立新目录，180个forecast_dynamics记录及收敛/机制/已有分支日志。E1独立分支轨迹未保存、WP9脚本/L720精确槽缺失、R1-A逐epoch Loss缺失如实登记；不重训或新推理补图。G10真实图验收与历史缺项分开。
## GitHub提交
实际提交获准的运行/失败/恢复/完成回执、合法汇总指标、选择/配对/机制证据、图件索引与SHA、日志和HANDOFF；含真值/逐点预测、混合图、受限权重或原始数据留本机，路径/哈希/权限登记，不盲上传JSON/NPZ。返回Input/Output Commit、分支、实际路径、完成数/时长、未提交项、Final Test SEALED。无新拟合或解封授权。运行结果由ChatGPT审阅后再决定后续路线。
