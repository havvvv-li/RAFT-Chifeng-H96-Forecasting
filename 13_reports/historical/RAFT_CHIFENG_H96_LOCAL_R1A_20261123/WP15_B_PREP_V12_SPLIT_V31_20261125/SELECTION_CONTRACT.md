# V/C 冷主选及同 Seed E0 保护

每轮 raw Val 推理只需一次。V 取 7 日全域、C 取其中前 5 日，均按新 Train SD 的等权 normalized MSE 取最早严格最低点。两槽、LAST、优化器、CPU 和 CUDA RNG 均随原子事务保存。最终各槽交叉评价 Val、Cold-Val、Val-Aux。

两项 E0 必须先完成并验证 C 预测、真值、日期、掩码和尺度。候选的 7 日 raw C 与同 Seed E0 逐一比较，三目标 MAE、RMSE、Ramp MAE 共九项，PV 白天三项，共十二项。E0 参考为零直接按等式门槛处理。两个 Seed 都全通过才有资格。合格者按 C 槽五日 raw normalized MSE 的双 Seed 均值升序；同分 E0 优先，再按组名。E0 无效时阻断选择。双 Seed 样本标准差、原始值、逐日配对、门槛、物理投影、机制方向和 Cold 曲线随实际 Fit 生成。

五天只构成连续留出日期，Ordinary 长期样本外性能及 Cold-Test 事件独立性仍未经验证。Val-Aux 按冻结台账排除 ECF 分层。
