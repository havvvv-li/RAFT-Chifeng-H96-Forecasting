# 目录与身份管理
沿用母版目录：
00_governance 管协议、映射、索引、访问事实；01_background 放题录、交接、背景；02_data 放获准数据元信息与Manifest；03_protocols 放历史和生效科研协议；04_journal 放按年月/日期/角色/任务编号凝练逐轮记录；05_decisions 放明确选择；06_workpackages 放完整工作包成员；07_src 放实现；08_configs 放配置和身份；09_tests 放测试；10_experiments 放运行回执、日志、指标、合法结果；11_reviews 放审阅；12_figures 放合法图件和清单；13_reports 放历史专题、综合报告与论文素材；99_archive 保存旧版本、来源和本机获取说明。
根文件 README.md、AGENTS.md、HANDOFF.md、RESEARCH_STATUS.md、CHANGELOG.md、PROJECT_BINDINGS.md、RESEARCH_RESUME_PROMPT.md、.gitignore。目录索引有实际内容，不制造空档案。命名含研究阶段、版本、日期、实验/种子身份；正式原件不可静默覆盖，修订另版本，旧版SUPERSEDED。相同字节可去重但保留来源映射。
历史迁移建立 HISTORICAL_ASSET_INVENTORY.csv、HISTORICAL_EVIDENCE_INDEX.csv、LOCAL_TO_REPOSITORY_PATH_MAPPING.csv、MIGRATION_MANIFEST.csv、UNRESOLVED_EVIDENCE_REGISTER.md、CURRENT_RUN_STATUS.md、WP_GITHUB_INIT_COMPLETION_REPORT.md；记录路径/类型/阶段/协议/split/seed/run/size/SHA256/evidence/status/原因。路径移动只用于归档，不保证原脚本脱离冻结环境能运行。合法大型资产优先LFS/授权存储，未上传者登记身份及取用方式；原始数据、签发件、许可未确认的第三方原件按既有权限留本机，秘密和封存载荷不得提交。GitHub main为唯一正式档案，图件按实验身份，精选用链接。


## 2026-11-27 · 批次优先与文件减量
按PRDFA V2.1和RAFT本地政策V1.1执行G/R/E/F/T分级；优先批次级RUN_MANIFEST、METRICS_LONG、ARTIFACT_MANIFEST和FIGURE_MANIFEST。缓存、重复导出、调试图默认不入库；完整数值保留于合并CSV/NPZ，精选图件集中展示。历史资产不删除，未上传项记录LOCAL_ONLY路径、SHA、用途和重建方式。
