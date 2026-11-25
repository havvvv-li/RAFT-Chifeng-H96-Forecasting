# WP5 R2 消融模块定位

> WP0–WP7 历史基线。R2-C、type1 和授权预检的当前状态见 [WP8 集中收尾](WP8_REPORT.md)。

src/raft.py 的 RAFT 构造器只接受完整、B、D、F、I 配置。模型 state_dict 的局部、检索及头部键随对应消融变化。src/plan.py 返回复用 A/H、无拟合 C 或需拟合的 B/D/F/I；R2_CONFIGS.yaml 对 C 指明单轨迹定义待确认。direct_retrieval 暴露各尺度直接 H96 轨迹。候选随机选择和 Value 错配仅通过合成接口传入显式 CPU 随机生成器，没有加入训练任务调度。

