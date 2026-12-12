"""Step 3: Build the audited, provenance-linked Chinese short-term HRV dataset.

Every single number below was verified directly against the JATS full-text XML
downloaded in data/raw/xml_cache/. Sub-arms from baseline-only RCTs are pooled
using the exact Cochrane Handbook combined mean & SD formulas; SE values are
converted to SD via SD = SE * sqrt(n).

Outputs:
- data/extracted/china_hrv_studies.csv
- data/extracted/sex_stratified_chinese_hrv.csv
- data/extracted/excluded_outside_bounds.csv   (3 candidates outside PLAUSIBILITY_BOUNDS; sensitivity use only)
- data/extracted/prisma_counts.json
"""

from __future__ import annotations

import csv
import json
import math
from pathlib import Path
import pandas as pd

ROOT = Path(__file__).resolve().parents[1]
RAW_DIR = ROOT / "data" / "raw"
EXT_DIR = ROOT / "data" / "extracted"
EXT_DIR.mkdir(parents=True, exist_ok=True)

# Five-minute cohort means outside these ranges are treated as implausible for the synthesis
# (a device, algorithm or reporting problem rather than physiological variation). The same
# bounds guard the included cohorts in tests/test_pipeline.py.
PLAUSIBILITY_BOUNDS: dict[str, tuple[float, float]] = {
    "SDNN": (20.0, 80.0),
    "RMSSD": (18.0, 75.0),
}


def cochrane_combine(arms: list[tuple[int, float, float]]) -> tuple[float, float]:
    """Exact Cochrane Handbook (Table 6.5.a) pooling of independent subgroup (n, mean, sd)."""
    n_tot = sum(a[0] for a in arms)
    m_tot = sum(a[0] * a[1] for a in arms) / n_tot
    ss_within = sum((n - 1) * (sd ** 2) for n, _, sd in arms)
    ss_between = sum(n * ((m - m_tot) ** 2) for n, m, _ in arms)
    sd_tot = math.sqrt((ss_within + ss_between) / (n_tot - 1))
    return round(m_tot, 3), round(sd_tot, 3)


def se_to_sd(se: float, n: int) -> float:
    return round(se * math.sqrt(n), 3)


def luo_wan_mean_sd(q1: float, med: float, q3: float, n: int) -> tuple[float, float]:
    """Estimate sample Mean and SD from (Q1, Median, Q3, n).

    Mean estimator (Luo et al., 2018, Stat Methods Med Res 27(6):1785-1805, Eq. 15):
        w = 0.7 + 0.39 / n
        mean_hat = w * (Q1 + Q3) / 2 + (1 - w) * Median

    SD estimator (Wan et al., 2014, BMC Med Res Methodol 14:135, Eq. 16):
        sd_hat = (Q3 - Q1) / (2 * Phi^{-1}((0.75 * n - 0.125) / (n + 0.25)))
    """
    from scipy.stats import norm

    w = min(max(0.7 + 0.39 / n, 0.5), 0.99)
    est_mean = w * (q1 + q3) / 2.0 + (1.0 - w) * med
    z = norm.ppf((0.75 * n - 0.125) / (n + 0.25))
    est_sd = (q3 - q1) / (2.0 * z)
    return round(est_mean, 3), round(est_sd, 3)


def iqr_width_to_sd(iqr_width: float, n: int) -> float:
    from scipy.stats import norm

    z = norm.ppf((0.75 * n - 0.125) / (n + 0.25))
    return round(iqr_width / (2.0 * z), 3)


