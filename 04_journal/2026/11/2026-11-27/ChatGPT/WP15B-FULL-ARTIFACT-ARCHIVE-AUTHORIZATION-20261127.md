# 2026-11-27 | ChatGPT | WP15-B完整实验资产归档授权V1.1

研究者明确提出并授权：将当前私人RAFT仓库中的原始NPZ、真实值/逐点预测数组及未来每轮实验的完整核心证据上传GitHub，供ChatGPT当前及未来审阅、复算和复核；不再逐实验重复申请同类开发资产上传权限。

核验仓库`havvvv-li/RAFT-Chifeng-H96-Forecasting`的GitHub元数据，当前visibility=private。检查正式资产访问登记共276项：50项formal_run（含10个完整DEVELOPMENT_PREDICTIONS.npz、30个Checkpoint、10个COLD_CURVES.svg），196项真实科研图件，30项已授权PNG。原先50项formal_run均为none，186项real_figures为none；本轮将其改为明确允许的私人GitHub完整归档授权。该批资产约55.2MB新增（50项formal_run+186项此前受限real_figures），均需Codex本机逐文件SHA核验后原字节上传。

创建长期政策`00_governance/RESEARCH_DATA_ARCHIVE_AND_CHATGPT_REVIEW_POLICY_V1.0.md`：本RAFT仓库未来所有非Test开发实验默认完整归档原始NPZ、真值/预测/残差点数组、模型Checkpoint、真实图件、代码、配置、日志、指标、SHA和ChatGPT可读CSV/JSON复核包，不再逐实验申请同类上传许可。当前WP15-B V1.2正式资产按新决策V1.1授权。旧V1.0政策、决策和工作包保留为历史版本，不静默改写。

重要边界：完整NPZ允许整体上传，但本轮定量诊断仍只计算C/Cold-Val指定成员；上传许可不等于读取其他开发域的本轮分析许可。原始输入数据仍须符合第三方/学校/合作方再分发权；Final Test继续SEALED，解封前不上传/读取；秘密和个人敏感信息永不上传。仓库每次上传前检查Private。二进制NPZ/PT不自动成为ChatGPT Python可加载文件，因此Codex必须提供无损CSV/JSON点值复核接口。

本轮只更新归档/上传权限和工作包；没有执行Codex、没有读取本机NPZ、没有新增Fit/推理/预测/Test访问。Final Test SEALED。
