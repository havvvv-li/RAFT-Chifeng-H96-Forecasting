$p = 'D:\ProgramData\anaconda\envs\pytorch'
$env:PATH = "$p;$p\Library\bin;$p\Scripts;$env:PATH"
& "$p\python.exe" -B 'D:\codex code\RAFT_CHIFENG_H96_LOCAL_R1A_20261123\WP14_FIT_V10_20261124\V1_1\V1_1_1\V1_1_2\runner.py' --researcher-launch WP14-FIT-V112-B012-S0-S2
exit $LASTEXITCODE
