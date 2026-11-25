# P7 候选身份和执行边界

36 项全部登记，含 3 LR、4 模式、3 seed，固定 Commit、配置、训练索引和记忆库索引哈希。每项 7640 次计划更新，矩阵 275040 次，仅用于预算。WP11_CANDIDATE_CONFIGS.yaml 是工作包机器配置的逐字节副本。

wp11_runner.py 提供 raw index Dataset、完整 shuffle/drop_last=False Loader、固定检索适配及开发索引接口。命令入口固定 PREPARATION_ONLY，无数据读取或更新路径，对缺失/Fake Grant 拒绝。此发行未启用正式训练派发器，正式启用、签发及调用优化器须在研究者独立授权后完成。禁止复用 R1-A 的放行。O 按 Ordinary MSE 选 LR/配置；C 仅做寒潮专项 checkpoint，Final 为第 10 轮。协议规定的逐轮损失、LR、更新数、梯度、耗时、峰值和身份为未来执行必备记录，当前合成验收不生成正式 epoch 日志。

