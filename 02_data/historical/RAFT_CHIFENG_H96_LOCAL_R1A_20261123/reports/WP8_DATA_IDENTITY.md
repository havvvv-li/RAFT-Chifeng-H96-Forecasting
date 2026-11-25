# WP8 开发数据身份

## 可复核的现物

Train/Ordinary 使用历史 Pilot 的 CHIFENG_TRAIN_ORDINARY_VAL_NATIVE.npz。只读程序以随包清单所列哈希核对现有文件，并重新验证 263+68 日、31,776 个 15 分钟时间戳、形状 [331,96,3]、通道 Wind/PV/Load、有限值及原分区标志。首尾是北京时间 2022-01-01 00:00 和 2022-11-27 23:45；Train 最后一个时刻为 09-20 23:45。该容器不含 Cold-Val 三日。

已核验 ONLY 2022-01-01 至 2022-11-30 的历史开发期 DAILY_CROSS_LABELS.csv。该范围由 2026-11-11 报告和生成脚本界定。本轮 SHA256 匹配历史清单，334 个自然日连续且唯一。单独字段 cold_label 为 ECF，gb_trigger_history 结合 gb_valid 为 GB；未知保持未知。交叉汇总字段和并集不用作研究输入或标签。两个逻辑标签角色可绑定同一已核验的开发资产指纹。

- ECF 来源为 2026-11-06 正式 ECF-B2，CHIFENG、T05-Train；历史报告确认阈值 −14.68887663816525°C。其历史诊断划分不覆盖或改写 RAFT 冻结划分。全年源 CSV 与版本配对 CSV 仅抄录历史清单指纹。
- GB 采用 GB/T 20484—2017 历史工作簿的日级终止日触发，历史包登记 2026-11-11。基于前日 15:00 至当日 14:00 的气象日最低温，开发评价按触发终止日与自然日对齐。身份文件保存历史包、工作簿和日标签成员哈希；未打开全年标签。未重新识别标签或调整阈值。

## Cold-Val 与历史物理标签

已重哈希 COLD_VAL_DATA_IDENTITY.json 元数据（stage_a_evaluation_v3）。它记录索引 [31776,32064)、2022-11-28 00:00 至 11-30 23:45，288 个连续点，历史视图为 Phys，引用 E1 Phys 预测输入容器及 E0 的三日真值来源。它同时含有历史 F2 切分描述，该描述不是 RAFT 的训练范围。现场确认 Pilot 的 REAL_PV_PHYS_DEVELOPMENT.npz 文件存在、大小 1,947,074 字节。报表中的 7dce… 为历史清单哈希，本轮未读该文件。E0 POINTWISE.csv 的 70ca… 也只来自元数据记录。

历史 POPT src/h96_data.py 中 label_phys 复制三通道功率，仅对 night=True 的 PV 目标归零，Wind/Load 及白天 PV 原样。历史 O4 审计建立 night 等于太阳高度角 ≤ −3°。predict-side project 则额外将非夜间负 PV 截到 0，属于预测后处理，不能视为标签变换。历史 POPT 显式比较 power[:-3] 与 label_phys(native, mask[:-3])，从而只证明历史开发重叠区的变换关系；它没有断言 native 原值与 Phys 相等，也没有通过该等式证实最后三日。历史站点掩码资产哈希只作为来源证据。WP8 不自动应用 mask、裁剪、重新计算太阳高度角，或把 Phys 当作 native。

## 完成正式目标绑定所需的单独批准

推荐先由研究者冻结目标口径，再批准以下最小读取。已定位的 Phys 容器全路径为 D:/codex code/ECF_GITHUB_REPOSITORY/repository/runs/CHIFENG_H96_DAYAHEAD_PILOT_PRODUCTION_READY/data/REAL_PV_PHYS_DEVELOPMENT.npz。直接比对之前，无法活体验证 Cold-Val 实际资产字节和目标变换。

| 所需资产 | 用途和最小范围 | 风险、保护 |
|---|---|---|
| 既有 Pilot 的 data/REAL_PV_PHYS_DEVELOPMENT.npz | 只读 SHA256；批准后限定研究输出给出 2022-11-28–30 的 time、values 第一至第三列、mask、alt 的结构和逐步核验结果。若要复核重叠期变换，才检查 01-01–11-27 重叠区的 native 与 Phys 差异计数。 | 压缩 NPZ 的成员解压及整文件哈希可能在内存触及全部 334 日的开发容器字节。只记录范围、哈希和聚合差异，禁止输出逐点功率、模型预测或训练。 |
| 若选 native，需研究者提供独立 288 行 Cold-Val 原生功率导出及清单 | 仅 11-28 00:00 至 11-30 23:45 的时间戳和 Wind/PV/Load，核对与批准的 Phys 轨迹和夜间规则的差异。 | 当前 metadata 证明历史 Phys 候选，不能据此恢复 raw PV。源全年表可能同时包含 Final Test，任务拒绝打开，优先要求已隔离导出。 |
| 如选 Phys 而授权验证边界必须是独立角色，需同视图的两份已隔离、单独哈希的开发导出 | Train/Ordinary 与 Cold 角色分别绑定其研究者确认的数据版本及区间。完整容器只作只读身份核验来源。 | 防止 loader 为审计以外的任务同时读两个区间。禁止把不同处理口径拼接到同一正式评估。 |

截至 WP8 未读 Cold-Val 真值，未使用任何此前其他项目的许可作为本研究许可。Final Test 与全年封存标签保持关闭。所有指纹来源和本轮核验等级见 audit/WP8_DATA_IDENTITY.csv。

