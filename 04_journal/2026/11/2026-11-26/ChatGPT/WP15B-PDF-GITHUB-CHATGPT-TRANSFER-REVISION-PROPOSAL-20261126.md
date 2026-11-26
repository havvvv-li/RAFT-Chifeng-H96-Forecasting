# 2026-11-26 | ChatGPT | WP15-B真实PDF GitHub—ChatGPT流转权限修订讨论

- Task ID: `WP15B-PDF-GITHUB-CHATGPT-TRANSFER-REVISION-PROPOSAL-20261126`
- Input main HEAD: `f080dc8db3b240c007d00c5b144e6d677a9f0bbc`
- Decision status: `RESEARCHER_PROPOSED_PERMISSION_REVISION / SCOPE_CONFIRMATION_PENDING`
- No asset transfer performed in this turn.

## 1. 研究者意见

研究者认为此前将真实PDF统一设为 `transfer_permission=none` 过于严格，偏离GitHub科研档案促进ChatGPT、Codex与研究者之间科研信息流转的初衷；研究者表示真实预测结果图件可以提供给私人GitHub仓库和当前ChatGPT，建议修改权限标记。

该意见视为权限修订提案。尚未扩大到NPZ、Checkpoint、原始天气/功率数据、Final Test或其他未点名资产。

## 2. 技术验证

本轮通过已授权GitHub连接读取仓库中一张既有PNG文件：
`12_figures/historical/RAFT_CHIFENG_H96_LOCAL_R1A_20261123/WP15_A_20261124/INTERVENTION_CONTRASTS.png`。

使用GitHub文件读取的base64内容，去除换行后，通过当前对话的图像传递接口成功呈现为视觉图像。由此实证：
- 当前ChatGPT可通过GitHub连接读取PNG二进制文件的base64内容，并将其作为图像视觉输入；
- GitHub `fetch_file` 对PDF二进制不提供直接视觉渲染；PDF可以作为档案上传，但单独上传PDF不能保证当前对话直接查看；
- 可由Codex把PDF逐页渲染为PNG并提交GitHub，当前ChatGPT再从GitHub逐页读取PNG，无需研究者手工压缩/上传。

## 3. 推荐的最小权限修订范围

建议只开放当前首轮曲线诊断的10份真实PDF及其由PDF页面直接渲染得到的90张PNG（10份PDF各9页），不自动开放其他资产。

10份PDF限定为：
- 实验臂 E0–E4 × Seed 42/3407；
- checkpoint C；
- domain Cold-Val；
- projection raw；
- target all；
- 日期范围 2022-12-13..2022-12-17；
- 每份9页，总计90页。

建议新增明确许可类型，例如 `allowed_private_github_and_chatgpt_visual_review`，并在权限附录中记录批准者（研究者）、目的（本轮曲线科研审阅）、目的地（指定私人GitHub仓库及当前ChatGPT对话）、资产范围、有效期/撤销方式、源文件SHA256。上传后为90张PNG补充实际大小和SHA256。

仍保持以下资产不自动开放：
- DEVELOPMENT_PREDICTIONS.npz及其他逐点数组；
- 模型Checkpoint；
- 原始天气/功率数据；
- 其他真实PDF/PNG及非本轮选定图件；
- Final Test任何资产（继续SEALED）。

前提：研究者确认对这些开发域派生图件具有相应使用和共享权限，且不存在数据来源方/项目管理方的额外限制。

## 4. 建议执行顺序

1. 研究者确认上述10份PDF + 90页PNG的最小授权范围；
2. ChatGPT正式更新访问授权附录、登记表指定10条PDF记录、数据归档政策例外和图件README；旧权限记录保留为历史，不静默抹除；
3. 更新Codex任务书：允许上传这10份PDF及90张PNG；不允许上传其他受限资产；
4. Codex本机核验原件SHA，上传PDF原件及PNG页面，生成manifest和SHA审计；
5. ChatGPT从GitHub连接逐页读取PNG，进行真实曲线视觉审阅。

本轮没有修改访问登记或权限，没有上传PDF/PNG，没有启动Codex本机诊断；原工作包仍为 `PREPARED_NOT_AUTHORIZED`。Final Test继续SEALED。

## 5. 结论

建议修订旧的过度限制，而不是删除科研资产管理制度。采用“明确资产范围、明确目的地、明确审批者、逐文件哈希、最小必要开放”的例外授权机制，更符合科研协作初衷，也保留对原始数据、模型权重和测试资产的边界。
