# WP8 正式授权规范

使用 Ed25519 分离签名。指定环境已提供 cryptography 46.0.3。本轮未创建研究者密钥、信任材料或真实签发记录。

## 签发信息

外层 JSON 含 payload 和 signature_ed25519_base64。签名输入为 payload 按键排序、去空白、ASCII 转义的 JSON 字节，等同 src/authorization.py 的 canonical；禁止重复键与非有限数字，时间统一 UTC 秒精度。签名者必须是保护安装清单中 key_id 指向的公钥及 issuer。grant_id 是单次授权标识，并检查撤销、not_before_utc、expires_utc。到期瞬间无效。

签名载荷严格包含以下字段。

| 字段 | 约束 |
|---|---|
| schema / purpose | raft-h96-training-grant/v1 / raft-chifeng-h96 |
| protocol_version / errata_version | V1.4.1 / WP8-E1 |
| issuer / key_id / grant_id | 本地信任清单中的签发身份、公钥键名和 grant 标识 |
| not_before_utc / expires_utc | UTC 允许区间，右端排除 |
| artifact_sha256 | 基础协议、勘误、机器清单、R1/R2 CSV 注册表及两份配置 YAML 的 SHA256。逐文件核对。 |
| scope / target_view | development_fit_and_checkpoint_no_final_test，且目标口径经部署清单独立批准 |
| assets | 仅 power_train_ordinary、power_cold、ecf_development_labels、gb_development_labels。每角色绑定 SHA256 与精准自然日边界，与受信任资产登记一致。两个标签角色可以引用同一开发表。 |
| stage / selection | 单一 R1-A、R1-B 或 R2 场景。A 为空；B 固定四模式的 O/C L；R2 固定四模式 O/C 的 [L,m]。后续管理员须用先前授权生成的选择报告审批这些值。 |
| fit_ids | 显式允许的拟合标识集合，格式 mode:L:m:seed:variant。无重复。请求身份必须在签名列表且由对应冻结 planner 生成。B 不含 m20 复用任务；R2 只包含 B/D/F/I。 |

信任策略由研究者或隔离部署管理员放在固定保护目录 D:/ProgramData/RAFT-Chifeng-H96/trusted-deployment-v1.json。格式为 schema、signers（key_id → issuer、public_key_ed25519_base64、allowed_stages）、revoked_grant_ids、approved_assets、target_view。批准后的 grant 放在同根 grants/grant-ID.json。公开入口只收标识，禁止调用方传入公钥、策略或授权文件任意路径。部署时用 Windows ACL 将策略、grants 和发行代码的写入限定在独立管理权限，训练账号只读。无可信部署文件则拒绝。研究者私钥离开训练机保管。公钥轮换、吊销和角色管理由部署侧执行。

## 校验顺序与边界

真实入口先校验 grant 元数据和保护策略，再校验 Ed25519、时限、身份、作用域、授权拟合任务、目标资产清单及发行文件指纹。当前发布的 REAL_AUTHORIZATION_PREFLIGHT.py 只执行这些步骤；迁移入口即使预检通过也明确停止于 PREPARATION_ONLY。两条路径均无真实输入文件路径、无输出创建或梯度更新。

后续启用版必须先执行同一校验，再只从保护部署登记解析角色路径，核对实际文件 SHA256 和区间/目标 schema，后续只使用同一份已核验字节或不可变快照。签发方应保证按 Fit 身份的唯一执行计划，启用版须用独立受控输出目录和原子唯一任务登记避免多个 grant 重叠导致重复拟合。上述真实接入和消费阶段未在本包启用。Final Test 没有可签发角色或日期，即使签名有效也拒绝。自设 ALLOW_TRAIN 无法改变上述校验。

