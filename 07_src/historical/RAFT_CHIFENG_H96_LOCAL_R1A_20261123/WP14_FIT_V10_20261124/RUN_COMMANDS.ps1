# Candidate manual command. The current release refuses it before opening data.
# Use only after a revised release resolves the D4-MS Ordinary PV Ramp finding.
$p = 'D:\ProgramData\anaconda\envs\pytorch'
$env:PATH = "$p;$p\Library\bin;$p\Scripts;$env:PATH"
& "$p\python.exe" -B 'D:\codex code\RAFT_CHIFENG_H96_LOCAL_R1A_20261123\WP14_FIT_V10_20261124\runner.py' --researcher-launch WP14-FIT-B012-S0-S2
exit $LASTEXITCODE
