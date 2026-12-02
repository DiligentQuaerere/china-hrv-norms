"""Step 5: Generate publication-grade figures (300 DPI PNG) for China-HRV-Norms.

Figures produced in figures/:
1. fig1_prisma_flow.png          - PRISMA 2020 study selection flow diagram
2. fig2_china_vs_nunan2010.png   - Chinese 5-min baseline vs Nunan et al. (2010)
3. fig3_forest_sdnn_rmssd.png    - Dual forest plot of SDNN and RMSSD (strict 5-min)
4. fig4_age_posture_trends.png   - Age meta-regression bubbles & Supine vs Seated effect
5. fig5_screening_bands.png      - Age-stratified anomaly screening reference bands
6. fig6_publication_bias_funnel.png - Funnel plots (SDNN & RMSSD) with Egger / Begg-Mazumdar results
"""

from __future__ import annotations

import json
import math
from pathlib import Path
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import matplotlib.patches as patches
import numpy as np
import pandas as pd
from scipy.stats import t as t_dist

ROOT = Path(__file__).resolve().parents[1]
EXT_DIR = ROOT / "data" / "extracted"
PROC_DIR = ROOT / "data" / "processed"
FIG_DIR = ROOT / "figures"
FIG_DIR.mkdir(parents=True, exist_ok=True)

plt.rcParams.update(
    {
        "font.family": "DejaVu Sans",
        "font.size": 10,
        "axes.titlesize": 12,
        "axes.titleweight": "bold",
        "axes.labelsize": 10.5,
        "axes.spines.top": False,
        "axes.spines.right": False,
        "figure.dpi": 300,
        "savefig.dpi": 300,
        "savefig.bbox": "tight",
    }
)

C_NAVY = "#1F3A5F"
C_TEAL = "#2A9D8F"
C_CORAL = "#E76F51"
C_GOLD = "#E9C46A"
C_SLATE = "#6C757D"
C_LIGHT = "#F4F6F9"