def build_studies(excluded: list[dict] | None = None) -> list[dict]:
    studies: list[dict] = []

    # Helper to create uniform record
    def add_study(
        study_id: str,
        first_author: str,
        year: int,
        pmcid: str,
        pmid: str,
        doi: str,
        region: str,
        city: str,
        population_type: str,
        n: int,
        n_male: int | None,
        n_female: int | None,
        age_mean: float | None,
        age_sd: float | None,
        age_range: str,
        duration_min: float,
        posture: str,
        sensor: str,
        report_format: str,
        table_ref: str,
        metrics: dict,
        notes: str = "",
        narrow_young_adult: bool = False,
        nu_scale_standard: bool = True,
        _sink: list[dict] | None = None,
    ) -> None:
        row = {
            "study_id": study_id,
            "first_author": first_author,
            "year": year,
            "pmcid": pmcid,
            "pmid": pmid,
            "doi": doi,
            "region": region,
            "city": city,
            "population_type": population_type,
            "n": n,
            "n_male": n_male if n_male is not None else "",
            "n_female": n_female if n_female is not None else "",
            "pct_male": round(100.0 * n_male / n, 1) if n_male is not None else "",
            "age_mean": age_mean,
            "age_sd": age_sd if age_sd is not None else "",
            "age_range": age_range,
            "age_group": (
                ""
                if age_mean is None
                else (
                    "Young (<30)"
                    if age_mean < 30
                    else ("Middle (30-49)" if age_mean < 50 else "Older (>=50)")
                )
            ),
            "narrow_young_adult": narrow_young_adult,
            "nu_scale_standard": nu_scale_standard,
            "duration_min": duration_min,
            "strict_5min": duration_min == 5.0,
            "posture": posture,
            "sensor": sensor,
            "report_format": report_format,
            "table_ref": table_ref,
            "notes": notes,
        }
        all_metrics = [
            "RR_mean", "HR", "SDNN", "RMSSD", "pNN50",
            "TP", "LF", "HF", "LF_nu", "HF_nu", "LF_HF",
        ]
        for m in all_metrics:
            val = metrics.get(m)
            if val is None:
                row[f"{m}_raw_center"] = ""
                row[f"{m}_raw_disp"] = ""
                row[f"{m}_mean"] = ""
                row[f"{m}_sd"] = ""
                row[f"{m}_q1"] = ""
                row[f"{m}_med"] = ""
                row[f"{m}_q3"] = ""
                row[f"{m}_scale"] = ""
            else:
                kind = val[0]
                if kind == "mean_sd":
                    _, mu, sd = val
                    row[f"{m}_raw_center"] = mu
                    row[f"{m}_raw_disp"] = sd if sd is not None else ""
                    row[f"{m}_mean"] = mu
                    row[f"{m}_sd"] = sd if sd is not None else ""
                    row[f"{m}_q1"] = ""
                    row[f"{m}_med"] = ""
                    row[f"{m}_q3"] = ""
                    row[f"{m}_scale"] = "mean_sd"
                elif kind == "mean_se":
                    _, mu, se = val
                    sd = se_to_sd(se, n) if se is not None else None
                    row[f"{m}_raw_center"] = mu
                    row[f"{m}_raw_disp"] = se if se is not None else ""
                    row[f"{m}_mean"] = mu
                    row[f"{m}_sd"] = sd if sd is not None else ""
                    row[f"{m}_q1"] = ""
                    row[f"{m}_med"] = ""
                    row[f"{m}_q3"] = ""
                    row[f"{m}_scale"] = "mean_se_converted"
                elif kind == "med_q1q3":
                    _, med, q1, q3 = val
                    mu, sd = luo_wan_mean_sd(q1, med, q3, n)
                    row[f"{m}_raw_center"] = med
                    row[f"{m}_raw_disp"] = f"{q1}-{q3}"
                    row[f"{m}_mean"] = mu
                    row[f"{m}_sd"] = sd
                    row[f"{m}_q1"] = q1
                    row[f"{m}_med"] = med
                    row[f"{m}_q3"] = q3
                    row[f"{m}_scale"] = "median_iqr_luowan"
                elif kind == "med_iqr_width":
                    _, med, iqr_w = val
                    sd = iqr_width_to_sd(iqr_w, n)
                    row[f"{m}_raw_center"] = med
                    row[f"{m}_raw_disp"] = iqr_w
                    row[f"{m}_mean"] = med
                    row[f"{m}_sd"] = sd
                    row[f"{m}_q1"] = ""
                    row[f"{m}_med"] = med
                    row[f"{m}_q3"] = ""
                    row[f"{m}_scale"] = "median_iqr_width_wan"
        (_sink if _sink is not None else studies).append(row)

    # 1. Wang J 2026 (PMC13263787) - Anqing Medical College, N=3180
    add_study(
        "Wang_2026_Anqing", "Wang J", 2026, "PMC13263787", "42290965", "10.1155/crp/5718188",
        "Mainland China", "Anqing", "College students",
        3180, 784, 2396, 19.56, 1.02, "18-24", 5.0, "Supine", "ECG",
        "Median (Q1, Q3)", "Table 1 (Overall)",
        {
            "HR": ("med_q1q3", 75.00, 68.00, 82.25),
            "SDNN": ("med_q1q3", 49.22, 37.70, 63.83),
            "RMSSD": ("med_q1q3", 40.74, 26.90, 59.90),
            "pNN50": ("med_q1q3", 8.51, 2.22, 18.33),
            "TP": ("med_q1q3", 1142.53, 658.44, 1937.65),
            "LF": ("med_q1q3", 265.35, 152.19, 487.57),
            "HF": ("med_q1q3", 317.19, 133.65, 665.55),
            "LF_nu": ("med_q1q3", 38.33, 27.53, 50.57),
            "HF_nu": ("med_q1q3", 45.22, 30.43, 58.77),
            "LF_HF": ("med_q1q3", 0.86, 0.50, 1.54),
        },
        "12-lead ECG (CONTE 8000G, 1000 Hz), 5-min supine rest; largest Chinese young adult cohort. Note: Table 1 LFnorm+HFnorm medians sum to 83.55 (non-standard denominator vs LF+HF=100), so flagged nu_scale_standard=False.",
        narrow_young_adult=True,
        nu_scale_standard=False,
    )

    # 2. Feng Y 2014 (PMC4393852) - Wuhan community adults, N=1978
    add_study(
        "Feng_2014_Wuhan", "Feng Y", 2014, "PMC4393852", "24627303", "10.1136/oemed-2013-101884",
        "Mainland China", "Wuhan", "Community adults",
        1978, 702, 1276, 50.4, 12.2, "20-74", 5.0, "Seated", "ECG",
        "Median (Q1, Q3)", "Table 1 (Total population)",
        {
            "SDNN": ("med_q1q3", 35.2, 27.6, 44.6),
            "RMSSD": ("med_q1q3", 22.8, 17.7, 29.2),
            "TP": ("med_q1q3", 863.4, 498.5, 1470.0),
            "LF": ("med_q1q3", 242.1, 119.5, 456.0),
            "HF": ("med_q1q3", 131.2, 63.6, 264.6),
            "LF_HF": ("med_q1q3", 1.8, 1.0, 3.1),
        },
        "3-channel digital ECG (Lifecard CF, 1024 Hz), >=5-min rest seated, 5-min epoch; serious conditions and selected medications excluded; 7.8% had diabetes.",
    )

    # 3. Li X 2012 (PMC3443084) - Wuhan unexposed office controls, N=470
    add_study(
        "Li_2012_Wuhan", "Li X", 2012, "PMC3443084", "23024753", "10.1371/journal.pone.0044562",
        "Mainland China", "Wuhan", "Healthy office controls",
        470, 360, 110, 42.90, 8.16, "Adult workers", 5.0, "Seated", "ECG",
        "Median (Q1, Q3)", "Table 2 & Table 3 (Control group)",
        {
            "SDNN": ("med_q1q3", 39.85, 32.08, 50.63),
            "RMSSD": ("med_q1q3", 23.60, 19.25, 30.90),
            "LF": ("med_q1q3", 362.54, 204.60, 637.49),
            "HF": ("med_q1q3", 142.53, 79.79, 291.94),
            "TP": ("med_q1q3", 1115.10, 701.36, 1787.95),
        },
        "Office control group (non-coke-oven workers); 3-channel 1024 Hz ECG seated after >=5-min rest, 5-min epoch.",
    )

    # 4. Chang LH 2024 (PMC11207773) - Kaohsiung Medical University normative database, N=311
    add_study(
        "Chang_2024_Kaohsiung", "Chang LH", 2024, "PMC11207773", "38931788", "10.3390/s24124003",
        "Taiwan, China", "Kaohsiung", "Normative healthy cohort",
        311, 137, 174, 39.29, 14.21, "20-70", 5.0, "Seated", "ECG",
        "Mean ± SD", "Table 2 (HC Group)",
        {
            "SDNN": ("mean_sd", 41.95, 16.26),
            "RMSSD": ("mean_sd", 31.41, 16.06),
        },
        "Dedicated 5-min normative database; Lead II ECG (Infiniti 6.0, 2048 Hz) sitting-rest; frequency indices reported as ln(ms2/Hz) only.",
    )

    # 5. Li Y 2026 (PMC12868892) - West China Hospital community HC, N=200
    add_study(
        "Li_2026_Chengdu", "Li Y", 2026, "PMC12868892", "41545509", "10.1038/s41598-025-34682-0",
        "Mainland China", "Chengdu", "Community healthy controls",
        200, 79, 121, 33.2, 12.7, "18-65", 5.0, "Supine", "ECG",
        "Median (Q1, Q3)", "Table 1 & Table 2 (HC Supine resting test)",
        {
            "RR_mean": ("med_q1q3", 866.70, 798.05, 935.02),
            "SDNN": ("med_q1q3", 35.3, 24.95, 46.02),
            "RMSSD": ("med_q1q3", 35.85, 25.5, 54.12),
            "pNN50": ("med_q1q3", 13.45, 3.78, 37.42),
            "TP": ("med_q1q3", 1085.0, 510.75, 1887.75),
            "LF": ("med_q1q3", 364.5, 188.25, 680.0),
            "HF": ("med_q1q3", 498.5, 227.0, 1082.0),
            "LF_HF": ("med_q1q3", 0.71, 0.38, 1.33),
        },
        "West China Hospital of Sichuan University; community-recruited HC, 5-min supine resting ECG; age reported as median 33.2 (IQR 24.6-41.8).",
    )

    # 6. Tang R 2025 (PMC12826916) - Shiyan community adults, N=159
    add_study(
        "Tang_2025_Shiyan", "Tang R", 2025, "PMC12826916", "41334735", "10.1161/JAHA.125.044585",
        "Mainland China", "Shiyan", "Community adults",
        159, 78, 81, 41.94, 9.28, "20-70", 5.0, "Seated", "ECG",
        "Median (Q1, Q3)", "Table 1 (n=159)",
        {
            "SDNN": ("med_q1q3", 42.50, 32.25, 48.95),
            "RMSSD": ("med_q1q3", 28.20, 21.10, 33.90),
            "LF": ("med_q1q3", 423.90, 252.70, 695.05),
            "HF": ("med_q1q3", 239.40, 126.75, 371.80),
            "TP": ("med_q1q3", 1345.10, 751.0, 1947.75),
        },
        "Shiyan community adults free of tumor/CVD; 1024 Hz ECG (10-min recording, standard 5-min short-term epoch per HUST protocol).",
    )

    # 7. Tao M 2024 (PMC11329759) - Zhejiang Normal Univ / SUS college students, N=132 (4 baseline arms x 33)
    tao_age_m, tao_age_sd = cochrane_combine([(33, 24.09, 0.81), (33, 24.09, 0.91), (33, 24.09, 1.10), (33, 23.82, 0.73)])
    tao_sdnn = cochrane_combine([(33, 34.60, 24.46), (33, 30.15, 22.17), (33, 22.55, 18.49), (33, 33.55, 21.72)])
    tao_rmssd = cochrane_combine([(33, 49.55, 32.63), (33, 39.94, 17.44), (33, 44.59, 24.87), (33, 48.17, 30.39)])
    tao_lfhf = cochrane_combine([(33, 4.78, 3.42), (33, 5.83, 4.00), (33, 3.67, 2.62), (33, 3.17, 2.39)])
    add_study(
        "Tao_2024_Jinhua", "Tao M", 2024, "PMC11329759", "39152161", "10.1038/s41598-024-69578-y",
        "Mainland China", "Jinhua", "College students",
        132, None, None, tao_age_m, tao_age_sd, "Young adults", 5.0, "Seated", "ECG",
        "Mean ± SD (pooled 4 baseline arms)", "Table 1 & Table 5 (Pre-test)",
        {
            "SDNN": ("mean_sd", *tao_sdnn),
            "RMSSD": ("mean_sd", *tao_rmssd),
            "LF_HF": ("mean_sd", *tao_lfhf),
        },
        "4 randomized baseline arms (n=33 each) pooled via Cochrane formula; Firstbeat wearable ECG 5-min pre-exercise baseline.",
        narrow_young_adult=True,
    )

    # 8. Ho BYW 2026 (PMC13796441) - Hong Kong healthy adults, N=97 (Mean ± SE -> SD)
    # Age distribution Table 1: 18-30 (52), 31-40 (30), 41-50 (9), 51-60 (6) -> midpoint weighted mean = 31.3
    hk_age_mean = round((52 * 24.0 + 30 * 35.5 + 9 * 45.5 + 6 * 55.5) / 97.0, 2)
    add_study(
        "Ho_2026_HongKong", "Ho BYW", 2026, "PMC13796441", "43094902", "10.3389/fpsyt.2026.1972071",
        "Hong Kong, China", "Hong Kong", "Community healthy adults",
        97, 53, 44, hk_age_mean, None, "18-60", 5.0, "Seated", "PPG",
        "Mean ± SE (converted to SD)", "Table 1 & Table 3 (N=97)",
        {
            "RR_mean": ("mean_se", 770.84, 10.99),
            "HR": ("mean_se", 79.69, 1.14),
            "SDNN": ("mean_se", 48.60, 1.71),
            "RMSSD": ("mean_se", 42.40, 1.63),
            "TP": ("mean_se", 660.20, 48.37),
            "LF": ("mean_se", 197.06, 19.45),
            "HF": ("mean_se", 223.99, 20.28),
        },
        "Healthy Chinese adults with normal BMI (18.5-22.9); 15-min rest + 5-min seated earlobe PPG (emWave Pro Plus); age estimated from bracket midpoints.",
    )

    # 9. Lan JY 2022 (PMC9740393) - NTUH/Hualien ASA I healthy adults pre-anesthesia baseline, N=78 (4 arms: 20,20,20,18)
    lan_age = cochrane_combine([(20, 41, 7), (20, 42, 8), (20, 42, 11), (18, 38, 12)])
    lan_hr = cochrane_combine([(20, 74, 13), (20, 72, 10), (20, 73, 11), (18, 76, 10)])
    lan_sdnn = cochrane_combine([(20, 41.47, 22.25), (20, 58.43, 33.34), (20, 50.57, 22.20), (18, 45.22, 22.14)])
    lan_rmssd = cochrane_combine([(20, 25.89, 18.61), (20, 34.23, 26.49), (20, 30.52, 18.04), (18, 28.23, 17.37)])
    lan_lfnu = cochrane_combine([(20, 66.09, 11.94), (20, 65.19, 17.80), (20, 55.86, 16.75), (18, 57.34, 17.86)])
    lan_hfnu = cochrane_combine([(20, 33.91, 11.94), (20, 34.81, 17.80), (20, 44.14, 16.75), (18, 42.66, 17.86)])
    # Group LMf prints LF/HF = 1.03 ± 0.07 (implausibly small SD vs 1.46/1.50/1.57 in the other 3 arms; likely source typo).
    # Retain exact weighted mean across all 78 subjects (1.766) and omit pooled SD (same QC rule as He 2020).
    lan_lfhf_mean = round((20 * 2.41 + 20 * 1.03 + 20 * 1.74 + 18 * 1.90) / 78.0, 3)
    add_study(
        "Lan_2022_Taipei", "Lan JY", 2022, "PMC9740393", "36501959", "10.3390/s22239258",
        "Taiwan, China", "Taipei/Hualien", "ASA-I healthy adults (pre-op baseline)",
        78, 39, 39, lan_age[0], lan_age[1], "Adult ASA-I", 5.0, "Supine", "ECG",
        "Mean ± SD (pooled 4 baseline arms)", "Table 1 & Table 2 (Baseline/Awake)",
        {
            "HR": ("mean_sd", *lan_hr),
            "SDNN": ("mean_sd", *lan_sdnn),
            "RMSSD": ("mean_sd", *lan_rmssd),
            "LF_nu": ("mean_sd", *lan_lfnu),
            "HF_nu": ("mean_sd", *lan_hfnu),
            "LF_HF": ("mean_sd", lan_lfhf_mean, None),
        },
        "ASA I healthy adults free of CVD/DM; supine >=5-min rest baseline ECG (no premedication); LFP/HFP excluded from ms2 pool due to ms2/Hz label; Group LMf LF/HF SD=0.07 suspected source typo so pooled LF/HF SD omitted.",
    )

    # 10. Yang S 2026 (PMC13522768) - Hualien Hospital healthy checkup controls, N=64
    add_study(
        "Yang_2026_Hualien", "Yang S", 2026, "PMC13522768", "42666434", "10.3389/fcvm.2026.1899142",
        "Taiwan, China", "Hualien", "Health-checkup controls",
        64, 39, 25, 50.63, 12.62, "24-79", 5.0, "Supine", "ECG",
        "Mean ± SD", "Table 1 (Group 1, standard RRI)",
        {
            "SDNN": ("mean_sd", 52.2, 23.45),
            "RMSSD": ("mean_sd", 42.17, 25.22),
            "pNN50": ("mean_sd", 12.43, 14.76),
            "LF_HF": ("mean_sd", 1.39, 0.24),
        },
        "Healthy individuals (HbA1c < 6.5%) from Hualien Hospital health examination center; Lead II ECG standard RRI row only.",
    )

    # 11. Xu Y 2025 (PMC12829249) - Zhejiang University healthy college students, N=59 (HbSA 27 + LbSA 32 at T1 baseline)
    xu_rr = cochrane_combine([(27, 756.12, 95.01), (32, 768.03, 139.74)])
    xu_sdnn = cochrane_combine([(27, 60.39, 25.30), (32, 53.29, 19.11)])
    xu_rmssd = cochrane_combine([(27, 37.05, 17.58), (32, 34.48, 16.92)])
    add_study(
        "Xu_2025_Hangzhou", "Xu Y", 2025, "PMC12829249", "41413923", "10.1186/s40359-025-03823-5",
        "Mainland China", "Hangzhou", "College students",
        59, 33, 26, 22.29, 3.05, "University students", 5.0, "Seated", "ECG",
        "Mean ± SD (pooled 2 baseline groups)", "Table 2 & Table 3 (T1 baseline)",
        {
            "RR_mean": ("mean_sd", *xu_rr),
            "SDNN": ("mean_sd", *xu_sdnn),
            "RMSSD": ("mean_sd", *xu_rmssd),
        },
        "Zhejiang University healthy students; 200 Hz portable ECG seated resting T1 baseline before TSST; LF/HF reported as ln only.",
        narrow_young_adult=True,
    )

    # 12. Ko FY 2013 (PMC3574854) - Shuguang Hospital Shanghai healthy controls, N=55
    add_study(
        "Ko_2013_Shanghai", "Ko FY", 2013, "PMC3574854", "23339829", "10.1186/1471-230X-13-18",
        "Mainland China", "Shanghai", "Healthy controls",
        55, 29, 26, 58.0, 11.8, "Older adults", 5.0, "Unspecified", "ECG",
        "Mean ± SD", "Table 1 (Healthy control)",
        {
            "HR": ("mean_sd", 84.4, 11.8),
            "SDNN": ("mean_sd", 42.9, 15.1),
            "RMSSD": ("mean_sd", 28.2, 10.1),
            "LF_HF": ("mean_sd", 1.67, 0.65),
        },
        "Shuguang Hospital Shanghai HC free of liver/mental disease; 5-min 256 Hz resting ECG; spectral powers in ln(ms2/Hz).",
    )

    # 13. Aimaier G 2022 (PMC9139412) - Zhongshan Hospital Fudan Univ HC, N=47
    add_study(
        "Aimaier_2022_Shanghai", "Aimaier G", 2022, "PMC9139412", "35625056", "10.3390/brainsci12050671",
        "Mainland China", "Shanghai", "Healthy controls",
        47, 22, 25, 49.79, 16.0, "18-75", 5.0, "Supine", "ECG",
        "Mean ± SD", "Table 1 & Table 3 (Wakefulness stage)",
        {
            "HR": ("mean_sd", 66.4, 9.7),
            "SDNN": ("mean_sd", 46.9, 19.6),
            "RMSSD": ("mean_sd", 32.0, 14.8),
            "pNN50": ("mean_sd", 10.7, 11.2),
            "LF_nu": ("mean_sd", 55.9, 18.9),
            "HF_nu": ("mean_sd", 48.0, 17.2),
            "LF_HF": ("mean_sd", 1.8, 1.6),
        },
        "Zhongshan Hospital Fudan Univ non-epilepsy HC free of CVD/psychiatric/systemic disease; average of three 5-min supine awake ECG epochs. Note: Table 3 reports LFnu=55.9 and HFnu=48.0 (sum=103.9 != 100) with no absolute LF/HF powers to verify the denominator; flagged nu_scale_standard=False (external review 2026-12-02).",
        nu_scale_standard=False,
    )

    # 14. He B 2020 (PMC7765716) - China Medical University Shenyang healthy young adults, N=45 (Mean ± SE -> SD)
    add_study(
        "He_2020_Shenyang", "He B", 2020, "PMC7765716", "33381291", "10.1155/2020/6503715",
        "Mainland China", "Shenyang", "Healthy young volunteers",
        45, 23, 22, 26.5, None, "18-35", 5.0, "Supine", "ECG",
        "Mean ± SE (converted to SD)", "Table 1 (5 min normal respiration)",
        {
            "RR_mean": ("mean_se", 867.16, 18.83),
            "SDNN": ("mean_se", 50.35, 4.10),
            "RMSSD": ("mean_se", 41.59, 3.95),
            "pNN50": ("mean_se", 21.22, 3.00),
            "LF_nu": ("mean_se", 47.95, 2.68),
            "HF_nu": ("mean_se", 52.05, 2.68),
            "LF_HF": ("mean_sd", 1.32, None),  # Source table prints SE=10.17 (obvious typo vs 0.17 at 10m / 0.19 at 2m); SD omitted
        },
        "China Medical University; 45 healthy volunteers aged 18-35 (midpoint 26.5); 200 Hz supine 5-min ECG; LF/HF SE typo (10.17) omitted.",
    )

    # 15. Liu H 2023 (PMC10282182) - Chinese PLA General Hospital healthy young adults, N=41 (10-min supine baseline)
    liu_age = cochrane_combine([(22, 22.6, 2.1), (19, 23.6, 2.5)])
    liu_rr = cochrane_combine([(22, 985, 152), (19, 995, 184)])
    liu_sdnn = cochrane_combine([(22, 71, 25), (19, 67, 28)])
    liu_rmssd = cochrane_combine([(22, 60, 28), (19, 61, 39)])
    liu_lf = cochrane_combine([(22, 1154, 1019), (19, 1172, 1139)])
    liu_hf = cochrane_combine([(22, 1307, 1075), (19, 1598, 2167)])
    liu_tp = cochrane_combine([(22, 2615, 2046), (19, 2908, 3226)])
    liu_lfhf = cochrane_combine([(22, 1.11, 1.02), (19, 1.34, 1.48)])
    add_study(
        "Liu_2023_Beijing", "Liu H", 2023, "PMC10282182", "37351421", "10.3389/fnins.2023.1197598",
        "Mainland China", "Beijing", "College students",
        41, 24, 17, liu_age[0], liu_age[1], "Young adults", 10.0, "Supine", "ECG",
        "Mean ± SD (pooled 2 baseline arms)", "Table 1 & Table 3 (Baseline)",
        {
            "RR_mean": ("mean_sd", *liu_rr),
            "SDNN": ("mean_sd", *liu_sdnn),
            "RMSSD": ("mean_sd", *liu_rmssd),
            "LF": ("mean_sd", *liu_lf),
            "HF": ("mean_sd", *liu_hf),
            "TP": ("mean_sd", *liu_tp),
            "LF_HF": ("mean_sd", *liu_lfhf),
        },
        "PLA General Hospital / BSU healthy students; Lead II Biopac MP160 ECG + Kubios 2.2; 10-min supine baseline (sensitivity stratum).",
    )

    # 16. Li L 2025 (PMC12644030) - Hunan University of Medicine healthy college students, N=35
    # Same 35 subjects across 3 washout baselines; take arithmetic mean of 3 independent day baselines to avoid triple-counting n=35.
    add_study(
        "Li_2025_Huaihua", "Li L", 2025, "PMC12644030", "41307072", "10.3389/fnhum.2025.1676863",
        "Mainland China", "Huaihua", "College students",
        35, 15, 20, 19.3, 0.5, "18-25", 5.0, "Supine", "ECG",
        "Mean ± SD (avg of 3 washout baselines)", "Table 1 & Table 2 (Baseline)",
        {
            "SDNN": ("mean_sd", round((58.58 + 54.01 + 62.14) / 3, 2), round(math.sqrt((20.36**2 + 18.49**2 + 25.92**2) / 3), 2)),
            "RMSSD": ("mean_sd", round((52.65 + 47.59 + 60.06) / 3, 2), round(math.sqrt((27.86**2 + 21.10**2 + 35.67**2) / 3), 2)),
            "LF": ("mean_sd", round((918.00 + 819.17 + 892.57) / 3, 2), round(math.sqrt((631.32**2 + 613.39**2 + 751.28**2) / 3), 2)),
            "HF": ("mean_sd", round((1291.17 + 935.31 + 1830.14) / 3, 2), round(math.sqrt((1216.29**2 + 687.32**2 + 2191.51**2) / 3), 2)),
            "TP": ("mean_sd", round((3272.43 + 2881.03 + 3937.46) / 3, 2), round(math.sqrt((1997.40**2 + 1791.39**2 + 3358.60**2) / 3), 2)),
        },
        "Hunan University of Medicine; 10-min supine rest + 5-min ECG baseline; 3 washout-day baselines averaged with n=35 (no repeated counting).",
        narrow_young_adult=True,
    )

    # 17. Wu DW 2022 (PMC9225566) - Kaohsiung Municipal Siaogang Hospital HC, N=34
    add_study(
        "Wu_2022_Kaohsiung", "Wu DW", 2022, "PMC9225566", "35743745", "10.3390/jpm12060960",
        "Taiwan, China", "Kaohsiung", "Health-checkup controls",
        34, 18, 16, 61.38, 7.56, ">37 (older)", 5.0, "Seated", "ECG",
        "Mean ± SD", "Table 1 (HC Group)",
        {
            "HR": ("mean_sd", 71.86, 8.77),
            "SDNN": ("mean_sd", 26.19, 9.51),
            "LF_HF": ("mean_sd", 1.26, 1.25),
        },
        "Kaohsiung Siaogang Hospital HC free of severe physical/mental illness; Lead II 2048 Hz 5-min ECG; LF/HF ms2/Hz PSD columns excluded from ms2.",
    )

    # 18. Chen H 2023 (PMC10729458) - Hong Kong community non-frail older adults, N=33 (5-min Lying)
    add_study(
        "Chen_2023_HongKong", "Chen H", 2023, "PMC10729458", "38114894", "10.1186/s12877-023-04585-8",
        "Hong Kong, China", "Hong Kong", "Community healthy older adults",
        33, 3, 30, 59.27, 6.55, ">=50", 5.0, "Supine", "ECG",
        "Median (IQR width)", "Table 1 & Table 2 (Non-frail Lying)",
        {
            "SDNN": ("med_iqr_width", 25.05, 11.93),
            "RMSSD": ("med_iqr_width", 29.54, 16.87),
            "LF": ("med_iqr_width", 136.29, 217.69),
            "HF": ("med_iqr_width", 210.34, 247.38),
            "LF_HF": ("med_iqr_width", 0.77, 1.15),
        },
        "Hong Kong non-frail community adults >=50y; 4/33 reported comorbidities; Polar H10 chest ECG + Kubios 3.5.0, 5-min lying (seated/standing saved separately for posture pairing).",
    )

    # 19. Chen S 2026 (PMC13130245) - Sun Yat-sen University 3rd Affiliated Hospital HC, N=30 (10-min supine rest)
    add_study(
        "Chen_2026_Guangzhou", "Chen S", 2026, "PMC13130245", "41693403", "10.1017/neu.2026.10064",
        "Mainland China", "Guangzhou", "Healthy controls",
        30, 6, 24, 24.47, 4.25, "18-44", 10.0, "Supine", "ECG",
        "Mean ± SD", "Table 1 & Table 2 (HC RS-HRV)",
        {
            "SDNN": ("mean_sd", 41.6, 14.9),
            "RMSSD": ("mean_sd", 50.5, 21.2),
            "pNN50": ("mean_sd", 32.2, 20.2),
            "LF_HF": ("mean_sd", 0.65, 0.40),
        },
        "Han Chinese HC screened via SCID-5 & HAMD<8; 4100 Hz ECG + Kubios Premium; 10-min supine awake rest (sensitivity stratum).",
    )

    # 20. Geng D 2022a (PMC9632923) - Hebei Univ of Tech Tianjin healthy young volunteers, N=24 analyzed (27 recruited, 3 excluded)
    add_study(
        "Geng_2022a_Tianjin", "Geng D", 2022, "PMC9632923", "36327249", "10.1371/journal.pone.0277090",
        "Mainland China", "Tianjin", "Healthy young volunteers",
        24, None, None, 24.08, 1.02, "Young adults", 5.0, "Seated", "ECG",
        "Mean ± SD", "Table 1, Table 2 & Table 4 (Morning Baseline, n=24 analyzed)",
        {
            "HR": ("mean_sd", 74.88, 7.87),
            "SDNN": ("mean_sd", 46.37, 13.25),
            "RMSSD": ("mean_sd", 31.72, 11.83),
            "pNN50": ("mean_sd", 12.15, 13.77),
            "TP": ("mean_sd", 1870.99, 1105.42),
            "LF": ("mean_sd", 545.70, 396.55),
            "HF": ("mean_sd", 314.79, 186.78),
            "LF_HF": ("mean_sd", 2.22, 1.51),
        },
        "Hebei Univ of Tech; 27 recruited, 3 excluded (abnormal ECG/respiration), n=24 analyzed (Table 4: 15+9=24); PC-80B 1024 Hz ECG 5-min morning baseline. Same lab/year as Geng_2022b (potential campus volunteer pool overlap noted).",
        narrow_young_adult=True,
    )

    # 21. Zhong Z 2022 (PMC9500473) - Army Medical University Chongqing healthy young males, N=24 (Sham 12 + RIPC 12 normoxic day 1)
    zh_age = cochrane_combine([(12, 24.17, 1.99), (12, 23.75, 1.29)])
    zh_rr = cochrane_combine([(12, 1121.92, 169.15), (12, 1018.58, 158.56)])
    zh_hr = cochrane_combine([(12, 54.50, 8.40), (12, 60.33, 9.32)])
    zh_pnn50 = cochrane_combine([(12, 41.85, 25.65), (12, 32.46, 21.12)])
    zh_lfnu = cochrane_combine([(12, 41.58, 16.28), (12, 56.55, 21.31)])
    zh_hfnu = cochrane_combine([(12, 58.38, 16.30), (12, 43.37, 21.33)])
    # Median/IQR arms converted individually via Luo-Wan then pooled via Cochrane
    def pool_med_arms(a1, a2):
        m1, s1 = luo_wan_mean_sd(a1[1], a1[0], a1[2], 12)
        m2, s2 = luo_wan_mean_sd(a2[1], a2[0], a2[2], 12)
        return cochrane_combine([(12, m1, s1), (12, m2, s2)])
    zh_sdnn = pool_med_arms((51.70, 34.98, 76.45), (40.85, 35.43, 62.43))
    zh_rmssd = pool_med_arms((57.55, 43.43, 111.68), (43.95, 38.10, 72.68))
    zh_lf = pool_med_arms((960.00, 368.75, 1354.75), (825.00, 596.75, 1996.25))
    zh_hf = pool_med_arms((1027.00, 503.25, 2906.75), (563.00, 281.75, 1869.00))
    zh_tp = pool_med_arms((2285.0, 1049.75, 4304.0), (1554.50, 1005.50, 4007.75))
    zh_lfhf = pool_med_arms((0.81, 0.37, 1.00), (1.40, 0.64, 2.23))
    add_study(
        "Zhong_2022_Chongqing", "Zhong Z", 2022, "PMC9500473", "36160840", "10.3389/fphys.2022.950086",
        "Mainland China", "Chongqing", "Healthy young males",
        24, 24, 0, zh_age[0], zh_age[1], "Young males", 5.0, "Supine", "ECG",
        "Mixed Mean±SD / Median(IQR) pooled", "Table 1 & Table 3 (Day 1 Normoxic)",
        {
            "RR_mean": ("mean_sd", *zh_rr),
            "HR": ("mean_sd", *zh_hr),
            "SDNN": ("mean_sd", *zh_sdnn),
            "RMSSD": ("mean_sd", *zh_rmssd),
            "pNN50": ("mean_sd", *zh_pnn50),
            "LF": ("mean_sd", *zh_lf),
            "HF": ("mean_sd", *zh_hf),
            "LF_nu": ("mean_sd", *zh_lfnu),
            "HF_nu": ("mean_sd", *zh_hfnu),
            "TP": ("mean_sd", *zh_tp),
            "LF_HF": ("mean_sd", *zh_lfhf),
        },
        "Army Medical Univ healthy males at low altitude (400m normoxic day 1); Polar H10 + Kubios 3.3.1, 5-min supine rest.",
        narrow_young_adult=True,
    )

    # 22. Goldbeck F 2021 (PMC8208883) - Shanghai Univ of Sport Chinese subsample, N=18 (7-min supine rest)
    add_study(
        "Goldbeck_2021_Shanghai", "Goldbeck F", 2021, "PMC8208883", "34211574", "10.1155/2021/6673190",
        "Mainland China", "Shanghai", "Healthy adults (Qigong practitioners)",
        18, 7, 11, 28.81, 11.56, "Adults", 7.0, "Supine", "ECG",
        "Mean ± SE (converted to SD)", "Table 1 & Table 7 (Chinese sample RS0)",
        {
            "HR": ("mean_se", 62.08, 1.64),
            "SDNN": ("mean_se", 63.45, 6.75),
            "RMSSD": ("mean_se", 63.99, 9.43),
        },
        "Shanghai Univ of Sport Chinese subsample (n=18 valid HRV of 21 recruited); 7-min supine initial rest RS0 (sensitivity stratum).",
    )

    # 23. Geng D 2022b (PMC8830655) - Hebei Univ of Tech healthy college students Study 1, N=14
    add_study(
        "Geng_2022b_Tianjin", "Geng D", 2022, "PMC8830655", "35143576", "10.1371/journal.pone.0263833",
        "Mainland China", "Tianjin", "College students",
        14, 8, 6, 23.42, 1.29, "College students", 5.0, "Seated", "ECG",
        "Mean ± SD", "Table 2 (taVNS Baseline)",
        {
            "SDNN": ("mean_sd", 53.4, 2.2),
            "RMSSD": ("mean_sd", 40.5, 2.9),
            "pNN50": ("mean_sd", 20.9, 2.4),
            "LF": ("mean_sd", 661.1, 380.8),
            "HF": ("mean_sd", 303.2, 14.1),
            "LF_HF": ("mean_sd", 2.1, 1.1),
            "TP": ("mean_sd", 2216.7, 875.1),
        },
        "Hebei Univ of Tech Study 1 (distinct experimental protocol from PMC9632923, though same lab/year campus volunteer pool); 10-min rest + 5-min block seated ECG.",
        narrow_young_adult=True,
    )

    # 24. Yijing Z 2015 (PMC4475552) - China Astronaut Research & Training Center Beijing healthy males, N=10
    add_study(
        "Yijing_2015_Beijing", "Yijing Z", 2015, "PMC4475552", "26137491", "10.1155/2015/687020",
        "Mainland China", "Beijing", "Healthy young males",
        10, 10, 0, 23.27, 1.60, "21-26", 5.0, "Seated", "ECG",
        "Mean ± SE (converted to SD)", "Table 1 & Table 2 (Control IGI)",
        {
            "HR": ("mean_se", 78.82, 3.22),
            "SDNN": ("mean_se", 59.03, 3.34),
            "RMSSD": ("mean_se", 33.54, 2.32),
            "pNN50": ("mean_se", 12.75, 3.02),
            "LF": ("mean_se", 491.0, 41.6),
            "HF": ("mean_se", 243.5, 26.9),
            "LF_nu": ("mean_se", 67.09, 2.10),
            "HF_nu": ("mean_se", 32.91, 2.10),
            "TP": ("mean_se", 1207.4, 112.9),
            "LF_HF": ("mean_se", 2.18, 0.26),
        },
        "China Astronaut Research & Training Center control group (n=10 healthy males seated still); 3-lead 250 Hz ECG, 5-min window.",
        narrow_young_adult=True,
    )

    if excluded is not None:
        add_excluded_candidates(add_study, excluded)

    return studies


