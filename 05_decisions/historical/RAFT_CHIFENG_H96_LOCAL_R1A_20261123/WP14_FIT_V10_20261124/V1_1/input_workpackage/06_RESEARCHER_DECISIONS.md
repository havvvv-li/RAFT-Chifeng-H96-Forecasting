# V1.1 研究者决策记录

本工作包将以下决策写入Codex执行合同：

1. 接受目标专属多尺度融合：B1/B2保留P=1/2/4完整检索和每尺度独立投影，在最终求和前增加Wind/PV/Load独立尺度权重。
2. 采用 `alpha=3*softmax(logits)`、logits零初始化，以保证初始融合严格退化为V1.0原始求和。
3. B1/B2使用相同尺度融合模块；不为每个目标复制完整投影矩阵。
4. 当前B2的检索范围固定为Wind/PV D4、Load D0。历史天气与日历只作为共同预测上下文；连续低温状态不进入当前检索。
5. Layer A历史结果不因V1.1改写。D4/D0选择只按Ordinary冻结规则解释；Cold一次性确认不重做配置搜索。
6. 白天负PV采用Phys-v1派生版本，保留Phys-v1夜间掩码，只把中央代理太阳高度>0°且PV<0的点归零；命名 `Phys-v1.1-PVday0`。不得覆盖Phys-v1，也不得直接采用Phys-v2 provisional。
7. 目标版本切换后必须更新受影响Ordinary Query、Layer A和WP11冻结基线推理；Cold目标与Query必须验证不变。
8. V10中D4-MS的PV白天Ramp退化必须保留为风险证据。它是未训练等权Value参考，不等同于V1.1训练模型；正式后以严格Ordinary非劣化门槛验证。
9. Ordinary非劣化门槛为1.05，明确包含PV有效白天Ramp MAE。
10. 正式拟合仍为9项，不增加种子/Epoch/网格。Codex只准备唯一运行命令，不执行。