def make_fig1_prisma() -> None:
    prisma = json.loads((EXT_DIR / "prisma_counts.json").read_text(encoding="utf-8"))
    fig, ax = plt.subplots(figsize=(10.5, 7.6))
    ax.set_xlim(0, 10)
    ax.set_ylim(0, 10)
    ax.axis("off")

    def box(x, y, w, h, text, fc="#FFFFFF", ec=C_NAVY, lw=1.6, bold_first=True, fs=8.7):
        rect = patches.FancyBboxPatch(
            (x, y), w, h, boxstyle="round,pad=0.12,rounding_size=0.12",
            facecolor=fc, edgecolor=ec, linewidth=lw,
        )
        ax.add_patch(rect)
        ax.text(
            x + w / 2, y + h / 2, text,
            ha="center", va="center", fontsize=fs, color="#1A1A1A",
            linespacing=1.35,
        )

    def arrow(x1, y1, x2, y2):
        ax.annotate(
            "", xy=(x2, y2), xytext=(x1, y1),
            arrowprops=dict(arrowstyle="-|>", color=C_NAVY, lw=1.4),
        )

    ax.text(
        5.0, 9.65, "PRISMA 2020 Flow Diagram: Chinese Short-Term Resting HRV Baseline (2010–2026)",
        ha="center", va="center", fontsize=12.5, fontweight="bold", color=C_NAVY,
    )

    # Identification
    box(
        0.5, 8.1, 4.4, 1.15,
        f"Records identified via PubMed Central\n"
        f"(5 structured queries, 2010–2026)\n"
        f"Total hits: n = {prisma['records_identified_sum']}  |  Unique after deduplication: n = {prisma['unique_records_screened']}",
        fc="#EBF2FA",
    )
    # Title screen
    box(
        0.5, 6.45, 4.4, 1.05,
        f"Title & metadata screening\n"
        f"Records screened: n = {prisma['unique_records_screened']}\n"
        f"Passed to full-text XML retrieval: n = {prisma['fulltext_xml_assessed']}",
        fc="#FFFFFF",
    )
    t_brk = prisma["title_exclusion_breakdown"]
    box(
        5.55, 6.4, 4.0, 1.15,
        f"Excluded at title screen (n = {prisma['excluded_at_title_screen']})\n"
        f"• Reviews / protocols: {t_brk.get('review_or_protocol', 0)}\n"
        f"• Non-adult / pediatric: {t_brk.get('non_adult_population', 0)}\n"
        f"• 24-h / Holter: {t_brk.get('title_indicates_24h_or_holter', 0)}  • Athletes/Animal: {t_brk.get('elite_athletes', 0) + t_brk.get('animal_study', 0)}",
        fc="#FFF5F2", ec=C_CORAL,
    )

    # Full-text XML filter
    xml_ok = prisma["fulltext_xml_assessed"] - prisma["auto_fulltext_exclusion_breakdown"].get("xml_unavailable_oa_restricted", 0) - prisma["auto_fulltext_exclusion_breakdown"].get("network_fetch_failed_after_retries", 0)
    xml_pct = 100.0 * xml_ok / max(prisma["fulltext_xml_assessed"], 1)
    box(
        0.5, 4.65, 4.4, 1.15,
        f"Automated JATS Full-Text XML Assessment\n"
        f"XMLs retrieved & parsed: n = {xml_ok} / {prisma['fulltext_xml_assessed']} ({xml_pct:.0f}%)\n"
        f"China affil + 5-min protocol + HRV tables: n = {prisma['manual_table_verification_assessed']}",
        fc="#FFFFFF",
    )
    f_brk = prisma["auto_fulltext_exclusion_breakdown"]
    box(
        5.55, 4.65, 4.0, 1.15,
        f"Excluded at automated XML filter (n = {prisma['excluded_at_auto_fulltext']})\n"
        f"• No HRV data table in XML: {f_brk.get('no_hrv_table_in_xml', 0)}\n"
        f"• Non-Chinese affiliation: {f_brk.get('non_china_affiliation', 0)}\n"
        f"• No 5-min short-term protocol: {f_brk.get('no_5min_short_term_protocol', 0)}",
        fc="#FFF5F2", ec=C_CORAL,
    )

    # Manual verification
    box(
        0.5, 2.7, 4.4, 1.25,
        f"Manual Full-Text & Verbatim Table Verification\n"
        f"Candidates audited against Nunan (2010) criteria:\n"
        f"n = {prisma['manual_table_verification_assessed']}\n"
        f"(Population health, posture, duration, units, duplicates)",
        fc="#FFFFFF",
    )
    box(
        5.55, 2.55, 4.0, 1.5,
        f"Excluded at manual verification (n = {prisma['excluded_at_manual_verification']})\n"
        f"• Patients/subclinical/obese only (no healthy arm)\n"
        f"• 24-h Holter, sleep-only, or task/exercise-only\n"
        f"• Regression/correlation/definition tables only\n"
        f"• Log-only linear scales, <3-min, or non-Chinese DB",
        fc="#FFF5F2", ec=C_CORAL,
    )

    # Included
    box(
        0.5, 0.35, 9.05, 1.55,
        f"Studies Included in Quantitative Synthesis (2010–2026)\n"
        f"All Short-Term Resting (5–10 min): k = {prisma['studies_included_total']} independent cohorts  |  Total N = {prisma['participants_total']:,} healthy Chinese adults\n"
        f"Primary Analysis — Strict 5-Min Resting: k = {prisma['studies_included_strict_5min']} cohorts, N = {prisma['participants_strict_5min']:,} "
        f"(ECG: {prisma['strict_5min_ecg_studies']} studies, N = {prisma['strict_5min_ecg_n']:,}; PPG: {prisma['strict_5min_ppg_studies']} study, N = {prisma['strict_5min_ppg_n']:,})\n"
        f"Sensitivity Stratum (7–10 min supine rest): k = {prisma['studies_included_7_to_10min']} cohorts, N = {prisma['participants_total'] - prisma['participants_strict_5min']} adults",
        fc="#E6F5F3", ec=C_TEAL, lw=2.0,
    )

    # Arrows
    arrow(2.7, 8.1, 2.7, 7.62)
    arrow(4.95, 6.97, 5.5, 6.97)
    arrow(2.7, 6.45, 2.7, 5.92)
    arrow(4.95, 5.22, 5.5, 5.22)
    arrow(2.7, 4.65, 2.7, 4.08)
    arrow(4.95, 3.32, 5.5, 3.32)
    arrow(2.7, 2.7, 2.7, 2.02)

    fig.savefig(FIG_DIR / "fig1_prisma_flow.png")
    plt.close(fig)


