# WP11-RUN V1.1 交付

WP11-RUN ENGINEERING READY / REAL DATA DRY-RUN PASS / MANUAL LAUNCH COMMAND DELIVERED / ZERO FORMAL FITS STARTED / FINAL TEST SEALED

本交付应在当前 RAFT 工程目录使用。保留冻结的 WP11 原 ZIP、已展开 WP11 资产、WP8.2 源码和开发资产。现有依赖路径及 SHA256 见 EXTERNAL_RUNTIME_DEPENDENCIES.csv。审计包不附开发数据。
入口模式 MANUAL_LAUNCH_REQUIRED。白名单为 LR=0.0001 的四模式 × 三 seed，串行 12 项，每项 10 Epoch、7,640 次更新。
用正常 PowerShell 执行下列整块命令。直接调用指定 Python，无需改 PowerShell 脚本策略或激活 Conda。

~~~powershell
$p = 'D:\ProgramData\anaconda\envs\pytorch'
$env:PATH = "$p;$p\Library\bin;$p\Scripts;$env:PATH"
& "$p\python.exe" -B 'D:\codex code\RAFT_CHIFENG_H96_LOCAL_R1A_20261123\WP11_RUN_20261123\run_first12.py' --batch WP11-LR1E4-FIRST12
~~~

输出在本目录 fits 及批次日志。保留每项回执、O/C/Final、逐步/逐轮日志和双域交叉评价。可再次执行同一命令检查已有回执并跳过完整 Fit；当前 Fit 已异常或中断则保留证据并停止，恢复粒度为完整 Fit，不能自动重训或覆盖。
正式 Fit、P4 结果和验证预测待研究者运行后生成。批次完成即停止。
