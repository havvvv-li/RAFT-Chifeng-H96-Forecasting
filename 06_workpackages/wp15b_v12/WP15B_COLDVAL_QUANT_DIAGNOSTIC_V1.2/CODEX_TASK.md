# Codex任务书：WP15-B V1.2精选归档与Cold-Val定量诊断

仓库`havvvv-li/RAFT-Chifeng-H96-Forecasting` main。工作包基础HEAD `4f0ea23e41dfa89a37dd44cffb94890e9aa97fbe`；执行前重新读取最新main。读取RAFT AGENTS/HANDOFF/RESEARCH_STATUS/PROJECT_BINDINGS/CURRENT_RUN_STATUS、PRDFA V2.1固定源、RAFT本地政策V1.1、V1.2决策、V3.1/V1.2/双Seed协议、正式结果、V1.1 METRIC_SPEC、访问登记、FIGURE_MANIFEST、SHA审计和视觉审阅报告。V1.2取代V1.1的276项全量上传规则。

## 1. 资产核验与选择
- 10个完整DEVELOPMENT_PREDICTIONS.npz必须按字节上传，核验bytes/SHA；生成一份NPZ_MEMBER_MANIFEST列全成员/shape/dtype/压缩大小。
- 30个V.pt/C.pt/LAST.pt：核验代码、选模、正式V/C槽输出和恢复用途。V/C若分别用于正式V/C结果或复算必须保留；LAST仅在唯一最终epoch/恢复/审计价值成立时保留；三者均有独立用途则全部保留。未选中者本机保留并登记SHA/size/用途/理由。
- 10个COLD_CURVES.svg：检查与已上传PDF/PNG及脚本重复性；可重建且无独立用途则不上传。
- 审计196份真实PDF。FIGURE_MANIFEST有198条，其中2条PENDING_FIELD_NOT_SAVED不是实际文件。类别：180 forecast_dynamics、10 convergence、2 E1_level_dynamic_logs、2 E1_branch_trajectories（缺失）、4 mechanism。既有10份C/Cold-Val/raw PDF及30 PNG只核验远端路径/size/SHA/解码，不重复上传；其余186 PDF默认LOCAL_ONLY，只有不可重建且不可替代的少量图件才精选。不得伪造缺失轨迹。
- 不删除本机原件或Git历史。所有LOCAL_ONLY资产登记路径、size、SHA、原因、重建入口、复现等级。

## 2. Cold-Val读取白名单
只读10个NPZ的C/Cold-Val/dates、day、night、truth、raw。禁止批量加载其他键，不读Train/Context/V/Val/C/Val/Val-Aux/Test。不能隔离Cold-Val就停止。只读分析，不训练、不拟合、不推理、不新预测。

## 3. 统一输出
指标定义复用V1.1 METRIC_SPEC，不改口径；先合成测试。
- 一份COLDVAL_POINTWISE_ALL_FITS.csv：14,400行（10 Fit×5日×96点×3目标），含Fit/Arm/Seed/date/slot/time/target/truth/raw_prediction/residual/day_mask/night_mask。
- 一份COLDVAL_DIAGNOSTIC_METRICS_LONG.csv：合并整体/逐日/pooled/macro/Bias/CenteredRMSE/振幅/相位/Lead/Ramp/tail/PV分段/同Seed配对指标。
- 一份RUN_MANIFEST（10 Fit一行）、NPZ_MEMBER_MANIFEST、ARTIFACT_MANIFEST、FIGURE_CURATION_MANIFEST（198条）、RESULTS_SUMMARY、AUDIT_RECEIPT、SHA256清单。
- 生成5类组合图：Lead热图、误差分解、振幅/相位、Ramp尾部、逐日误差。复用既有10 PDF+30 PNG，不重复生成曲线图。
- 不生成10份同构CSV、7份指标CSV、每Seed/日期/目标/Lead独立图或多格式重复副本。

## 4. 禁止与验收
不训练/拟合/推理/新预测；不改V3.1/V1.2、10 Fit、Seed42/3407、200 Epoch、E0/NO_ENHANCEMENT；不访问Final Test；不上传无再分发权第三方输入、秘密或个人敏感信息。写前核对最新HEAD，非强推提交，更新HANDOFF/状态/CHANGELOG/逐轮日志，提交后远端逐文件回读核SHA。
回执报告10 NPZ上传、Checkpoint选择理由、SVG处理、196 PDF审计统计、10 PDF+30 PNG核验、CSV行数/字段/SHA、指标表、5图SHA、LOCAL_ONLY清单、合成测试、Fit/推理/预测/Test访问均0、输入/输出Commit和未完成项。


---

## V1.2.1强制执行补充

V1.2.1补充优先于本任务书任何逐文件审批、186 PDF默认LOCAL_ONLY或因权限而不提交Checkpoint/SVG的表述。执行前必须阅读同目录`ARCHIVE_EXECUTION_ADDENDUM_V1.2.1.md`。研究者已对全部用户拥有的RAFT项目科研资产授予私人GitHub提交和ChatGPT审阅常设授权；资产登记只用于审计和归档决策，不是权限门禁。必须只生成最小完整核心产物、提交所有核心文件、远端SHA核验，并在安全条件满足后清理重复/临时/可重建文件。Final Test科学封存和不新增Fit/推理/预测边界不变。