def make_fig2_vs_nunan() -> None:
    comp = pd.read_csv(PROC_DIR / "comparison_vs_nunan2010.csv")
    fig, axes = plt.subplots(1, 2, figsize=(13.2, 5.6), gridspec_kw={"width_ratios": [1.05, 1.25]})

    # Left panel: % difference of Chinese Strict 5-min RE Pooled Mean vs Nunan 2010
    ax = axes[0]
    order = ["HF", "LF_HF", "LF", "RMSSD", "SDNN", "RR_mean", "LF_nu", "HF_nu"]
    sub = comp.set_index("metric").loc[order].reset_index()
    labels = ["HF (ms²)", "LF/HF", "LF (ms²)", "RMSSD (ms)", "SDNN (ms)", "Mean RR (ms)", "LF (nu)", "HF (nu)"]
    y = np.arange(len(sub))
    vals = sub["pct_diff_re_vs_nunan"].to_numpy()
    colors = [C_CORAL if v < -10 else (C_TEAL if v > 5 else C_NAVY) for v in vals]

    ax.axvline(0, color="#333333", lw=1.2, ls="--")
    ax.hlines(y, 0, vals, color=colors, lw=3.0, alpha=0.85)
    ax.scatter(vals, y, color=colors, s=80, zorder=3)
    for yi, v in zip(y, vals):
        offset = 2.5 if v >= 0 else -2.5
        ha = "left" if v >= 0 else "right"
        ax.text(v + offset, yi, f"{v:+.1f}%", va="center", ha=ha, fontsize=9.2, fontweight="bold", color="#222222")

    ax.set_yticks(y)
    ax.set_yticklabels(labels)
    ax.set_xlim(-68, 25)
    ax.set_xlabel("Relative Difference vs. Nunan et al. (2010) (%)")
    ax.set_title("A. Chinese 5-min RE Pooled Mean vs. Nunan (2010)")
    ax.grid(axis="x", alpha=0.25, ls=":")

    # Right panel: Multi-metric normalized ratio (Nunan = 100%) across Age Strata
    ax2 = axes[1]
    key_m = ["SDNN", "RMSSD", "LF", "HF", "LF_HF"]
    key_lbl = ["SDNN\n(ms)", "RMSSD\n(ms)", "LF\n(ms²)", "HF\n(ms²)", "LF/HF\n(ratio)"]
    sub2 = comp.set_index("metric").loc[key_m]
    x = np.arange(len(key_m))
    w = 0.24

    cn_all = 100.0 * sub2["china_re_mean"] / sub2["nunan_mean"]
    cn_yng = 100.0 * sub2["china_young_re_mean"] / sub2["nunan_mean"]
    cn_old = 100.0 * sub2["china_older_re_mean"] / sub2["nunan_mean"]

    ax2.axhline(100.0, color="#222222", lw=1.4, ls="--", label="Nunan et al. (2010) = 100%")
    b1 = ax2.bar(x - w, cn_yng, width=w, color=C_TEAL, label="China Young (<30 y)")
    b2 = ax2.bar(x, cn_all, width=w, color=C_NAVY, label="China All Adults (5-min)")
    b3 = ax2.bar(x + w, cn_old, width=w, color=C_CORAL, label="China Older (≥50 y)")

    for bars, raw_series in [(b1, sub2["china_young_re_mean"]), (b2, sub2["china_re_mean"]), (b3, sub2["china_older_re_mean"])]:
        for rect, rv in zip(bars, raw_series):
            h = rect.get_height()
            if not np.isnan(h):
                txt = f"{rv:.0f}" if rv >= 20 else f"{rv:.2f}"
                ax2.text(
                    rect.get_x() + rect.get_width() / 2, h + 2.4, txt,
                    ha="center", va="bottom", fontsize=7.8,
                    bbox=dict(facecolor="white", edgecolor="none", pad=0.6, alpha=0.85),
                )

    ax2.set_xticks(x)
    ax2.set_xticklabels(key_lbl)
    ax2.set_ylim(0, 138)
    ax2.set_ylabel("% of Nunan et al. (2010) Mean")
    ax2.set_title("B. Age-Stratified Chinese Baselines Relative to Nunan (2010)")
    ax2.legend(frameon=False, fontsize=8.8, loc="upper right")
    ax2.grid(axis="y", alpha=0.25, ls=":")

    fig.suptitle("Chinese Short-Term (5-min) HRV Baseline vs. Western Reference (Nunan et al., 2010)", fontsize=13.5, fontweight="bold", y=1.02)
    fig.savefig(FIG_DIR / "fig2_china_vs_nunan2010.png")
    plt.close(fig)


