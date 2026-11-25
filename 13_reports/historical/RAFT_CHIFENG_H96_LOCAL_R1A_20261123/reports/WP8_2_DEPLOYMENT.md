# WP8.2 本地签名、公钥部署与运行

研究者已批准 R1-A 这 48 项，实际运行仍等待本地 Ed25519 信任部署和签发。发行文件不含任何真实 grant、签名或私钥。本批处理只启动 R1-A；完成后提交选择审计，另行决定是否签发 R1-B。

## 私钥隔离与签发

私钥由研究者在安全本地位置自行生成和保管。私钥永不复制至训练机、发行包或保护部署目录。由研究者本人在持钥机器运行签名工具，Codex 未调用该工具。

1. 校验外层 ZIP 及包内清单。复制未改动的发行到签名环境。deploy/R1A_GRANT_PAYLOAD_TEMPLATE.json 包含完整的 48 个 Fit ID、冻结资产和发行指纹。预留的 issuer、key_id、grant_id 和 UTC 有效期由研究者填写，可用 deploy.grant_materials 生成另一份完整未签 Payload。未填写模板不能通过签名工具。
2. 从发行根目录通过已有 Python 3.10+ 且可导入 cryptography、NumPy、PyTorch 的研究者私有环境运行 deploy.sign_r1a 模块。传入 --payload（已填写 JSON）、--private-key（既有 Ed25519 PEM 位置）和 --out-dir（新建本地目录）。加密 PEM 的口令仅用交互输入。该工具复算版本、完整计划和源码指纹，产生 grant-ID.json 及只含公开密钥的 trusted-deployment-v1.json。私钥内容不会输出，工具不复制或生成私钥。
3. 仅转移签好名的 grant JSON 和只含公钥的策略。核对策略中的 issuer、key ID、Ed25519 公钥和 allowed_stages=["R1-A"]；公钥为 32 字节原始格式的 Base64。签名参数不授予任何 Final Test 权限。

## Windows 分权部署

由研究者或受信任 Windows 管理员先准备 D:/ProgramData/RAFT-Chifeng-H96，发行完整解压到 releases/WP8.2。策略放在根目录 trusted-deployment-v1.json，grant 放在 grants/grant-ID.json，模型输出放在预建 runs。将发行、策略及 grants 的修改权限限定给受信任管理员和 SYSTEM，训练账号仅读取它们，且仅在 runs 下拥有输出修改权限。源 Phys 和标签保持固定路径，训练账号拥有读取权限；运行时验证完整指纹及日期，使用同一读取快照。核对父目录权限与部署变更，避免未经批准的目录替换。

deploy/Test-R1AAcl.ps1 检查保护目录、策略、精确 grant 文件、版本发行目录及其所有成员、runs 根目录的所有者、写权限和重解析点。TrustedWriterSid 必须是独立部署写入者的 Windows SID 列表，不包括训练账号。ACL 检查只读，不修复 ACL；其静态检查通过仍不代表签名已启用。实际 ACL 仅能在研究者部署完成后核验；本轮没有给目标机器配置生产 ACL。

## 唯一正式批运行命令

签名和上述部署完成后，由训练账号在 Windows PowerShell 运行。将占位符换成已部署的 grant ID 及部署写入者 SID。

~~~powershell
& 'D:\ProgramData\RAFT-Chifeng-H96\releases\WP8.2\deploy\Run-R1A.ps1' -GrantId '<已签发GrantID>' -TrustedWriterSid '<部署管理员SID>'
~~~

## 日志、审阅与恢复

- 脚本仅按 R1-A 注册表顺序执行 48 项。Grant 的任务集合必须完全相同，每次拟合前检查签名、时限、阶段和目标视图。断点恢复使用同一条批命令。
- 每项输出在 runs 的独立 Fit 目录。TASK_RECEIPT.json 在原子预留后记录 reserved，成功核验检查点和报告后才写 complete。回执承诺三个检查点与 CHECKPOINT_METRICS.json 的 SHA256。CHECKPOINT_METRICS.json 分列三槽 × 两域、ECF/GB 正负未知，以及不参与交叉评价的原始 Epoch 选择记录。
- 重启碰到 complete 时只在 Fit ID、发行/资产绑定及全部输出指纹均一致后跳过。遇到 failed_requires_review、reserved、缺回执、损坏或身份不一致，批任务立即停止，保留原目录。管理员先审阅，然后由研究者决定如何处置该任务。禁止脚本自动覆盖、清理或重试。同一身份由原子目录预留防重。
- 每次调用在 runs/_campaign_logs 创建独立 JSONL，记录 UTC、执行、验证跳过、停点及回执指纹。48 项全部核验后，再输出 O/C 三 seed 均值及所选 L，连同 48 份回执指纹。精确并列保留候选分数并标记需审阅。批处理在此结束，无 R1-B/R2 入口或自动签发。

