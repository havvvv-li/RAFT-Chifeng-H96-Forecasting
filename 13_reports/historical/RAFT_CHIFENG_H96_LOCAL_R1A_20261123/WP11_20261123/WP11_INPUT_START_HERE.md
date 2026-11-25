# RAFT赤峰H96 WP11 V1.0 工作包

**主题：** 训练样本构造修订与训练配置优化  
**依据：** RAFT赤峰H96 V1.4.1系列协议、WP8/WP8.1/WP8.2、R1-A、WP9、WP10  
**当前状态：** `ENGINEERING PREPARATION ONLY`  
**正式拟合：** `NO-GO`  
**Final Test：** `SEALED`

## 本次正式决定

1. 恢复原版RAFT监督训练Query的步长1滑动窗口构造。
2. 检索记忆库Key-Value候选仍为步长1；恢复后训练Query索引与候选索引必须一一对应。
3. 严格复现官方训练检索重叠屏蔽，不改成另一种“因果检索”。
4. Ordinary Val、Cold-Val仍保持每日23:45起报、每个目标日一个H96 Query。
5. WP11先完成数据索引、掩码、时间合法性、资源与耗时验收；本包不授权任何真实拟合。

## 文件导航

- `01_WP11_PROTOCOL_V1.0.md`：研究协议与样本定义
- `02_CODEX_TASKBOOK_WP11_PREPARATION_V1.0.md`：Codex工程准备任务书
- `03_WP11_CANDIDATE_CONFIGS.yaml`：拟议拟合配置，尚未授权
- `04_EXPECTED_WINDOW_COUNTS.csv`：预期窗口数和Batch数
- `05_PREPARATION_ACCEPTANCE_CHECKLIST.csv`：验收清单
- `06_CODEX_EXECUTION_PROMPT.txt`：可直接发送给当前Codex窗口的指令
- `07_CHANGELOG_AND_DECISION_LOG.md`：与R1-A的差异及风险记录
- `SHA256_MANIFEST.txt`：工作包文件哈希

## 执行要求

把本工作包交给**当前正在使用的Codex工作窗口**，在现有RAFT工程目录继续执行。不要新建Codex窗口、不要新建研究分支、不要覆盖R1-A。完成WP11-P0至P8后，提交工程审计包，由研究者审阅后另行签发正式拟合许可。
