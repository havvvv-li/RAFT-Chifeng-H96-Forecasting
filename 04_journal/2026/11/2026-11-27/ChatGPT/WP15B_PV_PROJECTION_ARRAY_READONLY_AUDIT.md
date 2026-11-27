# 2026-11-27 | ChatGPT | WP15-B PV投影数组只读读取审计

输入Commit：`1ba2f0c7d9b72a1fd56564b82968779ddf9e474e`

研究者批准仅读取10个WP15-B V1.2 NPZ中的`C/Cold-Val/nonnegative.npy`和`C/Cold-Val/night_projected.npy`。

执行结果：
- GitHub main中10/10 NPZ存在。
- 原NPZ_MEMBER_MANIFEST对指定20个成员的content_read均为False。
- 通过GitHub connector读取NPZ二进制并在内存中解析；10/10 NPZ成功，20/20指定数组shape=(5,96,3)。
- 严格未读取同包其他NPZ成员。
- 10 Fit共4800个PV预测位置，nonnegative到night_projected有590个正值被清零，占12.29%；所有nonnegative/night_projected PV值均无负值。
- E1 Seed42/3407新增清零分别36/187，显示输出对Seed的敏感性；清零数量不代表预测精度。

未读取raw/truth/day/night/dates，故本轮不报告精度、日照分区或Ramp改善结论。若需完成配对精度复算，应另行批准读取上述5个C/Cold-Val成员。无模型前向、Fit、数据写入或Final Test访问。

完整审计：`11_reviews/2026-11-27_CHATGPT_WP15B_PV_PROJECTION_ARRAY_READONLY_AUDIT.md`。
