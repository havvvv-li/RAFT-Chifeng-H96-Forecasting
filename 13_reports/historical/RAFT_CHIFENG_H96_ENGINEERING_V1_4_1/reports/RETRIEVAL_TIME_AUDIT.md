# WP2 全量检索时间审计

候选 k 为 Train 内的连续整数槽 0…N−1，Key=[k,k+L)，Value=[k+L,k+L+96)，N=25248−L−96+1。四种 L 的候选在 Uni 三种通道和 Multi 共用同一组时间索引。每候选的三处时间边界列于 MEMORY_BANK_INDEX.csv。

固定 Commit Retrieval.py 的 Train 屏蔽先构造整数区间 [q−(L+96)+1, q+(L+96)−1]，截到 Train 候选边界并去掉重复边界项。与半开足迹 [q,q+L+96) 和 [k,k+L+96) 的交集完全相同。q 必须是 Query 的真实起点槽，不能传每日样本的下标。

audit/build_indices.py 穷举 32,785,801 个 Query–候选组合。对每个组合分别计算 Key–Query、Value–Query、Key–Target、Value–Target 的交集，并证明 Train 上四者的并集逐项等于官方掩码。审计表记录各数量、掩码起止候选和实际可检索数，可按候选表重建每对判定。全 Train 不按起报截断，允许不相交的后续 Train 候选，这一点按 V1.4.1 保留。

Ordinary/Cold-Val 查询使用 Train-only 库和官方不加训练掩码的验证路径。验证初期可以出现候选与历史 Query 观测重叠，这些点已在起报时可用。验证目标和任何候选 Key/Value 的重叠计数均为零。Cold-Val 交叠核验仅用协议时间轴。

