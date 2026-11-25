# 数据与评价边界

- 数据版本：`Phys-v1.1-PVnonneg`
- Train：2022-01-01—09-20
- Ordinary Val：2022-09-21—11-27
- Cold-Val：2022-11-28—11-30（一个连续低温过程）
- Final Test：2022-12-01—12-31（SEALED）

## 评价职责
- Cold-Val：有限低温开发选择域，可用于C Checkpoint及预注册E1—E4候选比较。
- Ordinary Val：O Checkpoint及1.05非劣化保护，不再是唯一主排序目标。
- Cold-Test：最终冻结后按冻结ECF-B2标签从Final Test分层的一次性低温评价。
- Final Test总体结果：同一次最终评价报告，不得用于选择。

## PV边界
只使用Phys-v1.1-PVnonneg及原夜间掩码。不得增加代理太阳高度角掩码；不得删除非夜间正值或过渡功率。保存raw、非负投影和夜间投影结果。
