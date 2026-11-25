# LOCAL_RESEARCH_R1A 运行与恢复

以 ZAOLI/fudih 在普通非提权 Windows PowerShell 运行。固定 Python 为 D:/ProgramData/anaconda/envs/pytorch/python.exe。无需切换账号、签名、Grant 或 ACL 部署。请从已验收的独立本地发行目录执行。

## 唯一正式训练命令

~~~powershell
& 'D:\codex code\RAFT_CHIFENG_H96_LOCAL_R1A_20261123\deploy\Run-LocalResearchR1A.ps1'
~~~

脚本先核对实际 Windows 用户和 SID，再核对 LOCAL_R1A_APPROVAL.json 的科研范围、冻结 SHA256、精确 48 项、两份固定开发资产及冻结时间格。数据核验完成后才准备输出。入口没有接收其他阶段、Fit 子集、其他数据路径或输出目录的参数。Phys 与标签在每次批调用仅读取固定开发快照，48 项共用同一快照。

## 运行结果与中断

结果固定为 D:/codex code/RAFT_CHIFENG_H96_LOCAL_R1A_RUNS。该目录独立于代码和既有训练记录。

- 各任务以 Fit ID 原子创建目录，记录批准清单 SHA256、执行账号、SID、UTC 时间和产物哈希。每项有 O、C、Final 检查点及三槽 × 两域的交叉报告。
- 中断后用同一条正式命令。仅当回执身份、冻结绑定和全部结果 SHA256 复核匹配时跳过 complete 任务。reserved、failed、无回执及损坏任务会停止，保留证据。由研究者审阅决定处置，不自动覆盖或重训。
- 批次 JSONL、任务回执和 48 项后的 O/C 长度选择审计位于该目录；批次日志汇总放在 _campaign_logs 下。精确同分按原规则标记待审阅。
- 批处理仅派发 R1-A。R1-B、R2、负对照和 Final Test 保持关闭。Codex 未运行正式拟合。

原签名发行仍在 D:/codex code/RAFT_CHIFENG_H96_WP8_2_R1A_RELEASE_20261123.zip。本地副本的共用层仅拆出原拟合和循环函数供两入口调用；签名模块与签名脚本字节保持，原签名发行及其指纹未改动。若需要签名模式，使用原 WP8.2 发行。

