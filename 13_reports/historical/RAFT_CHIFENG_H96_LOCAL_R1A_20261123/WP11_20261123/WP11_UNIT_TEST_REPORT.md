# P5 合成测试

7 个测试方法全部通过。组合断言覆盖四 L 的全部起点和每个输入/目标边界、完整 shuffle coverage/尾批、全量掩码文件及当前模型边界等价、Uni/Multi 维度和只读反向、O/C Query 数、封存拒绝、候选矩阵和假授权拒绝。逐项方法及验收项映射见 WP11_TEST_CASES.csv，原始日志在 WP11_TEST_LOG.txt。

P3 用真实元数据执行全部 596,971,489 候选对比较。合成完整 DataLoader 只迭代窗口索引和张量做覆盖核验，未执行训练轮。权重在合成反向及 RTX Dry-run 前后逐张量一致。官方副本可能产生元组 assert 的既有 SyntaxWarning，未修改该文件。

