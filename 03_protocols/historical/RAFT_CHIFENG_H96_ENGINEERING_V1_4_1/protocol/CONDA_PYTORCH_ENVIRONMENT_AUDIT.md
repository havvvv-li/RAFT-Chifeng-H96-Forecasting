# Conda 与 PyTorch 环境补充核验

2026-11-22（香港时间）。Conda 24.1.2。直接执行 conda.exe 遇到 Windows 系统 DLL 重定位错误，通过 base 解释器执行 python -m conda env list 和同命令的 --json 形式成功，均列出以下六个环境。逐个运行各环境的 python.exe 并将其前缀、Library/bin 和 Scripts 放在该探测进程 PATH 前端。未安装、卸载或升级软件，未选定项目默认环境。

| 环境 | Python 解释器 | Python | PyTorch | Torch 编译 CUDA | CUDA 可用 | GPU | Torch 显存总量 | cuDNN |
|---|---|---|---|---|---|---|---:|---|
| base | D:/anaconda/anaconda2024/python.exe | 3.11.7 | 未发现模块 | — | — | — | — | — |
| loadf | D:/ProgramData/anaconda/envs/loadf/python.exe | 3.10.19 | 2.1.0 | 11.8 | True | RTX 3050 Laptop | 4,294,443,008 B | 8.7.0（8700） |
| pytorch | D:/ProgramData/anaconda/envs/pytorch/python.exe | 3.10.18 | 2.2.2+cu121 | 12.1 | True | RTX 3050 Laptop | 4,294,443,008 B | 8.8.1（8801） |
| pytorch2.3.1 | D:/ProgramData/anaconda/envs/pytorch2.3.1/python.exe | 3.10.0 | 未发现模块 | — | — | — | — | — |
| tabpfn_env | D:/ProgramData/anaconda/envs/tabpfn_env/python.exe | 3.10.20 | 2.5.1+cu121 | 12.1 | True | RTX 3050 Laptop | 4,294,443,008 B | 9.1.0（90100） |
| test | D:/ProgramData/anaconda/envs/test/python.exe | 3.10.18 | 2.8.0+cpu | None | False | 无 CUDA 设备 | — | None |

六个 Python 均为 64 位。四个 Torch 模块分别从该环境自己的 Lib/site-packages 导入。版本字段来自 torch.__version__、torch.version.cuda 和 torch.backends.cudnn.version()，可用性和显存来自 torch.cuda.is_available() 及 torch.cuda.get_device_properties()。此次只查询版本和设备属性，未运行模型。

- 系统 CUDA Toolkit 为 11.8，nvcc 版本 V11.8.89。
- NVIDIA 驱动为 531.88。nvidia-smi 显示驱动 CUDA 支持版本 12.1，GPU 型号为 NVIDIA GeForce RTX 3050 Laptop GPU，显存 4096 MiB。
- PyTorch CUDA 环境分别由各构建和环境库决定。本机验证了一个 CUDA 11.8 构建、两个 CUDA 12.1 构建和一个 CPU 构建。4,294,443,008 B 是 Torch 报告的设备总量，约 4095.5 MiB。