def add_excluded_candidates(add_study, sink: list[dict]) -> None:
    """The three candidates behind `excluded_outside_bounds.csv`.

    Each was excluded by a protocol, reporting or plausibility rule (see
    scripts/02b_generate_manual_log.py) and also has a five-minute cohort mean outside
    PLAUSIBILITY_BOUNDS. They never enter the main dataset; scripts/04_analyze_norms.py
    re-includes them in one sensitivity layer. Values were verified verbatim against the
    cached JATS XML on 2026-12-12.
    """
    # X1. Kong S 2026 (PMC13141333) - Anhui (Bengbu Medical University); male community healthy controls, N=50
    add_study(
        "Kong_2026_Anhui", "Kong S", 2026, "PMC13141333", "41872840", "10.1186/s12888-026-08000-5",
        "Mainland China", "Anhui", "Community healthy controls (male)",
        50, 50, 0, 35.4, 8.332, "18-55 (matched to patient groups)", 5.0, "Seated", "Unspecified",
        "Mean ± SD", "Table 1 (HC group, n=50)",
        {
            "HR": ("mean_sd", 76.12, 10.54),
            "SDNN": ("mean_sd", 40.045, 8.64),
            "RMSSD": ("mean_sd", 7.071, 2.383),
            "LF_nu": ("mean_sd", 65.3, 10.2),
            "HF_nu": ("mean_sd", 34.7, 10.2),
            "LF_HF": ("mean_sd", 2.334, 1.679),
        },
        "Excluded: the report names a Spirit biofeedback system but not the sensor type or signal "
        "principle (modular device); RMSSD 7.071 ms is also below the 18 ms plausibility bound. Seated, "
        "5 min after 5-10 min adaptation, with visual cues to keep breathing at 12-15/min. LFn/HFn are "
        "reported on a 0-1 scale and multiplied by 100 here. Not part of the synthesis.",
        _sink=sink,
    )

    # X2. Zhang Y 2025 (PMC12074143) - Beijing Sport University sedentary college students; three randomized
    #     pre-exercise baseline arms (ATE n=10, HIIT n=13, SIE n=12; text reports 34 analyzed) pooled with the
    #     Cochrane formula
    z_age = cochrane_combine([(10, 20.6, 2.4), (13, 21.7, 4.2), (12, 21.2, 2.8)])
    z_sdnn = cochrane_combine([(10, 80.17, 103.61), (13, 111.54, 134.2), (12, 114.26, 137.74)])
    z_rmssd = cochrane_combine([(10, 95.79, 151.48), (13, 135.28, 169.13), (12, 138.07, 173.07)])
    z_lfnu = cochrane_combine([(10, 61.32, 20.65), (13, 55.49, 19.27), (12, 66.12, 15.59)])
    z_hfnu = cochrane_combine([(10, 38.61, 20.57), (13, 44.27, 19.15), (12, 33.76, 15.51)])
    z_lfhf = cochrane_combine([(10, 2.72, 2.85), (13, 1.8, 1.49), (12, 2.91, 2.51)])
    add_study(
        "Zhang_2025_Beijing", "Zhang Y", 2025, "PMC12074143", "40355219", "10.1097/MD.0000000000042346",
        "Mainland China", "Beijing", "Sedentary college students",
        35, 9, 26, z_age[0], z_age[1], "18-30", 5.0, "Supine", "ECG",
        "Mean ± SD (pooled 3 baseline arms)",
        "Table 1 (baseline characteristics) & HRV table 'Effects of a single bout of exercise on HRV' (Baseline column)",
        {
            "SDNN": ("mean_sd", z_sdnn[0], z_sdnn[1]),
            "RMSSD": ("mean_sd", z_rmssd[0], z_rmssd[1]),
            "LF_nu": ("mean_sd", z_lfnu[0], z_lfnu[1]),
            "HF_nu": ("mean_sd", z_hfnu[0], z_hfnu[1]),
            "LF_HF": ("mean_sd", z_lfhf[0], z_lfhf[1]),
        },
        "Excluded: baseline SDNN and RMSSD outside the 20-80 / 18-75 ms plausibility bounds in all "
        "three arms (SD > mean in each). Supine 10-min baseline analysed in 5-min segments; Polar V800 "
        "heart-rate monitor. Not part of the synthesis.",
        _sink=sink,
    )

    # X3. Wang X 2015 (PMC4433678) - Gannan Normal University; healthy male students, N=10 (Before GUASHA)
    add_study(
        "Wang_2015_Ganzhou", "Wang X", 2015, "PMC4433678", "26120346", "10.1155/2015/268471",
        "Mainland China", "Ganzhou", "Healthy male university students",
        10, 10, 0, None, None, "University students (age reported for the full sample of 25 only)",
        5.0, "Seated", "Unspecified",
        "Mean ± SD", "Time-domain table (Healthy, n=10; Before GUASHA)",
        {
            "SDNN": ("mean_sd", 152.82, 90.37),
            "RMSSD": ("mean_sd", 149.37, 90.59),
            "pNN50": ("mean_sd", 45.011, 16.03),
        },
        "Excluded: fixed-rate paced breathing (1 breath/4 s, 0.25 Hz) with an electric metronome; SDNN "
        "and RMSSD are also outside the plausibility bounds. The report is inconsistent on the sensor "
        "(ear sensor in the methods, chest-wall electrodes elsewhere). Not part of the synthesis.",
        _sink=sink,
    )


