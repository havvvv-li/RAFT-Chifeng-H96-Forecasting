# 工程烟测

GPU 合成库满尺寸运行模型的准备路径，32 合成监督查询经过 Train 掩码、真实候选索引规格、归一化、离线检索、联合 Value、头部前向及 autograd.grad。CPU 测试验证 O/C 恢复。无调用 backward() 或 optimizer.step()。合成资源日志与 JSON 在同目录。