def make_fig3_forest() -> None:
    df = pd.read_csv(EXT_DIR / "china_hrv_studies.csv")
    overall = pd.read_csv(PROC_DIR / "pooled_norms_overall.csv")
    nunan = pd.read_csv(EXT_DIR / "nunan_2010_reference.csv").set_index("metric")

    strict = df[df["strict_5min"] == True].sort_values("age_mean", ascending=True).reset_index(drop=True)
    re_5 = overall[overall["subset"] == "China_Strict_5min"].set_index("metric")

    fig, axes = plt.subplots(1, 2, figsize=(14.2, 8.6), sharey=True)

    for ax, metric, title in [
        (axes[0], "SDNN", "SDNN (ms) — Strict 5-min Resting"),
        (axes[1], "RMSSD", "RMSSD (ms) — Strict 5-min Resting"),
    ]:
        m_col, s_col = f"{metric}_mean", f"{metric}_sd"
        y_pos = np.arange(len(strict))[::-1] + 2

        ci_lows, ci_highs = [], []
        for idx, row in strict.iterrows():
            mu, sd, n = row[m_col], row[s_col], row["n"]
            if pd.isna(mu) or pd.isna(sd):
                continue
            se = sd / math.sqrt(n)
            tcrit = float(t_dist.ppf(0.975, df=max(int(n) - 1, 1)))
            ci_lows.append(mu - tcrit * se)
            ci_highs.append(mu + tcrit * se)

        x_lo = max(0.0, math.floor((min(ci_lows) - 5.0) / 5.0) * 5.0)
        x_hi = math.ceil((max(ci_highs) + 22.0) / 5.0) * 5.0
        xlim = (x_lo, x_hi)

        for idx, row in strict.iterrows():
            yi = y_pos[idx]
            mu = row[m_col]
            sd = row[s_col]
            n = row["n"]
            if pd.isna(mu) or pd.isna(sd):
                continue
            se = sd / math.sqrt(n)
            tcrit = float(t_dist.ppf(0.975, df=max(int(n) - 1, 1)))
            ci_l, ci_h = mu - tcrit * se, mu + tcrit * se
            col = C_TEAL if row["age_mean"] < 30 else (C_NAVY if row["age_mean"] < 50 else C_CORAL)
            ms = 5 + 1.4 * math.log10(max(n, 10))
            ax.plot([ci_l, ci_h], [yi, yi], color=col, lw=1.6)
            ax.plot(mu, yi, "s", color=col, markersize=ms)
            ax.text(xlim[1] - 0.8, yi, f"{mu:.1f} (n={int(n)})", va="center", ha="right", fontsize=8.0, color="#333333")

        # Pooled RE diamond at y=0.5 (using HKSJ 95% CI width)
        re_mu = re_5.loc[metric, "re_pooled_mean"]
        re_l = re_5.loc[metric, "re_ci_low"]
        re_h = re_5.loc[metric, "re_ci_high"]
        i2 = re_5.loc[metric, "I2_pct"]
        diamond_x = [re_l, re_mu, re_h, re_mu, re_l]
        diamond_y = [0.5, 0.9, 0.5, 0.1, 0.5]
        ax.fill(diamond_x, diamond_y, color="#111111", alpha=0.88)
        ax.axhline(1.35, color="#AAAAAA", lw=0.8, ls="-")
        ax.text(xlim[1] - 0.8, 0.5, f"{re_mu:.1f} [{re_l:.1f}, {re_h:.1f}]", va="center", ha="right", fontsize=8.5, fontweight="bold")

        # Vertical reference lines
        n_mu = float(nunan.loc[metric, "nunan_mean"])
        ax.axvline(re_mu, color="#111111", lw=1.1, ls=":", alpha=0.8, label=f"China RE pooled ({re_mu:.1f} ms)")
        ax.axvline(n_mu, color=C_CORAL, lw=1.4, ls="--", alpha=0.9, label=f"Nunan 2010 mean ({n_mu:.0f} ms)")

        ax.set_xlim(xlim)
        ax.set_xlabel(f"{metric} (ms)  [Mean ± 95% t-CI of Study Mean]")
        ax.set_title(f"{title}  (I² = {i2:.1f}%)")
        ax.legend(loc="lower left", fontsize=8.3, frameon=True, facecolor="white", framealpha=0.9)
        ax.grid(axis="x", alpha=0.22, ls=":")

    ylabels = [f"{r['first_author']} ({r['year']}, {r['city']})  [{r['age_mean']:.0f}y, {r['posture'][:3]}]" for _, r in strict.iterrows()]
    axes[0].set_yticks(list(np.arange(len(strict))[::-1] + 2) + [0.5])
    axes[0].set_yticklabels(ylabels + ["Pooled RE (DerSimonian–Laird)"], fontsize=8.5)
    axes[0].set_ylim(-0.4, len(strict) + 2.2)

    # Legend for age colors
    handles = [
        patches.Patch(color=C_TEAL, label="Young (<30 y)"),
        patches.Patch(color=C_NAVY, label="Middle (30–49 y)"),
        patches.Patch(color=C_CORAL, label="Older (≥50 y)"),
    ]
    fig.legend(handles=handles, loc="upper center", ncol=3, frameon=False, bbox_to_anchor=(0.5, 0.99), fontsize=9.5)
    fig.suptitle("Forest Plot of Short-Term (5-min) SDNN and RMSSD in Healthy Chinese Adults (Sorted by Mean Age)", fontsize=13, fontweight="bold", y=1.025)
    fig.savefig(FIG_DIR / "fig3_forest_sdnn_rmssd.png")
    plt.close(fig)


