# RAFT 赤峰 H96 WP0 环境

| 项目 | 实测 |
|---|---|
| 默认 Python | D:/python/python.exe，3.5.3，32 位。未发现 torch、numpy、pandas、yaml、pytest |
| 可选 Python | D:/anaconda/anaconda2024/python.exe，3.11.7，64 位 |
| Python 3.11 依赖 | NumPy 1.26.4，pandas 2.1.4，PyYAML 6.0.1，pytest 7.4.0 |
| PyTorch | Python 3.11 的 import torch 返回 ModuleNotFoundError，未验证 Torch CUDA |
| GPU | NVIDIA GeForce RTX 3050 Laptop GPU，4096 MiB |
| NVIDIA 驱动 | 531.88，nvidia-smi 显示支持 CUDA 12.1 |
| CUDA 工具 | PATH 中的 nvcc 位于 CUDA v11.8 安装目录 |
| Git | 2.56.0.windows.4 |
| D 盘剩余 | 40,879,214,592 字节（约 38.1 GiB） |

此次未安装依赖或运行模型。CIM 主机内存查询受限，未报告主机内存容量。GPU 驱动报告的 CUDA 版本用于说明驱动能力，PyTorch GPU 运行能力及 RAFT 显存预算仍待实测。
