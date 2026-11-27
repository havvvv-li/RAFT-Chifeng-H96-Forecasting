# WP15-B V1.2.1执行补充：常设资产授权与最小产物合同

本补充优先于V1.2原任务书中任何逐文件审批、186 PDF默认LOCAL_ONLY、Checkpoint/SVG因权限而不提交的表述。V1.2科学任务、指标口径、10个Fit、Seed、E0选择和Final Test封存状态不改变。

## A. 资产权限
研究者已对RAFT私人仓库中的项目科研资产作出常设授权：所有用户拥有的项目数据及生成资产均可提交GitHub并供ChatGPT审阅，不需要逐文件批准。当前276项登记全部在授权范围内。RESTRICTED_ASSET_ACCESS_REGISTER.csv只作为资产身份、用途、SHA和归档动作清单，不再是权限阻断门禁。仅凭据/密钥、无关个人敏感信息和确有法律/合同禁止的个别第三方资产除外；单项隔离，不得阻断整个任务。

## B. 最小产物
必须交付：10个原始DEVELOPMENT_PREDICTIONS.npz；一份14,400行合并逐点CSV；一份指标长表；一份RUN_MANIFEST；一份NPZ_MEMBER_MANIFEST/ARTIFACT_MANIFEST（可合并但字段完整）；一份FIGURE_MANIFEST；一份RESULTS_SUMMARY；一份CHATGPT_REVIEW_INDEX；一份SHA256清单和AUDIT_RECEIPT；五类默认组合图；复算所需源码、配置、环境清单和绘图/指标脚本。不得生成每个Fit/Seed/日期/目标/Lead独立同构文件，不得默认输出PNG/PDF/SVG多份副本。10个NPZ不另制重复合并NPZ。

## C. PDF/Checkpoint/SVG
196 PDF全部具有归档授权。逐项审计科学价值和重复性，精选必要原件及组合图；可由已归档NPZ+脚本确定性重建的重复导出不作为核心产物。既有10 PDF+30 PNG只核验，不重复上传。不得默认LOCAL_ONLY。
30 Checkpoint全部具有归档授权。保留正式预测实际依赖的权重、V/C独立模型选择或复算所需权重、必要恢复点。用途不清先保留，不得先删后查。
10 SVG全部具有归档授权；独立源图或不可重建者保留，可由NPZ和脚本重建的重复导出不作为核心产物。

## D. 本地清理
只有在核心产物提交、远端逐文件SHA/内容核验通过，且确认被清理文件可由已提交资产确定性重建或已由等价核心证据覆盖后，才清理缓存、调试图、重复导出和无用途中间文件。禁止删除原始数据、10个正式NPZ、必要Checkpoint或唯一复现资产。

## E. ChatGPT审阅
提供CHATGPT_REVIEW_INDEX.md，列出每个核心文件的真实路径、用途、结构、字段/NPZ成员、对应科研问题、指标定义、复算脚本、SHA和Commit。ChatGPT优先读取索引和合并结果，不要求研究者重复上传同一数据。

## F. 科学边界
本轮仍只读Cold-Val白名单成员；不训练、不拟合、不推理、不新预测；不改变V3.1/V1.2、Seed42/3407、10 Fit、E0/NO_ENHANCEMENT；Final Test SEALED。资产上传授权不得解释为Test实验访问授权。
