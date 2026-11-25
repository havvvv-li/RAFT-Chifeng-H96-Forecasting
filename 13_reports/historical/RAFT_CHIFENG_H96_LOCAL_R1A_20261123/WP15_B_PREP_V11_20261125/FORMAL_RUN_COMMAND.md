# 唯一正式运行命令

研究者审阅后在普通 Windows PowerShell 手动复制执行。工程准备阶段没有运行这条命令。

```powershell
$wp15bPy = 'D:\ProgramData\anaconda\envs\pytorch'; $env:PATH = "$wp15bPy;$wp15bPy\Library\bin;$wp15bPy\Scripts;$env:PATH"; & "$wp15bPy\python.exe" -B 'D:\codex code\RAFT_CHIFENG_H96_LOCAL_R1A_20261123\WP15_B_PREP_V11_20261125\campaign.py' --researcher-launch-wp15b-v11
```

输出为本 WP15-B 目录下 manual_runs_v11。收到中断时，同一命令核验已完成 Fit 并继续未完成 Fit 的最近已提交 Epoch。本轮内发生的更新在恢复时从上次提交状态整轮重放。存在临时写入残留或 SHA256 差异时，批次停止并保留证据。保留目录，先核对 LAST 与事务文件。脚本只调度固定 12 项，不自动进行 Final Test 或 Cold-Test 评价。
