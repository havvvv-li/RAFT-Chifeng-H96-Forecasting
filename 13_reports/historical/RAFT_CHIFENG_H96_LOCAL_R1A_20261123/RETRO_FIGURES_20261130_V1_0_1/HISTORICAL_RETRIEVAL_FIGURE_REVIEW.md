# HRET 历史检索精选四图 V1.0.1：执行与科研审阅报告

Task ID: RAFT-HISTORICAL-RETRIEVAL-FIGURES-V1.0.1-20261130
Input Commit: cdf7170c6e5ff04139afa1efaceaed48bc46d64a
Branch: main；实际工作区 D:/codex code/RAFT-Chifeng-H96-Forecasting
状态：FIGURES_COMPLETE。F01/F02使用合同允许的时间足迹/指标回退版；无未完成的必需图件。

## 四图及精选理由
F01选WP10 Uni-PV、Cold-Val、2022-11-28、period1原Top20。完整[key_start,value_end)而非仅Key段去重，原rank-first贪心实际为1/4/5/9/18。图保留全部20候选，五对象高亮；没有重算相似度、搜索或重排Top-K。五个不重叠窗口不等于五个独立天气事件。

F02展示WP14 D4-PV daylight检索-only价值，109有效白天点，D0/D4/NC1 Random/NC2 Key–Value mismatch五指标并列。三日聚合RMSE从219.6475到179.4824，约下降18.29%；MAE191.0743→155.0101、日内相关.8911→.9307、差分相关.7265→.7470、Ramp MAE23.4821→19.3681。11-28正向案例优先，但11-29/30逐日RMSE反向结果全部保留。D4含future Oracle Weather，这不是端到端H96模型收益，也不是实际业务NWP预测验证。功率绝对单位未在本批源表认证，图中只标power units，不擅自标MW。

F03同一WP14 D4-PV三日支持机制：reference dates=8/6/7、mean overlap约.3164/.3517/.3681、adjacent pairs14/16/14、effective neighbors约19.9963/19.9991/19.9976。11-28覆盖更多参考日期且重叠较低，对应F02正向展示日。这是内部支持结构的相关证据，不是因果证明，近20的有效邻居不意味着20个独立历史过程。

F04是不同历史实验WP10 Multi，三日×三目标共9记录；PV主强调。11-30 PV weighted Value future correlation .9487，与Wind−.6410对照；Key score与未来Value一致性字段严格区分。候选Value dispersion不是预测置信区间；本图不能归因于D4。

## 完整负面证据与边界
D4-PV不是逐日RMSE全胜：

|日期|D0 RMSE|D4 RMSE|
|---|---:|---:|
|2022-11-28|318.98013786348486|197.38030262304017|
|2022-11-29|145.6144860705|179.87473756463743|
|2022-11-30|142.46743207510758|158.55756154062001|

D4-Wind支持集中（下表），其低动态质量不能由PV正例覆盖；完整已注册指标仍保留在绑定的RETRIEVAL_VIEW_RESULTS/NEGATIVE_CONTROLS/VALUE_METRICS和VALUE_TRACKING原CSV中，源路径与SHA见SOURCE_SHA_AUDIT.json。D4-Load没有归档行，属于证据缺失，不补造面板。

|日期|参考日期数|足迹重叠|相邻候选|
|---|---:|---:|---:|
|2022-11-28|1|0.991421568627451|19|
|2022-11-29|2|0.991421568627451|19|
|2022-11-30|2|0.991421568627451|19|

WP15-A B2-PV仅作独立辅助证据，非D4机制；其有效邻居、重叠连通分量、相位与shape相关见WP15A_INDEPENDENT_SUPPORT.csv，下表保留全部Cold-Val B1/B2目标结果。内部依赖/shape相关不能替代正式B0总体选择结论；旧WP14正式结果B0总体胜B1/B2，不能将PV支持证据升级为端到端胜出。

Both archived domains are explicitly labeled below; Ordinary Val rows are independent context.

|domain|arm|target|effective_n|distinct_dates|overlap_components|shape_corr|
|---|---|---|---:|---:|---:|---:|
|Cold-Val|B1|Load|19.51508806698962|3.0|2.0|0.6679023919084223|
|Cold-Val|B1|PV|19.51508806698962|3.0|2.0|0.9416530904030961|
|Cold-Val|B1|Wind|19.51508806698962|3.0|2.0|0.4044863237010986|
|Cold-Val|B2|Load|19.51508806698962|3.0|2.0|0.6679023919084223|
|Cold-Val|B2|PV|19.99760725595585|7.0|4.333333333333333|0.9796421189845032|
|Cold-Val|B2|Wind|19.993387856263404|1.6666666666666667|1.0|0.0482164657180133|
|Ordinary Val|B1|Load|19.726082045922514|5.269607843137255|3.2598039215686274|0.26878446429590835|
|Ordinary Val|B1|PV|19.726082045922514|5.269607843137255|3.2598039215686274|0.9540645909441207|
|Ordinary Val|B1|Wind|19.726082045922514|5.269607843137255|3.2598039215686274|0.08450523101875011|
|Ordinary Val|B2|Load|19.726082045922514|5.269607843137255|3.2598039215686274|0.26878446429590835|
|Ordinary Val|B2|PV|19.99607702272794|7.990196078431373|4.563725490196078|0.9693002535763988|
|Ordinary Val|B2|Wind|19.99098029106575|2.127450980392157|1.5343137254901962|0.2179690456694979|

## 工程验收与资产
八个绑定文件（七份CSV及已存在LFS文件）SHA全PASS；原始文件未修改。精确筛选行数F01=20、selected=5，F02=4聚合+6日指标，F03=3，F04=9。独立合成数据覆盖完整足迹边界、半开区间接触、原rank优先、空筛选报错、图例、四图PNG/SVG输出及300dpi。四张真实图均已人工视觉检查，图注/图例/轴标可读，F01图例移至图面上方以避免遮挡rank18。最初F02聚合断言发现两个源表均含NC记录；修正为D0/D4取View表、NC1/NC2取Controls表，避免重复，不改变任何值。相关脚本、合成测试和源SHA均归档。

RAW_TRAJECTORY_ASSET_AUDIT.md与LOCAL_NPZ_HEADER_AUDIT.json说明本地三NPZ的SHA/keys/shapes/日期覆盖和候选映射限制，以及已存在WP14 LFS元数据表。没有自动下载LFS，没有伪造Query/Key曲线。输出四张真实PNG300dpi+SVG；合成图独立放09_tests，均标SYNTHETIC。FIGURE_MANIFEST.csv记录脚本SHA、源Commit/SHA、图件SHA、案例身份和精选原因。完整绘图输入子表可直接复算展示值。

Fit/training/forward/backward/optimizer update/retrieval recomputation/Final Test access全部0；Final Test SEALED。未启动、不等待WP17-R1，未修改冻结实验或其他任务；原未跟踪OWNER.json保留不动。此报告为历史证据展示，不新增科研设计或稳定增益主张。输出Commit以实际Git归档回执为准；远端逐文件核验后返回。
