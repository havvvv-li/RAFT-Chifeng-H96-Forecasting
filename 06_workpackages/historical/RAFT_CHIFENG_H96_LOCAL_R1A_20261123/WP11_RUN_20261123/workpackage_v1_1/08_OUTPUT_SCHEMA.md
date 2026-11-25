# WP11-RUN 结果包输出结构与科研审阅要求

建议输出根目录：`WP11_RUN_20261123/`

```text
WP11_RUN_20261123/
├── START_HERE.md
├── WP11_RUN_PROTOCOL_V1.0.md
├── WP11_RUNNER_IMPLEMENTATION_AUDIT.md
├── REAL_TRAIN_DRYRUN_REPORT.md
├── DRYRUN_MODE_RESULTS.csv
├── DRYRUN_WEIGHT_IDENTITY.csv
├── TRAIN_RETRIEVAL_PRECOMPUTE_PROFILE.csv
├── RAW_INDEX_ALIGNMENT_TEST.csv
├── WP11_RUNNER_TEST_REPORT.md
├── FIT_ID_WHITELIST_TEST.csv
├── WP11_FIRST_BATCH_12_FIT_RESULTS.csv
├── TRAIN_STEP_LOG.csv
├── EPOCH_LOG.csv
├── CHECKPOINT_METRICS.csv
├── DAILY_METRICS.csv
├── PREDICTIONS_ORDINARY.csv
├── PREDICTIONS_COLD.csv
├── ECF_GB_STRATIFIED_RESULTS.csv
├── RAMP_AND_PV_DAY_NIGHT_RESULTS.csv
├── R1A_VS_WP11_STRIDE1_COMPARISON.md
├── LAG96_BASELINE_COMPARISON.md
├── RESOURCE_AND_RUNTIME_ACTUAL.csv
├── DISPATCH_AUDIT.csv
├── FAILED_OR_SKIPPED_TASKS.csv
├── DATA_ACCESS_AUDIT.csv
├── FINAL_TEST_ZERO_ACCESS_ATTESTATION.md
├── CHECKPOINT_SHA256.csv
├── SHA256_MANIFEST.txt
└── fits/
    └── <fit_id>/
        ├── checkpoint/
        │   ├── O.pt
        │   ├── C.pt
        │   └── final.pt
        ├── fit_summary.json
        ├── step_log.csv
        ├── epoch_log.csv
        ├── predictions_ordinary/
        └── predictions_cold/
```

## 必须回答的科研问题

1. 训练 Loss 是否随 Epoch 下降？不同 LR 是否出现不收敛、震荡或数值爆炸？
2. 训练更新次数是否确实为每 Epoch 764、每 Fit 7,640？
3. R1-A 的 80 次更新与本批 7,640 次更新之间，预测表现是否明显变化？
4. 同一模式三个 seed 是否稳定？
5. Wind、PV、Load 的 Ordinary 与 Cold 指标分别如何？
6. Multi 是否优于对应 Uni，还是存在目标间干扰？
7. 是否超过同日期、同 Phys 口径的 lag96 Seasonal Naive？
8. 光伏白天/夜间表现如何，是否保留白天负值的原有口径？
9. Ramp 指标是否改善？
10. O/C/Final 的最佳 Epoch 是否一致？C 路线是否存在明显的单一过程选择偏差？

## 报告约束

- 所有正式评价必须使用相同 Phys 目标和相同日期。
- 与 R1-A 比较时按相同模式、相同 Seed、相同 L720、相同 LR=1e-4 对齐。
- 与 lag96 比较时沿用 WP9 已核验结果或明确记录同口径复算。
- Cold-Val 三天是一个连续过程，不是三个独立寒潮事件。
- ECF-B2 为主要寒潮评价口径，GB 为辅助口径；标签不作为模型输入。
- 任何 Cold-Val 选择性指标必须明确标注为开发期结果，不是独立测试成绩。
- Final Test 不出现任何指标、曲线、预测文件或源荷值。