def make_fig4_age_posture() -> None:
    df = pd.read_csv(EXT_DIR / "china_hrv_studies.csv")
    strict = df[df["strict_5min"] == True].copy()
    reg = pd.read_csv(PROC_DIR / "age_meta_regression.csv").set_index("metric")
    pos = pd.read_csv(PROC_DIR / "pooled_norms_by_posture.csv")
    nunan = pd.read_csv(EXT_DIR / "nunan_2010_reference.csv").set_index("metric")

    fig, axes = plt.subplots(1, 3, figsize=(15.0, 4.9))

    for ax, metric, panel_lbl in [
        (axes[0], "SDNN", "A. SDNN vs. Study Mean Age"),
        (axes[1], "RMSSD", "B. RMSSD vs. Study Mean Age"),
    ]:
        m_col = f"{metric}_mean"
        sub = strict[strict[m_col].notna()].copy()
        for posture, col, marker in [("Supine", C_TEAL, "o"), ("Seated", C_NAVY, "^"), ("Unspecified", C_SLATE, "D")]:
            p = sub[sub["posture"] == posture]
            if len(p) == 0:
                continue
            sizes = 35 + 115 * np.log10(p["n"].astype(float) / 10.0 + 1.0)
            ax.scatter(
                p["age_mean"], p[m_col], s=sizes, c=col, marker=marker,
                alpha=0.80, edgecolors="white", linewidth=0.9, label=posture,
            )

        # WLS regression line
        rr = reg.loc[metric]
        xs = np.linspace(18, 64, 100)
        ys = rr["intercept"] + rr["slope_per_year"] * xs
        ax.plot(xs, ys, color=C_CORAL, lw=2.2, label=f"WLS: {rr['slope_per_decade']:.1f} ms/10y (p={rr['p_value_wls']:.3f})")
        ax.axhline(float(nunan.loc[metric, "nunan_mean"]), color="#444444", ls="--", lw=1.1, label=f"Nunan 2010 ({nunan.loc[metric, 'nunan_mean']:.0f} ms)")
        ax.set_xlabel("Study Mean Age (years)")
        ax.set_ylabel(f"{metric} (ms)")
        ax.set_title(panel_lbl)
        ax.legend(fontsize=7.9, markerscale=0.65, frameon=True, facecolor="white", framealpha=0.88, loc="upper right")
        ax.grid(alpha=0.25, ls=":")

    # Panel C: Posture effect (Supine vs Seated)
    ax3 = axes[2]
    p_sup = pos[pos["subset"] == "Supine"].set_index("metric")
    p_sit = pos[pos["subset"] == "Seated"].set_index("metric")
    p_metrics = ["SDNN", "RMSSD", "LF", "HF", "LF_HF"]
    p_labels = ["SDNN", "RMSSD", "LF", "HF", "LF/HF"]
    pct_shift = [100.0 * (p_sit.loc[m, "re_pooled_mean"] - p_sup.loc[m, "re_pooled_mean"]) / p_sup.loc[m, "re_pooled_mean"] for m in p_metrics]
    y = np.arange(len(p_metrics))
    cols = [C_CORAL if v > 0 else C_NAVY for v in pct_shift]

    ax3.axvline(0, color="#333333", lw=1.2, ls="--")
    ax3.barh(y, pct_shift, color=cols, alpha=0.85, height=0.55)
    for yi, m, pct in zip(y, p_metrics, pct_shift):
        s_v = p_sup.loc[m, "re_pooled_mean"]
        t_v = p_sit.loc[m, "re_pooled_mean"]
        fmt = f"{s_v:.1f}→{t_v:.1f}" if s_v >= 10 else f"{s_v:.2f}→{t_v:.2f}"
        if pct >= 0:
            ax3.text(pct + 5, yi, f"+{pct:.0f}%\n({fmt})", va="center", ha="left", fontsize=8.0, fontweight="bold")
        else:
            ax3.text(pct - 5, yi, f"{pct:.0f}%\n({fmt})", va="center", ha="right", fontsize=8.0, fontweight="bold")
    ax3.set_yticks(y)
    ax3.set_yticklabels(p_labels)
    max_neg = min(min(pct_shift), -60.0)
    max_pos = max(max(pct_shift), 100.0)
    ax3.set_xlim(max_neg - 95.0, max_pos + 85.0)
    ax3.set_xlabel("Seated vs. Supine Change (%)")
    ax3.set_title("C. Posture Shift (Seated vs. Supine 5-min)")
    ax3.grid(axis="x", alpha=0.25, ls=":")

    fig.suptitle("Study-Level Age Meta-Regression & Posture Sensitivity (5-min Healthy Chinese Adults)", fontsize=13.0, fontweight="bold", y=1.03)
    fig.savefig(FIG_DIR / "fig4_age_posture_trends.png")
    plt.close(fig)


