# WP15-B V1.2 Cold-Val只读定量诊断工作包

- Task ID：`WP15B-COLDVAL-QUANT-DIAGNOSTIC-20261127`
- Status：`AUTHORIZED_LOCAL_READ_ONLY / NOT_YET_EXECUTED`
- Input main HEAD：`8ff38c1ed067f64c0b5265eeb7abf37840ed0076`
- Branch：`main`
- Protocol：WP15-B V1.2 + SPLIT V3.1 + V1.2 Dual-Seed Addendum（冻结）
- Decision：[授权决策](../../../05_decisions/2026-11-27_WP15B_COLDVAL_QUANT_DIAGNOSTIC_AUTHORIZATION_V1.0.md)
- Task：[Codex完整任务书](CODEX_TASK.md)
- Inputs：[10项NPZ身份与SHA清单](INPUT_ASSET_MANIFEST.csv)
- Final Test：`SEALED`

## 本轮研究目的

对已有正式预测做Cold-Val定量误差诊断，回答：
1. 误差主要来自整体水平偏差还是去均值后的形状误差？
2. 是否存在振幅收缩、峰谷时移和Lead区间差异？
3. 风光荷日内Ramp及高Ramp尾部捕获表现如何？
4. E1–E4相对同Seed E0的局部作用是否跨Seed一致？
5. 既有视觉审阅的“负荷最突出、风电其次、光伏日周期较好”是否得到定量支持？

## 角色与流程

ChatGPT制定指标/方案并在Codex完成后审阅；Codex本机只读读取、实现脚本、合成测试、计算、绘图、脱敏和归档；GitHub main保存工作包、合法代码和脱敏派生结果。Codex完成后，当前ChatGPT对话直接读取GitHub结果继续审阅，不需要另开新对话，也不需要重复上传原始数组。

## 工作顺序

1. 同步最新main并核对输入HEAD；若有新提交，安全合并，不reset/force push。
2. 只读核验10个源NPZ路径、字节数、SHA、ZIP成员名和NPY header。
3. 只实现读取授权的C/Cold-Val成员的独立分析器；不得批量加载NPZ所有键。
4. 实现指标与绘图脚本，先用合成数据完成单元测试。
5. 仅在合成测试通过后执行真实Cold-Val只读计算。
6. 本机真实曲线PDF与共享聚合指标图严格分离。
7. 逐文件审查共享CSV/JSON/Markdown/PNG，确保不含逐点载荷。
8. 提交结果、Codex日志、回执，更新HANDOFF/状态/CHANGELOG并远端回读。

当前状态：工作包已准备并发布；本机NPZ尚未读取，诊断尚未执行。无新Fit/预测/推理授权；Final Test SEALED。
