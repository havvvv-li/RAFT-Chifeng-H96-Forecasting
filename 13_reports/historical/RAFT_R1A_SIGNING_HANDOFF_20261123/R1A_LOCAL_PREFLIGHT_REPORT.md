# R1-A 本地签发与可信部署检查

**BLOCKED BEFORE SIGNING / PRODUCTION ACL NOT VALIDATED / NO TRAINING STARTED**

研究者已批准 R1-A 48 项及本机签发部署。本轮没有生成私钥、签署生产 Grant 或启动训练。

| 检查 | 实测 |
|---|---|
| WP8.2 发行 ZIP | SHA256 41c79a30cdaac34247127435e6bef1a1e80a2a6ea0b02a130f4f5dd32419fb52。包内 136 项哈希和工作区发行副本逐项匹配。 |
| 任务和范围 | 注册表、48 个有序 Fit ID 和未签模板一致，24 个待签制品指纹通过。授权载荷限定 R1-A、historical_label_phys、development_fit_and_checkpoint_no_final_test、空 selection。 |
| 解释器、安全依赖和 GPU | 指定 Python 3.10.18，cryptography 46.0.3。Ed25519、公钥原始字节和 PEM 加载接口可用。PyTorch 2.2.2+cu121，CUDA 12.1 可用，RTX 3050 Laptop 约 4 GiB。 |
| 实际 Phys 文件 | SHA256 7dce433e2634cfb5a9c3a27fd71970f78f4c17cda83bd7cc720005dd44d3668c，匹配。 |
| 实际开发标签 | SHA256 8075bfa0d79cb6a31a2ec6d9d598b4430056b0b77610f2bb996851de204bd8a5，匹配。 |
| 无训练授权预检 | REAL_AUTHORIZATION_PREFLIGHT.py 返回退出码 2，trusted policy or grant unavailable。未调用训练入口。 |
| 生产目录与 ACL | D:/ProgramData/RAFT-Chifeng-H96 根目录、正式发行、策略、grants、runs 均不存在。生产 Test-R1AAcl.ps1 尚无法实测。 |
| 管理员候选 | 本会话为 ZAOLI/fudih，SID S-1-5-21-3037486414-865036435-489220888-1001，管理员组成员，进程无有效管理员令牌。未作为已验收的生产 TrustedWriterSid。 |
| 独立训练身份 | 只读账号及管理员组查询成功。可见另外两个启用账号是 CodexSandboxOffline 和 CodexSandboxOnline。未核验到研究者控制的独立非管理员训练账号。 |
| 正式签名 | 未签发。无实际 Grant ID、Key ID、有效期或生产公钥绑定。 |

## 恢复条件

由 Windows 管理者提供一个独立、由研究者控制的非管理员训练账号。不得用沙箱账号，或用同一管理员账号的非提升窗口替代。此次授权禁止 Codex 创建账户。

条件具备后，研究者在隔离的提升权限 64 位 Windows PowerShell 中运行本目录的 Sign-R1A-Locally.ps1，并选择该训练账号。脚本复核原 ZIP 后，在签名进程内新建一次性专用 Ed25519 密钥，写出 72 小时有效的 Grant、公钥策略及公开签发回执。脚本不保存私钥、不读既有私钥，也不部署或启动训练。

管理员再按 WP8.2 原说明把发行和两份公开签发材料放入生产路径。切换到独立训练账号，执行部署后原版 Test-R1AAcl.ps1 和 REAL_AUTHORIZATION_PREFLIGHT.py。现阶段没有真实 Grant ID 或通过验收的生产 ACL，因此未给出正式运行命令。Final Test SEALED。

