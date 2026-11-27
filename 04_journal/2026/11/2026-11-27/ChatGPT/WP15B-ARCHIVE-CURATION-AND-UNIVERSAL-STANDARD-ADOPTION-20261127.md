# 2026-11-27 | ChatGPT | RAFT/PRDFA通用归档标准采用与WP15-B V1.2精选归档决策

研究者批准RAFT V1.2与PRDFA/RAFT通用标准采用。核验RAFT main `4f0ea23e41dfa89a37dd44cffb94890e9aa97fbe`、PRDFA main `3a7fa6db7811378d69f224205b1a863560e5a9aa`，两仓Private。PRDFA已有V2.1（blob `0034fae799b6e8ca2d0df271f46037204957b067`），不重复创建V2.2；RAFT固定引用并本地适配。

Git历史原始权限基线Commit `6f2052d18efc288f480e6e9c278c9005327b91e8`：50 formal_run none、186 PDF none、10 Cold-Val raw PDF和30 PNG有限授权。V1.1曾扩大为全量上传，V1.2修正且不重写历史。196 PDF/198 manifest：180 dynamics、10 convergence、2 level logs、2 branch trajectories缺失、4 mechanism。10 PDF+30 PNG不重复上传；10 NPZ全保留；Checkpoint/SVG按用途审计；186 PDF默认本机保留；Cold-Val一份14,400行CSV、一份指标长表、5类组合图。

无新Fit/推理/预测；不改V3.1/V1.2、Seed、E0；Final Test SEALED。


## 2026-11-27 · V1.2访问登记字段复核
复核发现首次V1.2登记提交已写入curation状态列，但transfer_permission列仍沿用原始基线值。本次纠正该字段并远端回读：10个NPZ为明确允许完整归档；30个Checkpoint为按用途审计后条件归档；10个SVG为不可重建且有独立价值时条件归档；186份未获既有共享授权的PDF为仅在精选核心图件条件下允许归档、默认LOCAL_ONLY；既有10份PDF和30张PNG保留原授权。该修正不改变文件内容/实验协议，不上传任何本机资产。
