# Codex WP0—WP7阶段交付报告模板

## 1. 状态声明
- 当前状态：
- 正式训练是否启动：必须为NO
- 真实样本预测是否执行：必须为NO
- Cold-Val是否用于反复选型：必须为NO
- 2022年12月Final Test是否访问：必须为NO

## 2. 工作区与资产
- 工作区根目录：
- Git分支/Commit/dirty状态：
- 数据文件/manifest：
- H96 Query索引：
- 功率通道顺序：
- ECF/GB冻结标签：
- 环境与GPU：
- 缺失资料：

## 3. 论文与官方源码
- 论文全文/附录阅读状态：
- 官方仓库Commit：
- LICENSE：
- 依赖：
- 关键源文件：
- 论文—代码映射：
- 源码偏差：

## 4. RAFT方法审计
- 多尺度：
- Offset：
- Pearson：
- Top-m/Softmax：
- Value加权：
- Uni/Multi：
- 预测头：
- 训练重叠屏蔽：

## 5. H96时间接口
- H96查询定义：
- L=96/192/336/720合法样本数：
- stride-1候选数：
- 候选Key/Value边界：
- Train-only检索库：
- 绝对时间索引映射：
- 泄漏/边界检查：

## 6. Test访问合规改造
- 原官方Test读取点：
- 本地移除位置：
- 是否改变RAFT算法：必须为否
- 自动化测试证据：

## 7. Uni/Multi接口
- Uni三个单目标接口：
- Multi三通道共享检索：
- 张量形状：
- 参数量：

## 8. R1/R2配置草案
- L配置：
- Top-m配置：
- batch/epoch：
- 学习率来源：
- 随机种子待冻结项：
- R2消融配置：

## 9. 合成数据测试
- 形状：
- 前向/反向：
- Pearson/Top-m：
- 多尺度：
- 候选索引：
- 训练屏蔽：
- 保存/加载：
- Final Test保护：

## 10. 资源估计
- 检索库大小：
- 相似度矩阵/分块计算：
- 内存/显存：
- 预计预计算成本：
- 预计训练成本：

## 11. 研究者审批事项
按优先级列出所有必须由研究者决定的问题。

## 12. 最终状态
`PREPARATION COMPLETE / R1-R2 TRAINING NOT AUTHORIZED / DECEMBER FINAL TEST SEALED`