def make_fig5_screening_bands() -> None:
    bands = pd.read_csv(PROC_DIR / "screening_reference_bands.csv")
    strata = ["Young (<30)", "Middle (30-49)", "Older (>=50)"]
    strata_lbl = ["Young\n(<30 y)", "Middle\n(30–49 y)", "Older\n(≥50 y)"]

    fig, axes = plt.subplots(1, 3, figsize=(14.0, 4.8))
    specs = [
        ("SDNN", "SDNN (ms)", (0, 88), False),
        ("RMSSD", "RMSSD (ms)", (0, 80), False),
        ("LF_HF", "LF/HF Ratio", (0, 4.6), True),
    ]

    for ax, (metric, ylabel, ylim, high_alert) in zip(axes, specs):
        sub = bands[(bands["metric"] == metric) & (bands["age_stratum"].isin(strata))].set_index("age_stratum").loc[strata]
        x = np.arange(len(strata))

        for xi, st in enumerate(strata):
            r = sub.loc[st]
            # P5-P95 light whisker
            ax.plot([xi, xi], [r["P5"], r["P95"]], color=C_SLATE, lw=1.6, zorder=1)
            ax.plot([xi - 0.1, xi + 0.1], [r["P5"], r["P5"]], color=C_CORAL, lw=2.0, zorder=2)
            ax.plot([xi - 0.1, xi + 0.1], [r["P95"], r["P95"]], color=C_SLATE, lw=1.6, zorder=2)
            # P10-P90 pale band
            ax.add_patch(patches.Rectangle((xi - 0.22, r["P10"]), 0.44, r["P90"] - r["P10"], facecolor="#D9E8F5", edgecolor=C_NAVY, lw=0.8, zorder=2))
            # P25-P75 interquartile core band
            ax.add_patch(patches.Rectangle((xi - 0.22, r["P25"]), 0.44, r["P75"] - r["P25"], facecolor=C_TEAL, alpha=0.55, edgecolor=C_NAVY, lw=1.1, zorder=3))
            # Median & RE mean markers
            ax.plot([xi - 0.22, xi + 0.22], [r["P50_lognorm"], r["P50_lognorm"]], color="#111111", lw=2.2, zorder=4)
            ax.scatter([xi], [r["re_pooled_mean"]], color=C_CORAL, s=42, zorder=5, edgecolors="white", linewidth=0.7)

            # Annotate alert cutoffs
            if not high_alert:
                ax.text(xi, r["P5"] - (ylim[1] * 0.04), f"P5={r['P5']:.1f}", ha="center", va="top", fontsize=8.0, color=C_CORAL, fontweight="bold")
                ax.text(xi, r["P50_lognorm"] - (ylim[1] * 0.025), f"M={r['P50_lognorm']:.1f}", ha="center", va="top", fontsize=7.8, color="#111111")
            else:
                ax.text(xi, r["P90"] + 0.14, f"P90={r['P90']:.2f}", ha="center", va="bottom", fontsize=8.0, color=C_CORAL, fontweight="bold")
                ax.text(xi, r["P50_lognorm"] - 0.08, f"M={r['P50_lognorm']:.2f}", ha="center", va="top", fontsize=7.8, color="#111111")

        ax.set_xticks(x)
        ax.set_xticklabels(strata_lbl)
        ax.set_ylim(ylim)
        ax.set_ylabel(ylabel)
        disp_m = "LF/HF" if metric == "LF_HF" else metric
        ax.set_title(f"{disp_m} Reference Bands (Log-Normal)")
        ax.grid(axis="y", alpha=0.25, ls=":")

    handles = [
        patches.Patch(facecolor=C_TEAL, alpha=0.55, edgecolor=C_NAVY, label="Core Band (P25–P75)"),
        patches.Patch(facecolor="#D9E8F5", edgecolor=C_NAVY, label="Broad Normal (P10–P90)"),
        plt.Line2D([0], [0], color=C_CORAL, lw=2.0, label="Low-HRV Alert Boundary (P5) / High LF/HF (P90)"),
        plt.Line2D([0], [0], color="#111111", lw=2.2, label="Log-Normal Median (P50)"),
        plt.Line2D([0], [0], marker="o", color="w", markerfacecolor=C_CORAL, markersize=7, label="RE Pooled Mean"),
    ]
    fig.legend(handles=handles, loc="lower center", ncol=3, frameon=False, bbox_to_anchor=(0.5, -0.14), fontsize=8.8)
    fig.suptitle("Chinese 5-min HRV Reference Bands by Cohort Mean-Age Stratum (Mixed Postures; Non-Diagnostic)", fontsize=12.2, fontweight="bold", y=1.02)
    fig.savefig(FIG_DIR / "fig5_screening_bands.png")
    plt.close(fig)


