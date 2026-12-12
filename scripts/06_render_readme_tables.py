"""Step 6: Auto-render Markdown summary tables into README.md and README_zh.md from processed CSVs.

Prevents documentation drift by replacing content between explicit HTML comment
markers with exact values formatted directly from data/processed/*.csv.
"""

from __future__ import annotations

import re
from pathlib import Path
import pandas as pd

ROOT = Path(__file__).resolve().parents[1]
PROC = ROOT / "data" / "processed"


def fmt_num(val, digits: int = 2) -> str:
    if pd.isna(val):
        return "—"
    return f"{float(val):.{digits}f}"


def fmt_ci(ci_str: str) -> str:
    if pd.isna(ci_str) or not str(ci_str).strip():
        return "—"
    parts = str(ci_str).split("-")
    # Handle negative numbers gracefully by splitting on '-' only when two floats
    m = re.match(r"^\s*(-?\d+(?:\.\d+)?)-(-?\d+(?:\.\d+)?)\s*$", str(ci_str))
    if not m:
        return str(ci_str)
    return f"{float(m.group(1)):.2f}–{float(m.group(2)):.2f}"


def render_comparison_table(lang: str) -> str:
    comp = pd.read_csv(PROC / "comparison_vs_nunan2010.csv")
    # Normalized units (LFnu/HFnu) are excluded from the headline comparison: the two
    # largest contributors report unverifiable denominators (Wang 2026 sum=83.55,
    # Aimaier 2022 sum=103.9), so the nu-vs-Nunan comparison is withdrawn (exploratory
    # values remain in comparison_vs_nunan2010.csv and the StandardNuScale layer).
    comp = comp[~comp["metric"].isin(["LF_nu", "HF_nu"])]
    metric_names = {
        "RR_mean": "Mean RR",
        "SDNN": "**SDNN**",
        "RMSSD": "**RMSSD**",
        "LF": "LF",
        "HF": "HF",
        "LF_HF": "**LF/HF**",
    }
    if lang == "en":
        header = (
            "| Metric | Unit | Nunan (2010) Mean ± SD (Range) | China 5-min k (N) | "
            "China Unweighted Mean ± SD | China RE Mean (DL 95% CI) | HKSJ 95% CI | "
            "China N-Weighted | Δ RE vs. Nunan | Young (<30 y) | Older (≥50 y) |"
        )
    else:
        header = (
            "| 指标 | 单位 | Nunan (2010) 均值±SD (范围) | 中国 5-min 篇数 (N) | "
            "中国无权均值±SD | 中国 RE 均值 (DL 95% CI) | HKSJ 95% CI | "
            "样本量加权均值 | RE 相对 Nunan 偏移 | 青年均值层 (<30) | 中老年层 (≥50) |"
        )
    sep = "| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |"
    lines = [header, sep]
    for _, r in comp.iterrows():
        m = metric_names.get(r["metric"], r["metric"])
        n_mu = f"{r['nunan_mean']:.1f}" if r["metric"] == "LF_HF" else f"{r['nunan_mean']:.0f}"
        n_sd = f"{r['nunan_sd']:.1f}" if r["metric"] == "LF_HF" else f"{r['nunan_sd']:.0f}"
        n_rng = str(r["nunan_range"]).replace(".0", "").replace("-", "–")
        unit = r["unit"].replace("ms2", "ms²")
        re_str = f"**{r['china_re_mean']:.2f}**" if r["metric"] in {"SDNN", "RMSSD", "LF_HF"} else f"{r['china_re_mean']:.2f}"
        pct_str = f"{r['pct_diff_re_vs_nunan']:+.1f}%"
        if r["metric"] in {"SDNN", "RMSSD", "LF", "HF", "LF_HF"}:
            pct_str = f"**{pct_str}**"
        lines.append(
            f"| {m} | {unit} | {n_mu} ± {n_sd} ({n_rng}) | {int(r['china_5min_k'])} ({int(r['china_5min_n']):,}) | "
            f"{r['china_unweighted_mean']:.2f} ± {r['china_unweighted_sd']:.2f} | "
            f"{re_str} ({fmt_ci(r['china_re_95ci'])}) | {fmt_ci(r['china_hksj_95ci'])} | "
            f"{r['china_n_weighted_mean']:.2f} | {pct_str} | "
            f"{fmt_num(r['china_young_re_mean'])} | {fmt_num(r['china_older_re_mean'])} |"
        )
    return "\n".join(lines)


