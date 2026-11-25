# V1.1 新版测试

12项全量合成测试通过，见 V11_UNIT_TESTS.log。包含 V1.0 7项从新源码重跑、V1.1 的尺度/梯度/原版D4/完整Ordinary约束/缓存故障和 Checkpoint 增量测试。另由独立第二进程验证 Windows 实际缓存锁。GPU 合成三组各10个 AdamW 更新。真实开发9个组×域的代表性批次通过 inference_mode 审计。原 WP11 官方源码保留旧警告原件。