def outside_bounds(row: dict) -> list[str]:
    """Metrics of this row whose reported five-minute mean lies outside PLAUSIBILITY_BOUNDS."""
    out = []
    for metric, (lo, hi) in PLAUSIBILITY_BOUNDS.items():
        v = row.get(f"{metric}_mean")
        if v not in ("", None) and not (lo <= float(v) <= hi):
            out.append(metric)
    return out


def check_plausibility(studies: list[dict], excluded: list[dict]) -> None:
    """Included five-minute cohorts must respect the bounds and every excluded candidate must
    violate at least one of them, so the two files cannot drift apart silently."""
    for s in studies:
        if s["strict_5min"]:
            bad = outside_bounds(s)
            assert not bad, f"Included cohort {s['study_id']} outside plausibility bounds: {bad}"
    for e in excluded:
        assert outside_bounds(e), f"{e['study_id']} is listed as excluded outside bounds but respects them"


def build_sex_stratified() -> list[dict]:
    """Sex-stratified verified benchmarks from the two largest sex-disaggregated Chinese 5-min ECG cohorts."""
    return [
        {
            "study_id": "Wang_2026_Anqing",
            "pmcid": "PMC13263787",
            "age_group": "College students (19.6 ± 1.0 y)",
            "posture": "Supine 5-min ECG",
            "sex": "Male",
            "n": 784,
            "report_type": "Median (Q1, Q3)",
            "HR": "74.00 (66.00, 83.00)",
            "SDNN": "50.78 (38.28, 67.25)",
            "RMSSD": "38.20 (24.17, 56.92)",
            "pNN50": "7.32 (1.75, 16.34)",
            "LF": "326.81 (187.41, 577.35)",
            "HF": "254.63 (105.16, 573.44)",
            "LF_nu": "46.01 (34.68, 57.07)",
            "HF_nu": "35.48 (22.72, 49.09)",
            "LF_HF": "1.34 (0.78, 2.34)",
        },
        {
            "study_id": "Wang_2026_Anqing",
            "pmcid": "PMC13263787",
            "age_group": "College students (19.6 ± 1.0 y)",
            "posture": "Supine 5-min ECG",
            "sex": "Female",
            "n": 2396,
            "report_type": "Median (Q1, Q3)",
            "HR": "75.00 (68.00, 82.00)",
            "SDNN": "48.84 (37.52, 62.82)",
            "RMSSD": "41.45 (27.71, 60.41)",
            "pNN50": "8.93 (2.43, 19.42)",
            "LF": "251.00 (143.62, 454.83)",
            "HF": "333.33 (146.11, 690.14)",
            "LF_nu": "36.26 (26.05, 47.85)",
            "HF_nu": "48.40 (33.99, 61.00)",
            "LF_HF": "0.76 (0.45, 1.29)",
        },
        {
            "study_id": "Chang_2024_Kaohsiung",
            "pmcid": "PMC11207773",
            "age_group": "Healthy adults (20-70 y, mean 39.3)",
            "posture": "Seated 5-min ECG",
            "sex": "Male",
            "n": 137,
            "report_type": "Mean ± SD",
            "HR": "",
            "SDNN": "41.50 ± 16.80",
            "RMSSD": "28.17 ± 13.83",
            "pNN50": "",
            "LF": "lnLF 4.76 ± 1.26",
            "HF": "lnHF 4.41 ± 1.29",
            "LF_nu": "",
            "HF_nu": "",
            "LF_HF": "ln(LF/HF) 0.35 ± 1.05",
        },
        {
            "study_id": "Chang_2024_Kaohsiung",
            "pmcid": "PMC11207773",
            "age_group": "Healthy adults (20-70 y, mean 39.3)",
            "posture": "Seated 5-min ECG",
            "sex": "Female",
            "n": 174,
            "report_type": "Mean ± SD",
            "HR": "",
            "SDNN": "42.30 ± 15.87",
            "RMSSD": "33.96 ± 17.23",
            "pNN50": "",
            "LF": "lnLF 4.63 ± 1.04",
            "HF": "lnHF 4.80 ± 1.19",
            "LF_nu": "",
            "HF_nu": "",
            "LF_HF": "ln(LF/HF) -0.17 ± 1.01",
        },
    ]


