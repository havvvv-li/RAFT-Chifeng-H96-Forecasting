# WP15-B V1.2 结果归档数据访问规则 V1.0（SUPERSEDED）
# WP15-B V1.2 结果归档数据访问规则
- Private仓库不等于任意原始数据/逐点结果自动获准外传。
- 不上传DEVELOPMENT_PREDICTIONS.npz、含逐点真值/预测的数组、模型Checkpoint、COLD_CURVES.svg、含观测/预测的真实PDF/PNG、原始气象/功率、Test资产或敏感日志。
- 可提交的仅限经逐文件检查确认不含受限载荷的身份/哈希回执、训练日志、聚合评价指标、选模/配对/机制统计、合法代码、事实报告、图件Manifest/Receipt/哈希索引。
- 真实图按已冻结OUTPUT_CONTRACT生成后留本机；提交本机路径映射、大小、SHA256、受限原因。E1未保存的轨迹保持PENDING_FIELD_NOT_SAVED。
- 不得将受限文件先提交后删除；不得用LFS规避权限；不得访问Final Test。
- 如发现本机已有数据外传许可，必须先记录许可来源/范围，不能由Codex推定。


本文件为历史版本。自2026-11-27起，当前规则以同目录`DATA_ACCESS_AND_ARCHIVE_POLICY.md` V1.1及`00_governance/RESEARCH_DATA_ARCHIVE_AND_CHATGPT_REVIEW_POLICY_V1.0.md`为准。