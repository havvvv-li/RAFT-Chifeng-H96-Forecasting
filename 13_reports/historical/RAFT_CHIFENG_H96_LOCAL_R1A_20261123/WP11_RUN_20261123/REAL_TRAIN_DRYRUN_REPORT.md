# P3 真实 Train-only Dry-run

四种模式均通过。

环境为 D:\ProgramData\anaconda\envs\pytorch\python.exe，Python 3.10.18、PyTorch 2.2.2+cu121、CUDA 12.1、cuDNN 8.8.1，NVIDIA GeForce RTX 3050 Laptop GPU（4,095.5 MiB）。
每模式对 24,433 个 Query 和 24,433 个候选执行全量官方检索。该数量表示重叠窗口。每个候选输出三尺度，m=20；依据冻结全量掩码审计，任何 Query 至少有 22,802 个可选候选。固定官方 topk 每尺度保留 20 项，全量真实缓存逐批验收 finite。
真实前后向使用 Batch=32 的首端、中部、末端与固定随机样本，缓存按 raw index 与官方直接路径对照。仅调用 autograd.grad。参数前后张量内容哈希相同。无 Adam 更新、真实验证预测或正式 Checkpoint。

| 模式 | 缓存检索秒 | 模式总秒 | CUDA allocated/reserved 峰值 MiB | 进程工作集高水位 MiB |
|---|---:|---:|---:|---:|
| Uni-Wind | 99.24 | 100.75 | 62.6 / 92.0 | 4,147.6 |
| Uni-PV | 82.68 | 84.11 | 62.6 / 92.0 | 4,147.6 |
| Uni-Load | 85.21 | 86.56 | 62.6 / 92.0 | 4,147.6 |
| Multi | 205.61 | 210.61 | 66.7 / 96.0 | 4,147.6 |

进程高水位为同一 Dry-run 进程的累计高水位。CUDA 为 PyTorch allocator 指标。耗时为本次实测，正式运行还包括更新、序列化、评估和日志。
