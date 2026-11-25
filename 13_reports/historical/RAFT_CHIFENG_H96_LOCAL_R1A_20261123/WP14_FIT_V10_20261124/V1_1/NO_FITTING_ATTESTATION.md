# NO-FITTING

真实模型 backward、optimizer.step、正式拟合、真实训练权重写入、Final Test 访问均为0。Ordinary 重核只使用冻结模型推理与无训练检索。Cold 仅用于逐点一致性和代表窗口只读 Dry-run，未导出新 Cold 指标，也未做 Cold 配置搜索。GPU backward 和 AdamW 只在合成独立测量中执行。研究者手动入口从未调用正式训练路径。

