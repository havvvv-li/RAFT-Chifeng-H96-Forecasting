# 唯一正式命令

研究者审阅后在普通 Windows PowerShell 手动启动。以前的 V1.1 命令停用。

```powershell
$pyV31 = 'D:\ProgramData\anaconda\envs\pytorch'; $env:PATH = "$pyV31;$pyV31\Library\bin;$pyV31\Scripts;$env:PATH"; & "$pyV31\python.exe" -B 'D:\codex code\RAFT_CHIFENG_H96_LOCAL_R1A_20261123\WP15_B_PREP_V12_SPLIT_V31_20261125\campaign.py' --researcher-launch-wp15b-v12-v31
```
 
中断后用同一命令恢复。已完成 Fit 按哈希核验后跳过。最近已提交 Epoch 之后的未完成更新作为整轮从提交状态重放。遇到残留事务或身份冲突时停止并保留现状。
