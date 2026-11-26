# WP15-B V1.2 结果归档数据访问规则 V1.1

本文件取代V1.0。当前生效的长期归档规则为`00_governance/RESEARCH_DATA_ARCHIVE_AND_CHATGPT_REVIEW_POLICY_V1.0.md`。

- 研究者已授权将本WP15-B正式资产访问登记中全部非Test开发资产完整上传本私人GitHub，并供ChatGPT复核。
- 包括完整DEVELOPMENT_PREDICTIONS.npz、逐点真值/预测/残差、Checkpoint、COLD_CURVES.svg、真实PDF/PNG及对应代码/配置/日志/指标。
- 本轮明确覆盖50项formal_run、196项real_figures、30项已授权PNG，共276项登记资产；具体逐文件身份以更新后的RESTRICTED_ASSET_ACCESS_REGISTER.csv为准。
- NPZ完整文件可整体上传，但本轮Cold-Val诊断的计算范围仍仅限C/Cold-Val/dates/day/night/truth/raw成员。
- Codex必须先核验仓库Private、源文件字节数/SHA256，再原字节上传，远端逐文件回读校验。不可静默覆盖或先上传后删除。
- ChatGPT可读取文本CSV/JSON/Markdown。NPZ/PT二进制文件须同时提供机器可读CSV/JSON复核导出和读取脚本。
- 未获再分发权的原始天气/功率源数据、Final Test封存资产、秘密和个人敏感信息仍不得上传。
- Final Test继续SEALED；完整开发资产上传不授权任何新Fit、推理或预测。
