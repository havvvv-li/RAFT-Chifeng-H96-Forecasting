# 检索缓存复用证据

`test_cache_index_reuse` 安装计数型合成检索对象，存储按原始起点映射的三尺度轨迹，十轮读取未增加检索调用。`onefit` 中 Train 检索构建调用位于 `for e in range(1,EPOCHS+1)` 之前；缓存每 Fit 重新创建。真实 Dry-run 的首、中、尾、固定随机批次和直接官方调用对照记录在 `dryrun/RAW_INDEX_ALIGNMENT_TEST.csv`。

