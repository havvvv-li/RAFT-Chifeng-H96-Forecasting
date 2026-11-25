# 运行范围

真实开发集的输入构造、预测和评价全程处于 torch.inference_mode，并注入禁止调用 backward 和 AdamW.step 的哨兵。真实 backward=0、optimizer.step=0、正式 Fit=0。GPU 更新及中断恢复用合成数据和独立临时目录测试。开发 Phys 以冻结 334 日资产严格校验，读取范围截止 2022-11-30。未读取 Final Test、未构建检索缓存，既有正式结果及研究分支未修改。

首次合成恢复采用权重逐位严格比较，观测到最大 9.32e-10 的差异，超出零容差。之后保留 CPU 和 CUDA RNG 逐位精确恢复的要求，GPU 权重按 abs 2e-8 / rel 2e-6 的浮点容差验收。历史诊断保留在 SYNTHETIC_INITIAL_REPLAY.log。环境预检首次失败源于本轮新代码内的 Windows 字符串构造漏掉了路径分隔符。已改用正斜杠形式的同一个绝对路径，未更换运行环境。
