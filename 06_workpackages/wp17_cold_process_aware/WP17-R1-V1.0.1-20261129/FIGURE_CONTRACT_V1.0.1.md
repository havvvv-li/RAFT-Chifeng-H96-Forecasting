# WP17-R1 V1.0.1｜科研图件合同

图件仅来自获授权开发域真实诊断输出。绘图与计算分离；合成图标记SYNTHETIC。完整保留双Seed、C/V槽和七个Query。

| Figure | 科研问题 | 必须包含 |
|---|---|---|
| R1-F01 | 历史轨迹Probe | T*、S_t、Z_t、S_t+Z_t四组输入；24个历史温度描述量；5折OOF；6h/24h/48h/72h分组 |
| R1-F02 | 状态表征轨迹 | T*/I/C24/C48/R24/R72/D/U、Z轨迹；Cold-Val/Aux分开 |
| R1-F03 | 严格条件路径关闭 | BASE/Q_OFF/FILM_OFF/QF_OFF和三类块错位 |
| R1-F04 | 条件路径误差分解 | 每日Bias²、CenteredMSE、Ramp、幅值/峰谷变化 |
| R1-F05 | 12月14日Load失配 | 真值、E0/D/D+S/W与严格干预；日均水平、谷值、去均值动态误差 |
| R1-F06 | Attention真实滞后 | 目标×Lead×日期历史lag、尺度质量、per-token enrichment |
| R1-F07 | 状态—误差关联 | Train阈值分层MAE/nMSE/Bias/CenteredMSE及样本量 |
| R1-F08 | Train候选支持时间线 | D0/D6/D7-WP17/D7-WP14 Top-K日期、Value日期、候选池、窗口重叠 |
| R1-F09 | Top-K Value一致性 | 风光荷候选Value轨迹、均值、分歧；两个D7分开 |
| R1-F10 | 检索-only价值 | Top-K、lag96、E0、Random、Key-Value mismatch |
| R1-F11 | Load下降响应支持 | 候选Load Value谷值、向下Ramp、边界跳变和锁定后评价 |
| R1-F12 | RAFT重入证据 | 目标专属候选支持、Value质量、多样性、D7增量与限制 |

图件纪律：Checkpoint图保留双Seed及C/V；覆盖七个Query；12月14日可放大但不能替代全域；Attention标注180/45/8 tokens和per-token enrichment；Top-K显示时间足迹重叠；D7-WP17展示历史384槽/未来96槽分解但主排序仍用固定总距离；D7-WP14单独展示20维摘要；图注注明数据域、Checkpoint、Seed、Oracle条件、指标定义和单位；Final Test不生成图。FIGURE_MANIFEST记录source_result_paths、source_commit、script/config、checkpoint、domain/date/target、figure_type、output_paths和status。