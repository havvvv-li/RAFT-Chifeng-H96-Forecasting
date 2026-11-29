# WP17-R1 V1.0.1｜RAFT重新进入主线决策门

本文件只决定是否值得另行设计Cold-aware RAFT协议，不授权训练或模型工程。

必须回答：Train是否有多个不同日期、非重叠历史过程；Power/天气/Calendar/WP17状态能否找到合理候选；相似Key的未来联合功率Value是否一致；Top-K是否相对lag96、E0、Random和Key-Value mismatch显示描述性价值。

D7-WP17为主低温过程视角（480×8状态序列，Train-only尺度，固定等权距离）；D7-WP14为历史对照（原20维温度摘要）。两者分别与D6比较，不叠加。若D7-WP17改变候选且Value更一致，才支持WP17状态序列有Key增量；若仅D7-WP14有效，不得宣称WP17状态序列有效；若Key相似但Value分歧大，说明状态匹配不足以保证能源响应迁移。

SUPPORT_PRESENT：HISTORY_DISJOINT存在多个非重叠日期/过程案例；D7-WP17相对D6有可解释候选变化；Value目标相关一致；检索-only相对负对照有描述性价值。只建议另行设计Cold-aware RAFT协议。

SUPPORT_CONDITIONAL：仅部分目标/状态有支持，或支持主要依赖Oracle天气/近期历史重叠；只建议目标专属、带回退设计。

SUPPORT_INSUFFICIENT：候选不足、Top-K由重叠窗口主导、Key相似但Value冲突，或检索-only不优于负对照；暂缓拟合。

七个Query不是七个独立事件；Cold-Val五日为一个过程；Aux两日不是普通天气验证；Oracle天气不是业务NWP；一次审计不能证明跨年/跨事件泛化。即使SUPPORT_PRESENT，也不自动授权工程、Fit或Test。