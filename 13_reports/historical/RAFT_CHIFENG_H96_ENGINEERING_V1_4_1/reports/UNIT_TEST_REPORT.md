# WP6 合成端到端验收

指定解释器与 RTX 3050 Laptop，31 通过、零失败、零跳过。两条告警来自固定官方代码里的元组 assert。原文证据保留，迁移版使用显式尺寸校验。第一次合成 runner 因 18 日模拟 Train 的最长窗口在训练中段没有足够合法候选而正确拒绝；扩充到 28 个合成日后通过。该变化仅影响合成夹具。

- 四种 L、两种通道数共八组官方同权重对照。每组验证绝对屏蔽路径和验证路径，比较三尺度 Value、预测头、H96 输出，检查各层返传梯度及 Adam 更新。
- Uni 与 Multi 均完成 CPU 及 CUDA 合成端到端输入、检索、前向、反向、参数更新和 O/C/final 的独立保存与恢复。GPU 与 CPU 的非同分随机夹具对照了全局 Top-m 索引和检索轨迹。
- Batch32 全 Train 候选数量的纯合成 GPU benchmark 共 40 行，四种 L、两种通道、完整与四个拟合型消融均实际执行。
- 其余测试覆盖时间合同、Key/Value、边界拒绝、Train-only、Offset、Pearson、Top-m、权重、常数和同分、消融、负对照、配置去重、双路线、事后标签及 Test-free CLI/门禁。

测试源码位于 tests/，逐例状态与耗时见 audit/TEST_CASE_RESULTS.csv，pytest 日志及 JUnit 在 audit/。

