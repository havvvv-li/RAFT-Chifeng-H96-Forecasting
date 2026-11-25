# RAFT 赤峰 H96 WP0 工作区盘点

盘点日期为 2026-11-22（香港时间）。本目录是独立的工程准备工作目录。当前停在 WP0，暂停证据见 PROTOCOL_CONFLICTS.md。

- 工作区为 D:/codex code。根目录存在 .git 目录，但 Git 未识别为有效仓库。根目录未发现 AGENTS.md。
- 已有参考仓库为 D:/codex code/ECF_GITHUB_REPOSITORY/repository。分支为 research/chifeng-esdf-active，HEAD 为 a5bc078551d3041224495399a7e43be1ff1b66ea（2026-11-08 10:22:13 +08:00）。常规 Git status --short --branch 仅显示分支。历史运行目录含忽略资产，状态输出不覆盖忽略文件。
- 已定位 Pilot 的 src/h96_pilot.py、src/h96_train.py、数据身份文档和协议。历史 Pilot 的输入有气象特征及可选前日功率，不能据此替代本项目的功率历史接口。POPT 另有源码、配置、运行日志和验收工件。
- 既有权重示例为 CHIFENG_H96_CA_D1_FORMAL_CHATGPT_REVIEW/D1-T-S3407/checkpoint.pt。此次只核对文件存在和大小，未反序列化权重。
- 在工作区按文件名搜索未定位 RAFT.py、RAFT 论文标题文件或该版本的既有 RAFT 工程。下载目录命中若干版本的任务工作包，本次仅使用用户指定 V1.4。
- 已阅读指定 ZIP 的全部 10 个成员并复算其清单中的 9 个 SHA256，全部匹配。原 ZIP SHA256 为 109ceec320987f9bf1c0c218b4c6c4d58fb1bf8d36074054f91f9e8ecafc29b4。
- 待核验输入包括官方 RAFT 论文全文及补充材料、上游源码和固定 Commit/License、与冻结划分一致的开发数据适配契约、标签正式来源身份与可用的 PyTorch 运行环境。盘点发现了候选开发数据和标签资产，资产身份及连续时间轴仍待确认。
- 冻结分区按协议登记为 Train（01-01 至 09-20，263 日）、Ordinary Val（09-21 至 11-27，68 日）、Cold-Val（11-28 至 11-30，3 日、单一连续事件）及 Final Test（12-01 至 12-31，31 日，封存）。
- Final Test 状态来自所附协议。未打开或哈希真实数据、真实标签、历史评估结果以及 Final Test 资产。未修改既有预测器、数据划分、标签或 Git 引用。
