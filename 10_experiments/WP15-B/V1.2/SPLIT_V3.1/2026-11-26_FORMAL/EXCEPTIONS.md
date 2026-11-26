# 缺项与可观测边界

- 原正式导出没有独立进程 start/stop、每次 resume、逐步重放或历史 GPU 遥测日志。201,400 是已提交日志和 LAST AdamW 活跃状态可核验的更新数；实际重放次数及额外物理更新未知。保留开始/结束文件时间代理和逐 Epoch 计时。初次尝试读取不存在的 PHYS_TARGET_FREEZE.json 没有使用近似资产，实际开发身份由 RELEASE_BINDING.json 和 DEVELOPMENT_ASSET_MANIFEST.json 确认。
- E1 独立分支轨迹未保存，其 Epoch 水平/动态日志可画。
- 原 COLD_CURVES.svg、模型权重及开发混合 NPZ 原地保留。真实绘图文件在独立本机目录，保留哈希与权限登记。GitHub 仅登记相对路径。
- 本轮配对度量以两 Seed 全部保存指标为对象，低温选择只用开发域，不访问封存 Test。
- 首次图件哈希与页数验收通过；治理写入时归档脚本缺少 table 导入而中断。本机保留原日志。补正导入后独立复核同一批结果，未重跑绘图或改动图件。
