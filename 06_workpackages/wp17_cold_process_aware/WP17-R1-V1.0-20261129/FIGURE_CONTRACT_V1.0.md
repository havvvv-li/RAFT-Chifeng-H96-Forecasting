# WP17-R1 V1.0｜科研图件合同

所有真实图件只可来自已授权开发域和本工作包真实诊断输出；不得用合成图替代正式结果。脚本与训练/推理解耦。合成验收图显式标记SYNTHETIC。

| Figure ID | 科研问题 | 必须包含 |
|---|---|---|
| R1-F01 | 固定Checkpoint状态Probe | T*单变量与Z的Train-only拟合/Val表现，八维状态逐通道 |
| R1-F02 | 状态表征轨迹 | T*/I/C24/C48/R24/R72/D/U与Z时间序列，区分Cold-Val/Aux |
| R1-F03 | 条件路径严格关闭 | BASE/Q_OFF/FILM_OFF/QF_OFF预测差异，按Wind/PV/Load与日期 |
| R1-F04 | 条件路径影响分解 | 每日Bias²、CenteredMSE、Ramp、幅值/峰谷变化 |
| R1-F05 | 12月14日Load失配 | 真值、E0/D/D+S/W、严格干预预测，日均水平和去均值动态误差 |
| R1-F06 | Attention真实滞后 | 目标×Lead×日期的历史lag分布、尺度质量、token enrichment |
| R1-F07 | 状态—误差关联 | Train阈值分层的各目标MAE/nMSE/Bias/CenteredMSE及样本量 |
| R1-F08 | Train候选支持时间线 | D0/D6/D7 Top-K候选日期、Value日期、冷事件段和重叠 |
| R1-F09 | Top-K候选Value一致性 | 风光荷Top-K候选Value轨迹、均值与分歧 |
| R1-F10 | 检索-only价值 | Top-K、lag96、E0、Random、Key-Value mismatch对照 |
| R1-F11 | Load下降响应支持 | 候选Load Value的谷值、向下Ramp、边界跳变和查询后评价 |
| R1-F12 | RAFT重入证据 | 目标专属候选支持、Value质量、多样性与限制摘要 |

图件纪律：
1. Checkpoint图同时保留两个Seed及C/V槽，不只展示最好Seed。
2. 完整覆盖七个Val Query；Cold五日与Aux两日明确分组。
3. 12月14日可以作为预先指定困难日期单独放大，但不得只展示该日代替全域结果。
4. Attention图标注Token数180/45/8及每Token enrichment，不能只看尺度总质量。
5. Top-K图显示候选日期/时间与窗口重叠；相邻stride=1窗口不能画成多个独立历史事件。
6. 所有图注明数据域、Checkpoint、Seed、Oracle天气条件、指标定义和单位；未认证单位不填写。
7. FIGURE_MANIFEST包含source_result_paths、source_commit、script_path、config_path、checkpoint、domain、date、target、figure_type、output_paths、status。
8. Final Test不生成图。