def render_bands_table(lang: str) -> str:
    bands = pd.read_csv(PROC / "screening_reference_bands.csv")
    strata_order = [
        ("Young (<30)", "Young Cohort-Mean (<30 y)", "青年队列均龄层 (<30 岁)"),
        ("Middle (30-49)", "Middle Cohort-Mean (30–49 y)", "中青年队列均龄层 (30–49 岁)"),
        ("Older (>=50)", "Older Cohort-Mean (≥50 y)", "中老年队列均龄层 (≥50 岁)"),
        ("Supine", "Posture: Supine (5-min)", "分体位：仰卧位 (5-min)"),
        ("Seated", "Posture: Seated (5-min)", "分体位：坐姿 (5-min)"),
    ]
    if lang == "en":
        header = "| Stratum | Metric | RE Mean | P5 | P10 | Core Band (P25–P75) | P90 |"
    else:
        header = "| 分层口径 | 指标 | RE 均值 | P5 | P10 | 核心带 (P25–P75) | P90 |"
    sep = "| --- | --- | --- | --- | --- | --- | --- |"
    lines = [header, sep]
    for key, en_lbl, zh_lbl in strata_order:
        lbl = en_lbl if lang == "en" else zh_lbl
        for m, m_lbl in [("SDNN", "SDNN (ms)"), ("RMSSD", "RMSSD (ms)"), ("LF_HF", "LF/HF")]:
            sub = bands[(bands["age_stratum"] == key) & (bands["metric"] == m)]
            if len(sub) == 0:
                continue
            r = sub.iloc[0]
            p5 = f"**{r['P5']:.2f}**" if m != "LF_HF" else f"{r['P5']:.2f}"
            p90 = f"**{r['P90']:.2f}**" if m == "LF_HF" else f"{r['P90']:.2f}"
            lines.append(
                f"| {lbl} | {m_lbl} | {r['re_pooled_mean']:.2f} | {p5} | {r['P10']:.2f} | "
                f"{r['P25']:.2f}–{r['P75']:.2f} | {p90} |"
            )
    return "\n".join(lines)


def render_sensitivity_table(lang: str) -> str:
    sens = pd.read_csv(PROC / "sensitivity_analyses.csv")
    reincl_path = PROC / "sensitivity_plausibility_reinclusion.csv"
    if reincl_path.exists():
        sens = pd.concat([sens, pd.read_csv(reincl_path)], ignore_index=True)
    # Leave-one-out rows are collapsed to a min–max row below; its other subsets are listed like the rest.
    loo_prefix = "Strict_5min_LeaveOneOut_"
    loo_path = PROC / "sensitivity_leave_one_out.csv"
    loo = pd.read_csv(loo_path) if loo_path.exists() else pd.DataFrame()
    if not loo.empty:
        sens = pd.concat([sens, loo[~loo["subset"].str.startswith(loo_prefix)]], ignore_index=True)
    overall = pd.read_csv(PROC / "pooled_norms_overall.csv")
    base = overall[overall["subset"] == "China_Strict_5min"].set_index("metric")

    rows_spec = [
        ("China_Strict_5min", "Primary: Strict 5-min (All)", "主分析：严格 5-min 全部"),
        ("Strict_5min_ECG_only", "ECG-only (exclude PPG)", "仅 ECG（剔除 PPG）"),
        ("Strict_5min_LeaveTwoLargestOut", "Leave-two-largest-out (no Anqing/Wuhan)", "剔除最大两队列（安庆/武汉）"),
        ("Strict_5min_OriginalMeanOnly_NoLuoWan", "Original Mean±SD only (no Luo–Wan)", "仅原始 Mean±SD（不做中位数转换）"),
        ("Strict_5min_StandardNuScale", "Excluding cohorts with flagged nu values", "排除 nu 值被标记的队列"),
        (
            "Strict_5min_Plus_AllOutsideBounds",
            "Primary + 3 cohorts excluded outside plausibility bounds (Kong 2026, Wang 2015, Zhang 2025)",
            "主分析＋越出生理界限被排除的 3 个队列（Kong 2026、Wang 2015、Zhang 2025）",
        ),
        ("Strict_5min_SmallCohorts_n_lt_500", "Cohorts with n < 500 only", "仅 n < 500 的队列"),
        ("Strict_5min_Without_BothTianjin", "Without both Tianjin reports (Geng 2022a/b)", "去掉天津两篇（Geng 2022a/b）"),
    ]
    if lang == "en":
        header = "| Sensitivity Layer | SDNN (ms) | RMSSD (ms) | LF/HF (ratio) | LFnu (nu) | HFnu (nu) |"
    else:
        header = "| 敏感性分析层 | SDNN (ms) | RMSSD (ms) | LF/HF (比值) | LFnu (nu) | HFnu (nu) |"
    sep = "| --- | --- | --- | --- | --- | --- |"
    lines = [header, sep]

    for key, en_lbl, zh_lbl in rows_spec:
        lbl = en_lbl if lang == "en" else zh_lbl
        src = base if key == "China_Strict_5min" else sens[sens["subset"] == key].set_index("metric")
        cells = []
        for m in ["SDNN", "RMSSD", "LF_HF", "LF_nu", "HF_nu"]:
            if m in src.index:
                r = src.loc[m]
                cells.append(f"{r['re_pooled_mean']:.2f} (k={int(r['k_with_sd'])}, N={int(r['re_n']):,})")
            else:
                cells.append("—")
        lines.append(f"| {lbl} | " + " | ".join(cells) + " |")

    if not loo.empty:
        loo_only = loo[loo["subset"].str.startswith(loo_prefix)]
        cells = []
        for m in ["SDNN", "RMSSD", "LF_HF", "LF_nu", "HF_nu"]:
            vals = loo_only.loc[loo_only["metric"] == m, "re_pooled_mean"].dropna()
            cells.append(f"{vals.min():.2f}–{vals.max():.2f}" if len(vals) else "—")
        lbl = "Leave-one-cohort-out (min–max)" if lang == "en" else "逐队列留一法（最小–最大）"
        lines.append(f"| {lbl} | " + " | ".join(cells) + " |")
    return "\n".join(lines)