def build_prisma_counts(studies: list[dict], excluded: list[dict] | None = None) -> dict:
    search_meta = json.loads((RAW_DIR / "pmc_search_results.json").read_text(encoding="utf-8"))
    auto_log = pd.read_csv(RAW_DIR / "screening_log_auto.csv")
    manual_log = pd.read_csv(EXT_DIR / "manual_verification_log.csv")

    title_excl = auto_log[(auto_log["stage"] == "title_screen") & (auto_log["status"] == "exclude")]
    auto_ft_excl = auto_log[(auto_log["stage"] == "fulltext_auto_filter") & (auto_log["status"] == "exclude")]
    manual_excl = manual_log[manual_log["decision"] == "exclude"]
    manual_inc = manual_log[manual_log["decision"] == "include"]

    assert len(manual_log) == int((auto_log["reason"] == "candidate_for_manual_verification").sum()), (
        "Manual audit log count must equal automated fulltext pass count."
    )
    assert set(manual_inc["pmcid"]) == {s["pmcid"] for s in studies}, (
        "Included PMCIDs in manual_verification_log.csv must exactly match china_hrv_studies.csv."
    )

    n_included = len(studies)
    n_strict_5min = sum(1 for s in studies if s["strict_5min"])
    n_participants = sum(s["n"] for s in studies)
    n_participants_strict_5min = sum(s["n"] for s in studies if s["strict_5min"])
    n_ecg_strict = sum(1 for s in studies if s["strict_5min"] and s["sensor"] == "ECG")
    n_ecg_strict_n = sum(s["n"] for s in studies if s["strict_5min"] and s["sensor"] == "ECG")
    n_ppg_strict = sum(1 for s in studies if s["strict_5min"] and s["sensor"] == "PPG")
    n_ppg_strict_n = sum(s["n"] for s in studies if s["strict_5min"] and s["sensor"] == "PPG")

    return {
        "search_date": search_meta["search_date"],
        "database": search_meta["database"],
        "query_hits": search_meta["query_counts"],
        "records_identified_sum": sum(search_meta["query_counts"].values()),
        "unique_records_screened": search_meta["total_unique_retrieved"],
        "excluded_at_title_screen": int(len(title_excl)),
        "title_exclusion_breakdown": title_excl["reason"].value_counts().to_dict(),
        "fulltext_xml_assessed": int(len(auto_log[(auto_log["stage"] == "title_screen") & (auto_log["status"] == "pass")])),
        "excluded_at_auto_fulltext": int(len(auto_ft_excl)),
        "auto_fulltext_exclusion_breakdown": auto_ft_excl["reason"].value_counts().to_dict(),
        "manual_table_verification_assessed": int(len(manual_log)),
        "excluded_at_manual_verification": int(len(manual_excl)),
        "manual_exclusion_breakdown": manual_excl["category"].value_counts().to_dict(),
        "studies_included_total": n_included,
        "studies_included_strict_5min": n_strict_5min,
        "studies_included_7_to_10min": n_included - n_strict_5min,
        "participants_total": n_participants,
        "participants_strict_5min": n_participants_strict_5min,
        "strict_5min_ecg_studies": n_ecg_strict,
        "strict_5min_ecg_n": n_ecg_strict_n,
        "strict_5min_ppg_studies": n_ppg_strict,
        "strict_5min_ppg_n": n_ppg_strict_n,
        "plausibility_bounds_ms": {k: list(v) for k, v in PLAUSIBILITY_BOUNDS.items()},
        "excluded_outside_bounds_reincluded_in_sensitivity": len(excluded or []),
        "manual_log_decision_origin": (
            manual_log["decision_origin"].value_counts().to_dict()
            if "decision_origin" in manual_log.columns
            else {}
        ),
    }


