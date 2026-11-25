# WP1 上游 Test 路径

| 上游位置 | 证据 | 迁移 |
|---|---|---|
| exp/exp_long_term_forecasting.py 的 _build_model | 构建时取 train/val/test 数据并传给模型 | 独立构建开发张量 |
| models/RAFT.py 的 prepare_dataset | train/valid/test 三套检索预计算，并保存 test 缓存 | 仅 Train/普通开发/模拟 Cold-Val |
| exp/exp_long_term_forecasting.py 的 train | 再次获取 Test loader，每轮用 vali 算 Test loss | 每轮只有 Ordinary 和模拟 Cold-Val |
| exp/exp_long_term_forecasting.py 的 test | 获取 Test，加载模型并保存输出和指标 | 无该方法和输出目录 |
| run.py 的两条 exp.test 调用 | 训练后自动评估及 test-only 分支 | 不分发可执行上游入口；迁移入口无该路径 |
| data_provider/data_factory.py 和 data_loader.py | flag 及数据边界允许 test | 证据副本；迁移分区枚举不允许 test |