def fmt_p(p: float) -> str:
    return "<0.001" if p < 0.001 else f"{p:.3f}"


def render_pubbias_table(lang: str) -> str:
    pb = pd.read_csv(PROC / "publication_bias.csv")
    rows_spec = [
        ("Strict_5min_All", "Primary: all studies with SD (incl. Luo–Wan)", "主层：全部有 SD 研究（含 Luo–Wan 转换）"),
        ("Strict_5min_OriginalMeanOnly_NoLuoWan", "Sensitivity: original Mean±SD/SE only", "敏感层：仅原始 Mean±SD/SE"),
    ]
    if lang == "en":
        header = "| Layer | Metric | k | Egger β₀ | p (OLS) | p (HC3) | Kendall τ | Kendall p | Egger verdict | Power |"
    else:
        header = "| 层 | 指标 | k | Egger β₀ | p (OLS) | p (HC3) | Kendall τ | Kendall p | Egger 判定 | 功效 |"
    sep = "| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |"
    lines = [header, sep]
    for key, en_lbl, zh_lbl in rows_spec:
        lbl = en_lbl if lang == "en" else zh_lbl
        sub = pb[pb["subset"] == key]
        for m in ["SDNN", "RMSSD", "pNN50", "TP", "LF", "HF", "LF_HF"]:
            r = sub[sub["metric"] == m]
            if len(r) == 0:
                continue
            r = r.iloc[0]
            disp = "LF/HF" if m == "LF_HF" else m
            p_ols = float(r["egger_p_ols"])
            p_hc3 = float(r["egger_p_hc3"])
            p_ols_str = fmt_p(p_ols)
            p_hc3_str = fmt_p(p_hc3)
            if p_hc3 < 0.05:
                p_hc3_str = f"**{p_hc3_str}**"
            verdict = str(r["egger_verdict"]).replace("_", " ")
            power = str(r["power_note"]).replace("_", " ")
            lines.append(
                f"| {lbl} | {disp} | {int(r['k_studies'])} | {float(r['egger_intercept']):.3f} | {p_ols_str} | {p_hc3_str} | "
                f"{float(r['begg_tau']):.3f} | {fmt_p(float(r['begg_p']))} | {verdict} | {power} |"
            )
    return "\n".join(lines)


def replace_block(text: str, marker: str, content: str) -> str:
    pattern = re.compile(
        rf"(<!-- AUTO:{marker}:START -->).*?(<!-- AUTO:{marker}:END -->)",
        re.S,
    )
    if not pattern.search(text):
        raise ValueError(f"Marker AUTO:{marker} not found in target README.")
    return pattern.sub(rf"\1\n{content}\n\2", text)


def main() -> None:
    for fname, lang in [("README.md", "en"), ("README_zh.md", "zh")]:
        fp = ROOT / fname
        txt = fp.read_text(encoding="utf-8")
        txt = replace_block(txt, "COMPARISON_TABLE", render_comparison_table(lang))
        txt = replace_block(txt, "SENSITIVITY_TABLE", render_sensitivity_table(lang))
        txt = replace_block(txt, "PUBBIAS_TABLE", render_pubbias_table(lang))
        txt = replace_block(txt, "BANDS_TABLE", render_bands_table(lang))
        fp.write_text(txt, encoding="utf-8")
        print(f"Synced auto-rendered tables in {fname}")


if __name__ == "__main__":
    main()
