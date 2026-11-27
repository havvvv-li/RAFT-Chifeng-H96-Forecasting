# 2026-11-27 | ChatGPT | 目标差异化动态建模与PV物理约束复核

## 输入锚点
`4ee73fef1c1bdd032f5d35918095160fe5b16171`

## 本轮工作
1. 纠正上一轮展示错误：此前五个通用图片缩略图不是实验图；真实五张PNG的GitHub路径已核验。
2. 读取WP14 V1.1.2 PV物理目标冻结文件、PV分区审计、V1.2数据构建源码、DevelopmentInput、训练Campaign与WP15-B协议。
3. 核验WP14/WP15-B正式训练使用清洗后的PV历史输入和目标；Native原始数据负值/夜间非零问题已在后续Phys版本处理。
4. 区分模型raw输出与nonnegative/night_projected后处理：当前训练损失和Checkpoint选择仍用raw；投影数组存在但V1.2.1定量复核未读取。
5. 提出Load、Wind、PV三种目标专属动态模块与分阶段实验建议。

## 科研判断
- WP14 V1.1.2使用Phys-v1.1-PVnonneg；WP15-B V1.2使用Phys-V3.1开发物理数据。不能将这两批正式Fit描述为直接使用未清洗Native PV。
- WP15-B PV训练目标/历史输入清洁，但模型raw输出训练损失和Checkpoint选择未受PV物理投影约束；post-fit已有nonnegative/night_projected。
- 当前PV夜间raw伪Ramp是模型头输出诊断，不是清洗数据集标签违规。应先获准读取已有投影数组复算，再决定新Fit。
- 目标专属方案：Load局部多尺度动态残差；Wind多尺度天气条件动态与实际峰值/转折相位；PV物理约束输出与日照/过渡区动态。
- 候选第一批3个单机制×2 Seed=6 Fit；未冻结、未授权。

## 科研边界
无新Fit、推理、预测；无Final Test读取。V3.1、WP15-B E0选择及历史结果均不改写。
完整报告：`11_reviews/2026-11-27_CHATGPT_TARGET_SPECIFIC_DYNAMIC_MODELING_AND_PV_PHYSICS_REVIEW.md`。
