# 新Codex窗口需要提供的资料清单

## 必须提供
- [ ] 本RAFT工作包ZIP；
- [ ] `03_CODEX_NEW_WINDOW_START_PROMPT.txt`；
- [ ] 当前赤峰H96项目工作区/仓库访问；
- [ ] 赤峰2022风电、光伏、负荷15min原始或冻结建模数据；
- [ ] 当前正式Train/Ordinary Val/Cold-Val样本索引/manifest；
- [ ] 当前H96日级起报时刻和目标日索引构造代码；
- [ ] 风电、光伏、负荷字段名、通道顺序、单位和归一化约定；
- [ ] 现有ECF主标签、GB辅助标签的冻结文件及映射（只读审计）；
- [ ] 已有合法历史窗口/时间索引审计文件（若有）。

## RAFT论文和代码
论文全文及附录可从正式来源获取：
- PMLR：`https://proceedings.mlr.press/v267/han25d.html`
- arXiv：`https://arxiv.org/abs/2505.04163`

官方代码：
- `https://github.com/archon159/RAFT`
- 固定核验Commit：`bfe2320f5d719d1e2a024330de3410b370bbb2a9`

Codex应克隆并固定该Commit。不要直接依赖随时间变化的main分支。

## 缺失资料处理
Codex必须列出：
- 精确缺失文件名/路径；
- 已搜索目录；
- 缺失文件影响哪个WP；
- 是否可以继续不依赖该文件的工作；
- 需要用户补充的最小资料。

不得猜测数据路径，不得用其他项目数据替代，不得读取Final Test补资料。
