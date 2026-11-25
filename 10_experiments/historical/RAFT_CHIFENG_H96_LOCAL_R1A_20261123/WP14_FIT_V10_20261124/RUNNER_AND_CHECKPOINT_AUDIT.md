# Runner、Checkpoint 与异常退出

核对 registry 九个唯一 Fit ID，B0/B1/B2 各 seed 0、1、2。Runner 调度前检查固定身份、发行输入与 Ordinary 诊断。默认 PREPARATION_ONLY。已有入口会在数据读取、输出目录创建前因 D4 门禁失败。参数为 Batch32、20 Epoch、AdamW、固定 cosine、逐轮评价。正式更新路径存在，但本轮未运行。真实文件路径限定开发 Phys-v1，scaler 只用 Train，验证严格限定 Ordinary/Cold。手动入口不是 ACL 边界。

C 独立选择 Cold 的最大目标 RMSE / Train SD，再比较相对 lag96 最大 MAE、Ramp MAE。O 独立选择 Ordinary 的最大归一化 RMSE。候选 C 在 Ordinary 对比同 seed WP11 L720 Multi-O，各目标 MAE/RMSE/Ramp 及 PV 白天 MAE/RMSE 均须 ≤1.05 倍，所有 seed 过线方可成为候选。无候选即 NO-GO。已有测试用合成参考覆盖流程，真实配对与负例分支未在此次执行；无法用测试通过宣称正式入口已验证。

LAST.pt 原子替换，内含每轮 O/C、优化器、CPU/CUDA RNG 和日志。已提交轮次的 CPU 合成恢复与连续运行权重逐张量一致。中断时正在进行的未提交 Epoch 将从上一轮恢复。写入中断若遗留 .tmp、缓存半提交，现版拒绝自动覆盖，需要人工核对；未覆盖 CUDA 断电、占用文件或所有发布异常，亦无通用失败回执。不重新执行任何原有测试。

