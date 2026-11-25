# P2 合成验收

`SYNTHETIC_TEST_LOG.txt` 记录指定 PyTorch CUDA 环境中的 5 项通过结果（53.537 秒）。

| 测试 | 覆盖 |
|---|---|
| test_cache_index_reuse | 三尺度缓存 raw index 查询，十次复用不触发检索 |
| test_identity_scope | 精确白名单、拒绝其余 24 项，拒绝 Final Test 分区 |
| test_prefix_only | 开发容器超出 Train 的合成值置 NaN，Train 解码只返回前缀 |
| test_shuffle_retrieval_index_and_updates | 全量遍历及尾 Batch，模拟计数通过，对漏项检查 |
| test_synthetic_all_modes_checkpoints_cross_and_resume | 四模式 CUDA、68／3 合成验证、O/C/Final 独立恢复、全交叉评价、回执和异常停止 |

上游固定源码的 `assert(..., ...)` 触发 Python SyntaxWarning。保留官方文件，外层对输入／输出 shape 作实际断言。合成测试没有执行正式优化器更新，7,640 为调度与计数验收。


另外，SYNTHETIC_FINALIZER_TEST_LOG.txt 记录了 12 个合成任务回执行、108 个检查点 × 域 × 目标行的报告汇总、Ramp 输出和恢复调度审计通过。测试使用历史比较键与合成分数。
