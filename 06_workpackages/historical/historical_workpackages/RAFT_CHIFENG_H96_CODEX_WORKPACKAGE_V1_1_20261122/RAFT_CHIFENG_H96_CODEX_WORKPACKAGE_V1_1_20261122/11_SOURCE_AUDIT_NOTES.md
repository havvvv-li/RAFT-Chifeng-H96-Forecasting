# RAFT论文与官方源码初步核验记录

**核验日期：2026-11-22**  
**注意：** 本文件是工作包制作阶段对公开论文和源码的初步核验。Codex仍须在固定Commit上进行完整本地审计并记录行号、文件哈希和运行环境。

## 1. 论文身份

Sungwon Han, Seungeon Lee, Meeyoung Cha, Sercan O Arik, Jinsung Yoon.
“Retrieval Augmented Time Series Forecasting.”
Proceedings of the 42nd International Conference on Machine Learning, PMLR 267:21774–21797, 2025.

- PMLR页面：https://proceedings.mlr.press/v267/han25d.html
- arXiv全文：https://arxiv.org/abs/2505.04163
- 正文与附录A—G均可从arXiv HTML/正式PDF阅读。

## 2. 官方仓库身份与固定版本

- 仓库：https://github.com/archon159/RAFT
- README明确称其为论文官方PyTorch实现，并说明基于Time-Series-Library构建。
- 核验Commit：`bfe2320f5d719d1e2a024330de3410b370bbb2a9`
- Commit日期：2025-05-12
- LICENSE：MIT
- README环境提示：Python 3.9.13、NumPy 1.24.3、PyTorch 1.10.0、tqdm 4.65.0。
- 当前main历史显示11个Commit；不要使用浮动main代替固定Commit。

## 3. 关键源码位置（Codex须在固定Commit复核）

| 文件 | 关键内容 |
|---|---|
| `layers/Retrieval.py` | 候选库、平均池化多尺度、Offset、Pearson、训练屏蔽、Top-m Softmax、Value聚合 |
| `models/RAFT.py` | 输入分支、检索投影、最终预测头、Uni/Multi通道参数 |
| `exp/exp_long_term_forecasting.py` | 训练/验证/测试数据装载、检索预计算、逐Epoch评估 |
| `data_provider/data_loader.py` | 滑动样本索引、seq_len/pred_len窗口 |
| `run.py` | 默认参数和训练后测试调用 |
| `LICENSE` | MIT许可 |

## 4. 原文机制与代码核验重点

### 4.1 候选Key-Value
论文第3.2节定义Key长度L、后续Value长度F，候选窗口stride=1，候选数为`T-(L+F)+1`。论文说明训练阶段需排除与Query重叠的Key候选。

### 4.2 多尺度
论文与代码默认使用平均池化周期{1,2,4}。源码中`period_num=[16,8,4,2,1]`，当`n_period=3`时选取{4,2,1}，集合与论文一致。

### 4.3 Offset
Query、Key和Value按各自末端值进行Offset处理；最终预测恢复Query末端水平。R2关闭Offset时应明确同时关闭Query/Key/Value相关处理及末端恢复。

### 4.4 Pearson与多变量共享检索
代码将多尺度后的时间维和通道维展平，再中心化并L2归一化后计算矩阵乘积，等价于对展平向量计算Pearson相关。RAFT-Multi因此对所有通道共享一组检索邻居/权重，不能描述为每个目标独立检索。

### 4.5 Top-m和Value加权
代码对Top-m相似度除以temperature后Softmax，再对对应Offset后的Value加权求和。论文默认温度τ=0.1；Top-m按验证集选择，论文/代码候选值包括1、5、10、20。

### 4.6 预测头
源码包含：
- `linear_x`: L→H；
- 每个尺度一个检索投影`Linear(H/p→H)`；
- 多尺度检索投影求和；
- 输入分支和检索分支沿预测时间维拼接；
- `linear_pred`: 2H→H；
- 加回Query末端Offset。

## 5. 训练期重叠屏蔽

官方`Retrieval.py`的训练分支基于Query样本index构造屏蔽索引。代码使用长度`2*(seq_len+pred_len)-1`的局部范围，并对边界裁剪后屏蔽。Codex必须在固定Commit上逐行复核并用合成索引测试，不能仅按论文文字把它缩窄为Query输入窗口本身。

## 6. 官方代码Test访问风险

初步源码核验发现：
1. `Exp_Long_Term_Forecast._build_model()`获取train、val、test数据并传给`model.prepare_dataset(train,val,test)`；
2. `RAFT.Model.prepare_dataset()`分别预计算train、valid、test retrieval；
3. `train()`每个Epoch执行`self.vali(test_data,test_loader,criterion)`，打印Test loss；
4. `run.py`在训练结束后调用`exp.test(setting)`。

本项目2022年12月Final Test必须封存，因此不能原样运行官方runner。允许只对本地训练/评价执行器做合规改造：移除Test数据加载、Test检索预计算、逐Epoch Test loss和自动Test调用。RAFT检索算法、模型结构和预测头必须保持不变；每处执行器改动必须记录diff。

## 7. 论文参数与训练设置

论文实验设置：
- 多尺度周期{1,2,4}；
- 温度τ=0.1；
- batch size=32；
- lookback L候选{96,192,336,720}；
- Top-m候选{1,5,10,20}；
- 学习率通过验证集网格选择；
- 论文结果使用三个随机种子平均。

官方`run.py`默认：
- `seq_len=96`
- `pred_len=96`
- `n_period=3`
- `topm=20`
- `train_epochs=10`
- `batch_size=32`
- `learning_rate=1e-4`
- `seed=0`

本研究已接受batch32/epochs10作为正式复现起始基线，并要求逐Epoch收敛诊断。不得因觉得10轮少而擅自扩展训练预算。

## 8. H96任务适配的关键差异

官方Time-Series-Library数据加载器通常按滑动样本索引产生每个时间位置的预测Query。赤峰任务是每个目标日一个H96日前Query。因此：
- H96 Query按日级起报构造；
- 候选Key-Value仍按15min连续时间轴stride=1构造；
- Query索引与候选索引必须通过原始绝对时间戳映射；
- 不得将日级Query index直接用于15min候选库；
- 不能为了保持官方数据加载器的样本频率而把H96任务改成每15min预测一次。

这属于H96数据接口适配，不是对RAFT检索机制的简化。

## 9. 公开来源
- 论文PMLR：https://proceedings.mlr.press/v267/han25d.html
- 论文arXiv全文：https://arxiv.org/abs/2505.04163
- 官方GitHub：https://github.com/archon159/RAFT
- 固定Commit：https://github.com/archon159/RAFT/commit/bfe2320f5d719d1e2a024330de3410b370bbb2a9
