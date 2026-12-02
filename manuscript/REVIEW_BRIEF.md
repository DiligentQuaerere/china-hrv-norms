# 审阅简报（给小肥龙的二审说明）

**对象**：`manuscript/manuscript.md` 第二稿（按你第一轮批注全面重写）。

## 你第一轮意见的处理对账

| 你的批注 | 处理 |
| --- | --- |
| 纳入口径（武汉 7.8% DM、香港 4/33 合并症） | 主人选 **b 路**：数据不动，标题改「Chinese Adult Cohorts」，摘要/方法/局限全部改为 cohorts 口径并如实披露健康筛查异质性（Methods §2.1 写明 Feng 7.8% DM 原文验证、§2.4/§4.4 补未注册与无 ROB 声明）。去掉武汉的复算结果（44.85/36.62、Older 层 186 人）已记录为口径决策依据 |
| §3.1 计数错误 | 已改：23 ECG + 1 PPG；12 仰/11 坐/1 未注明（严格 5-min：20/1、9/11/1）；删「1997–2026 recruitment window」糊涂句 |
| §3.5 LF/HF k 混写 | 已改：仓库 `04` 新增 `re_n` 列（RE 估计实际 N），渲染器与稿件全部改用「进入估计的 k/N」（LF/HF 主层 k=13, N=5,795） |
| §3.4 区间重叠 | 已改：并列报告 Wald 与 HKSJ（0.72–1.49 vs 1.24–3.42，重叠），删「non-overlapping」暗示检验的写法，声明未做正式组间检验、不做交感解释 |
| §3.2 标准 nu | 已核实 Aimaier 原表 55.9+48.0=103.9（绝对功率缺失无法验分母），`nu_scale_standard` 改 False；核验层 k=4, N=157（LFnu 56.68 / HFnu 43.30）标 exploratory；**对比表撤下 nu 行**；稿件不再做 nu vs Nunan 比较 |
| Kendall τ 名称 | 保留数值，改名「exploratory Kendall rank correlation between study means and their estimated sampling variances」；稿件/README/METHODOLOGY 均注明非经典 Begg–Mazumdar（中心化+重定标，已核 R `meta` 源码 `TE.s=(TE−TE.common)/sqrt(seTE²−seTE.common²)`）。Egger 判定句式改为「未达到显著性阈值」；τ 方向解读补「亦可由较大组内 SD 驱动，成因不可裁决」 |
| 队列层 vs 个体层语言 | 已删：intrinsically / inflates false-positive alerts / sympathetic-balance shift / mandatory 全部重写为队列层表述；年龄斜率标注「不可外推至个体轨迹」 |
| P5–P95 定位 | 已改「model-estimated, exploratory percentiles」；仓库 CSV 删个体预警规则列（`screening_flag_rule` → `band_type=model_estimated_exploratory_percentiles`）；README 表头删 Low/High Alert；「30–50 人」改为「可检查采集流程」，不再宣称可验证 P5 覆盖率 |
| 结构/英文/卖点 | 摘要重写（首尾突出公开审计轨迹）；Intro 缩短；smoke alarm / non-negotiable / publication-grade / 「第一个」全部删除或弱化；Zeng 2014 改为「仅解释协议差异，不作互证」；Methods 补 §2.4 自动化披露（AI 辅助构建+作者复核+日志公开；未注册；无 ROB；CI 的 XML 验证依赖本地缓存且为抽查） |
| 新标题与摘要结尾 | 采用你拟的方向（标题照用；摘要结尾三点：开放可审计数据集 / 协议特异比较 / 模型百分位须先验证） |

## 仓库同步改动（二审可查）

- `03`: Aimaier `nu_scale_standard=False` + notes 补记
- `04`: nu 层改 flag 驱动（层名 `Strict_5min_StandardNuScale`，k=4）；`re_n` 新列；bands 删 `screening_flag_rule` 改 `band_type`
- `06`: 敏感性表用 k_with_sd/re_n；对比表撤 nu 行；bands 表头删 Alert；pubbias 表头 Begg→Kendall
- README 双语：cohorts 口径、nu 撤下、体位措辞、Kendall 改名、参考带声明
- METHODOLOGY：§2 口径+披露段、§3.6 nu、§4 Kendall（含源码公式）、§5
- 9 测试全绿

## 请二审重点看

1. 稿件新 §2.1/§4.4 的「健康异质性」披露是否充分、措辞是否仍有过头处
2. 重写后是否还残留任何队列层→个体层的推断语言
3. 摘要与结论的强度是否与证据规模匹配（k≈20 的荟萃）
4. 英文语言二次润色
5. 仓库侧改动有无新引入的不一致