def main() -> None:
    excluded: list[dict] = []
    studies = build_studies(excluded)
    check_plausibility(studies, excluded)
    df = pd.DataFrame(studies)
    out_csv = EXT_DIR / "china_hrv_studies.csv"
    df.to_csv(out_csv, index=False, encoding="utf-8-sig")

    sex_df = pd.DataFrame(build_sex_stratified())
    sex_df.to_csv(EXT_DIR / "sex_stratified_chinese_hrv.csv", index=False, encoding="utf-8-sig")

    # Candidates excluded outside the plausibility bounds; only scripts/04 re-includes them (sensitivity layer).
    excluded_df = pd.DataFrame(excluded)
    excluded_df["synthesis_role"] = "excluded_outside_bounds_sensitivity_only"
    excluded_df.to_csv(EXT_DIR / "excluded_outside_bounds.csv", index=False, encoding="utf-8-sig")

    prisma = build_prisma_counts(studies, excluded)
    (EXT_DIR / "prisma_counts.json").write_text(
        json.dumps(prisma, ensure_ascii=False, indent=2), encoding="utf-8"
    )

    print(f"Built {out_csv}: {len(df)} studies, total N={df['n'].sum()} (strict 5-min: {df['strict_5min'].sum()} studies, N={df.loc[df['strict_5min'], 'n'].sum()})")
    print(f"Built excluded_outside_bounds.csv: {len(excluded_df)} candidates (sensitivity use only)")
    print("Age groups:\n", df.groupby("age_group")["n"].agg(["count", "sum"]))
    print("Postures:\n", df.groupby("posture")["n"].agg(["count", "sum"]))
    print("Sensors:\n", df.groupby("sensor")["n"].agg(["count", "sum"]))


if __name__ == "__main__":
    main()
