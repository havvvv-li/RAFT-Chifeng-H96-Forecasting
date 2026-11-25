$p = 'D:\ProgramData\anaconda\envs\pytorch'
$env:PATH = "$p;$p\Library\bin;$p\Scripts;$env:PATH"
& "$p\python.exe" -B 'D:\codex code\RAFT_CHIFENG_H96_LOCAL_R1A_20261123\WP14_FIT_V10_20261124\V1_1\runner.py' --researcher-launch WP14-FIT-V11-B012-S0-S2
exit $LASTEXITCODE
