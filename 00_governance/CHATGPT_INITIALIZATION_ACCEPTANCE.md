# 母版18项验收｜ChatGPT初始化暂存版
真实远端尚不存在可核验目标，**不得宣称18/18通过**。状态按母版PASS/FAIL/PENDING/N/A；本阶段全部远端条款PENDING，列出已完成子证据。母版规则固定commit及路径见SOURCE_ADAPTATION_REGISTER。
|ID|验收项|状态|子证据/后续验收|
|---|---|---|---|
|G01|独立Private、main、真实URL、读写权限|PENDING|待Codex提供URL/HEAD并核权限|
|G02|项目身份无母版科研污染|PENDING|本地PROJECT_BINDINGS及历史H01–08，待目标核验|
|G03|根AGENTS/HANDOFF/STATUS/README/CHANGELOG/接续|PENDING|本地科研正文已备，Codex实例化全模板|
|G04|逐轮归档规则完整|PENDING|已读母版并接受全部规则，待核目标文件及首次实际提交|
|G05|工作包完整提交、输入commit明确|PENDING|目标未就绪；初始化母版已有真实commit；本地新增文件待提交|
|G06|工程/脚本/测试/结果/图件全迁移或登记|PENDING|Codex本地清单|
|G07|历史全过程、否定结果、决策、证据等级|PENDING|本地8专题、源索引、决策及明确缺口；待远端原件补证/提交|
|G08|迁移路径/SHA/源索引/未决与远端核验|PENDING|本地附件清单、成员索引、已读文件SHA，待迁移映射|
|G09|实际运行/授权分离、无新训练或解封|PENDING|本轮ChatGPT无新运行；Codex核本机实际状态|
|G10|绘图脚本/图件Manifest及全域全seed|PENDING|母版规则已读，待Codex图件索引及实际缺口|
|G11|main实验归属+12_figures集中索引|PENDING|待真实路径|
|G12|LFS/合法存储或本机登记、敏感不上传|PENDING|不盲上传附件包，待Codex权限与LFS实体确认|
|G13|历史不可变/核HEAD/非强推|PENDING|无远端写入，待首次提交后核验|
|G14|万能接续A/B真实URL、最新HEAD与规则|PENDING|本地A/B待绑定URL|
|G15|ChatGPT首次提交及Codex同步回执|PENDING|尚无目标仓、无Commit|
|G16|每轮回执及未提交/授权状态|PENDING|本地逐轮日志含本轮真实未提交状态，待实际Commit|
|G17|制度来源及适配差异、目标自包含|PENDING|来源文件清单、适配登记，待目标完整模板核对|
|G18|原工程未破坏、无归档重训|PENDING|ChatGPT无本机运行/修改，待Codex回执|

完成标准：适用条款均有真实证据且无阻断项。未完成不是降低制度要求；仅初始化尚未结束。

## 本轮实际远端验收（输入 b15eea4003fcef9dca3794ec17a62f4be691077d）
|ID|状态|证据/边界|
|---|---|---|
|G01|PASS|Private/main/pull/push，写入以回读为准|
|G02|PASS|绑定与H01–08无母版事实污染|
|G03|PASS|根入口完整|
|G04|PASS|AGENTS及四制度blob一致，日志|
|G05|PASS|本次科研正文/同步任务提交；旧ZIP元数据待补|
|G06|PASS|迁移或登记；非逐实体内容验收|
|G07|PASS|八专题及决策，证据等级与缺口保留|
|G08|PENDING|46/51匹配，5原件及暂存成员索引待补|
|G09|PASS|0/10实况，治理不新增授权|
|G10|PENDING|历史来源及完整图件准备缺口|
|G11|PASS|main、4条历史图路径|
|G12|PASS|Codex LFS与受限登记回执，非独立下载|
|G13|PASS|非强推，实际回读为准|
|G14|PASS|真实URL与A/B入口|
|G15|PENDING|首次科研提交与Codex同步需双端闭环|
|G16|PASS|日志、输入、输出回执及缺项|
|G17|PASS|18/18快照、8/8实例blob一致，5项目化|
|G18|PASS|工程保留回执，本轮不运行|


## 暂存元数据补交（同轮后继提交）
原暂存ZIP的两个待补文件已原字节恢复：`00_governance/CHATGPT_ARCHIVE_MEMBER_INDEX.csv`（1366成员，221253字节，SHA256 `2b1ff745463d362ac62d7c2485096b66fd99b88dcd9ee10dd34e23acf9024f9c`）及 `99_archive/chatgpt-init-20261125/ORIGINAL_SHA256_MANIFEST.txt`（2910字节，SHA256 `82a8db5fa0060362f7cf80ba28429aca3e12625e0733bf9dfcaaf907571ad0b1`）。两份Git blob与本机原字节计算完全一致。原清单只认证暂存原件，不认证更新后的远端正文。此前待补两文件的记录保留为过程证据，现已关闭；G08仍有5项原始证据精确映射待确认，G10图件与G15双端同步待完成。同步任务读取同目录 `METADATA_CLOSURE.md`，无需研究者另传暂存ZIP或重复补传这两个文件。未新增实验授权；Final Test SEALED。