def make_fig6_funnel() -> None:
    """Funnel plots (study mean vs. SE) for strict 5-min SDNN and RMSSD.

    Pseudo 95% confidence limits are drawn around the DL RE pooled mean
    (mu +/- 1.96*SE). Point colors distinguish original Mean±SD/SE studies from
    Luo-Wan median-converted studies (whose SEs are Wan-equation approximations).
    Egger intercept and Begg-Mazumdar tau annotations come from publication_bias.csv.
    """
    df = pd.read_csv(EXT_DIR / "china_hrv_studies.csv")
    overall = pd.read_csv(PROC_DIR / "pooled_norms_overall.csv")
    pb = pd.read_csv(PROC_DIR / "publication_bias.csv")

    strict = df[df["strict_5min"] == True].copy()
    re_5 = overall[overall["subset"] == "China_Strict_5min"].set_index("metric")

    fig, axes = plt.subplots(1, 2, figsize=(11.8, 5.4))
    for ax, metric in zip(axes, ["SDNN", "RMSSD"]):
        m_col, s_col = f"{metric}_mean", f"{metric}_sd"
        sub = strict[strict[m_col].notna() & strict[s_col].notna()].copy()
        sub["se"] = sub[s_col].astype(float) / np.sqrt(sub["n"].astype(float))
        mu_re = float(re_5.loc[metric, "re_pooled_mean"])

        # Pseudo 95% confidence funnel around the pooled mean
        se_max = sub["se"].max() * 1.18
        se_grid = np.linspace(0.0, se_max, 120)
        ax.fill_betweenx(
            se_grid, mu_re - 1.96 * se_grid, mu_re + 1.96 * se_grid,
            color=C_LIGHT, alpha=0.9, zorder=1,
        )
        ax.plot(mu_re - 1.96 * se_grid, se_grid, color=C_SLATE, lw=1.0, ls="--", zorder=2)
        ax.plot(mu_re + 1.96 * se_grid, se_grid, color=C_SLATE, lw=1.0, ls="--", zorder=2)
        ax.axvline(mu_re, color="#111111", lw=1.2, ls=":", zorder=2)

        for scale_tag, col, marker, lbl in [
            ("mean_sd", C_NAVY, "o", "Original Mean±SD"),
            ("mean_se_converted", C_TEAL, "s", "Mean±SE→SD (SE√n)"),
            ("median_iqr_luowan", C_CORAL, "^", "Luo–Wan median→Mean±SD"),
            ("median_iqr_width_wan", C_GOLD, "D", "Wan IQR-width→Mean±SD"),
        ]:
            p = sub[sub[f"{metric}_scale"] == scale_tag]
            if len(p) == 0:
                continue
            sizes = 28 + 95 * np.log10(p["n"].astype(float) / 10.0 + 1.0)
            ax.scatter(p[m_col], p["se"], s=sizes, c=col, marker=marker, alpha=0.82,
                       edgecolors="white", linewidth=0.8, label=f"{lbl} (k={len(p)})", zorder=3)

        pb_row = pb[(pb["subset"] == "Strict_5min_All") & (pb["metric"] == metric)]
        if len(pb_row) > 0:
            r = pb_row.iloc[0]
            verdict = str(r["egger_verdict"]).replace("_", " ")
            p_ols_txt = "<0.001" if float(r["egger_p_ols"]) < 0.001 else f"{float(r['egger_p_ols']):.3f}"
            p_hc3_txt = "<0.001" if float(r["egger_p_hc3"]) < 0.001 else f"{float(r['egger_p_hc3']):.3f}"
            p_begg_txt = "<0.001" if float(r["begg_p"]) < 0.001 else f"{float(r['begg_p']):.3f}"
            ax.text(
                0.03, 0.975,
                f"Egger β₀ = {r['egger_intercept']:.3f}  [p(OLS) = {p_ols_txt}, p(HC3) = {p_hc3_txt}]\n"
                f"Kendall τ (study means vs SE², exploratory) = {r['begg_tau']:.3f} (p = {p_begg_txt})\n"
                f"→ {verdict}",
                transform=ax.transAxes, ha="left", va="top", fontsize=8.2,
                bbox=dict(facecolor="white", edgecolor=C_NAVY, lw=0.9, pad=4.5, alpha=0.92),
            )

        ax.set_xlabel(f"{metric} ({'ms' if metric != 'LF_HF' else 'ratio'})")
        ax.set_ylabel("Standard Error of Study Mean (SD/√n)")
        ax.set_title(f"Funnel Plot: {metric} (Strict 5-min, k={len(sub)})")
        ax.set_ylim(se_max, 0)
        ax.legend(fontsize=7.4, loc="lower left", frameon=True, facecolor="white", framealpha=0.9)
        ax.grid(alpha=0.22, ls=":")

    fig.suptitle(
        "Funnel-Plot Asymmetry Assessment (Egger 1997 HC3 + Exploratory Kendall Rank Correlation, Strict 5-min Pool; asymmetry ≠ publication bias under I²>95%)",
        fontsize=11.6, fontweight="bold", y=1.02,
    )
    fig.savefig(FIG_DIR / "fig6_publication_bias_funnel.png")
    plt.close(fig)


def main() -> None:
    make_fig1_prisma()
    make_fig2_vs_nunan()
    make_fig3_forest()
    make_fig4_age_posture()
    make_fig5_screening_bands()
    make_fig6_funnel()
    print("Generated all 6 figures in:", FIG_DIR)
    for p in sorted(FIG_DIR.glob("*.png")):
        print(" ", p.name, f"({p.stat().st_size // 1024} KB)")


if __name__ == "__main__":
    main()
