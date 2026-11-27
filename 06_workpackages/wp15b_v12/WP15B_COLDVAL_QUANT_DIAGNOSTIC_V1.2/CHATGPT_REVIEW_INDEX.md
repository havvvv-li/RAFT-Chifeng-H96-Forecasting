# WP15-B V1.2.1 ChatGPT Review Index

Codex执行完成后填入真实路径、SHA256、字节数和输出Commit，不得填虚构占位值。

| Asset | Canonical path | What it answers | Schema |
|---|---|---|---|
| Results summary | Codex填入 | 核心发现、限制和科研判断 | Markdown |
| 10 formal NPZ | Codex填入 | 完整正式预测和数值证据 | NPZ member manifest给出成员名/shape/dtype |
| Pointwise CSV | Codex填入 | 逐点误差独立复算 | 14,400行及字段说明 |
| Metrics long table | Codex填入 | Fit/Arm/Seed/target/day各指标 | Long format；沿用冻结METRIC_SPEC |
| Run manifest | Codex填入 | 运行身份、协议、配置、Seed、源码Commit | 每Fit一行 |
| Selected checkpoints | Codex填入 | 官方模型复用 | 最小必要集合 |
| Core figures | Codex填入 | Lead/误差/振幅/相位/Ramp/逐日诊断 | PNG；关联脚本和源SHA |
| Source/config/environment | Codex填入 | 独立复现 | 精确命令和依赖版本 |
| Artifact/SHA manifest | Codex填入 | 完整性和来源 | SHA256 per canonical asset |

ChatGPT按此索引读取和复算。不得改动冻结指标口径；保留Fit/Arm/Seed/target/day身份；区分事实结果和解释；不得访问Final Test。未填入真实路径和SHA前不得验收完成。
