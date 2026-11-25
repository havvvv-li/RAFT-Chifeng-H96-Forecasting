# WP8.2 R1-A 签发边界

研究者已批准 R1-A 48 次拟合，并冻结 historical_label_phys 和开发标签指纹。运行以研究者本地 Ed25519 签名及部署完整为前提。本交付不含研究者密钥、签名或部署材料的实际签发版本。

本轮实现 O/C/final × Ordinary Val/Cold-Val 完整交叉评价，以及按既有 ECF-B2 与 GB/T 20484—2017 各自正/负/未知状态的事后分层。O 仍由 Ordinary MSE 选择，C 仍由 Cold-Val MSE 选择。所有交叉评价在优化结束后执行，只有其各自选取域的 MSE 用于双路线的长度选择。Cold-Val 不参与梯度、LR 调度、早停或 scaler、bank 拟合。Final 等权交叉报告只供诊断。

R1-A 固定四模式、L96/192/336/720、m20、seed0/1/2，保留完整 RAFT。正式入口 Linux/Windows 脚本参数无 R1-B、R2 或负对照派发路径。Final Test SEALED。

