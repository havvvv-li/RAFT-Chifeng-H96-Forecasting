# WP2 冻结划分与标签证据

| 分区 | V1.4.1 时间 | 本轮证据 |
|---|---|---|
| Train | 01-01—09-20，263 日 | native 输入格、来源哈希及分区通过 |
| Ordinary Val | 09-21—11-27，68 日 | native 输入格、来源哈希及分区通过 |
| Cold-Val | 11-28—11-30，3 日，一个连续事件 | 源于协议及既有身份文档中的历史记录，索引为合同生成 |
| Final Test | 12-01—12-31，31 日 | SEALED，协议声明 |

审阅过的 WP0 记录 ECF_DATA_ROOT/results/ecf_b2_formal_20261106/VERSION_PAIRED_DAILY_LABELS.csv 和 ECF_DATA_ROOT/12_CHIFENG_COLDWAVE_DEFINITION_SENSITIVITY_20261111/DAILY_CROSS_LABELS.csv 为候选。标签文件可能覆盖全年度，本轮只使用 WP0 目录记录。待后续提供开发期切片的来源哈希与未知状态契约后绑定正式评价输入。src/evaluation.py 已测试标签双口径事后分层、空组和未知组，核心模型、记忆库和损失均无标签入口。

