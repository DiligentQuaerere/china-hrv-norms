# China-HRV-Norms (2010–2026)

**English** | [简体中文](README_zh.md)

[![DOI](https://zenodo.org/badge/DOI/10.5281/zenodo.24741127.svg)](https://doi.org/10.5281/zenodo.24741127)

**A Reproducible Quantitative Systematic Review & Pooled Baseline of Short-Term (5-Minute) Resting Heart Rate Variability in Chinese Adult Cohorts**

---

## Why This Project?

Nunan et al. (2010) provide a historical summary of short-term HRV across 44 published studies. This project assembles traceable cohort data for adults recruited in mainland China, Taiwan, and Hong Kong.

The PubMed Central search and XML filters yielded 162 candidates, each with a recorded decision and its origin: 24 inclusion entries and 60 hand-written exclusion notes, plus 78 rule-based exclusions inferred from titles and table text. Three otherwise eligible candidates are excluded by protocol, reporting or plausibility rules and are re-included in one sensitivity layer. The synthesis includes **24 cohorts (7,138 participants)**, with **21 cohorts (7,049 participants)** in the primary five-minute analysis. Health eligibility varied, and some cohorts included participants with chronic conditions.

---

## Key Findings

1. **Pooled five-minute estimates in the included cohorts were lower than the historical summaries in Nunan (2010).** The comparison is descriptive.
   - **SDNN**: Chinese RE pooled mean **44.45 ms** (DL 95% CI: 40.60–48.29; HKSJ 95% CI: 39.95–48.94) vs. Nunan 50 ms (**−11.1%**).
   - **RMSSD**: **35.91 ms** (DL: 31.79–40.03; HKSJ: 31.51–40.31) vs. Nunan 42 ms (**−14.5%**).
   - **Absolute spectral powers diverge sharply**: LF **378.96 ms²** vs. 519 ms² (**−27.0%**); HF **303.44 ms²** vs. 657 ms² (**−53.8%**); **LF/HF** **1.68** vs. 2.8 (**−40.0%**).
   - **Normalized spectral units (`LFnu` / `HFnu`)**: The overall pool gives LFnu **53.34 nu** and HFnu **44.12 nu**, but normalized scales are unreliable across cohorts: Wang 2026 reports `LFnorm + HFnorm = 83.55 ≠ 100` and Aimaier 2022 reports `55.9 + 48.0 = 103.9`, both with unverifiable denominators. The verified standard-scale subset is small and **exploratory only** (k = 4, N = 157: LFnu = 56.68, HFnu = 43.30); normalized units are therefore not treated as a validated comparison against Nunan (2010).
2. **Pooled estimates varied by cohort mean age.**
   - **Narrow-age young adult / college pool** (8 five-minute cohorts selected for young age profiles, N = 3,478): **SDNN = 50.09 ms** (DL: 46.01–54.16; HKSJ: 42.06–58.12), **RMSSD = 40.24 ms** (DL: 37.13–43.34; HKSJ: 34.08–46.39).
   - **Cohort mean age ≥50 years:** SDNN 36.10 ms and RMSSD 30.13 ms. The Wuhan sample, itself spanning 20–74 years, accounted for 1,978 of the 2,164 participants contributing SDNN in this stratum.
   - *Ecological caveat*: General age strata (`Young <30`, `Middle 30–49`, `Older ≥50`) are grouped by **study mean age**, not individual participant age (several studies span 20–79 years). For young university samples, prefer `data/processed/pooled_norms_narrow_young.csv`.
3. **Association with cohort mean age (univariable analysis of five-minute data):**
   - **SDNN**: **−4.31 ms per decade** (weighted $R^2 = 0.382$, $p = 0.0028$; Spearman $\rho = -0.666$, $p = 0.0010$).
   - **RMSSD**: **−4.16 ms per decade** (weighted $R^2 = 0.387$, $p = 0.0034$; Spearman $\rho = -0.669$, $p = 0.0013$).
4. **Descriptive comparison of supine and seated cohorts:**
   - **Supine**: RMSSD **39.15 ms** (k = 9, N = 3,706), HF **519.59 ms²** (k = 5, N = 3,472), **LF/HF = 1.10 (DL 95% CI: 0.86–1.34)** (k = 6, N = 3,548).
   - **Seated**: RMSSD **33.44 ms** (−15%; k = 10, N = 3,254), HF **235.21 ms²** (−55%; k = 7, N = 2,752), **LF/HF = 2.33 (1.70–2.96)** (**+112%**; Wald CIs non-overlapping while HKSJ CIs overlap, so the between-strata difference is descriptive rather than formally tested; k = 6, N = 2,192). Posture standardization is strongly recommended for short-term HRV protocols.
5. **Sensitivity transparency (all layers reported below):**
   - Time-domain metrics (`SDNN`, `RMSSD`) are stable across ECG-only and leave-two-largest-out checks (< 0.5 ms drift; max observed 0.37 ms).
   - However, restricting to **original Mean ± SD studies only (excluding Luo–Wan median conversions)** shifts SDNN to 47.24 ms (+6.3%), RMSSD to 37.63 ms (+4.8%), and **LF/HF to 1.96 (+16.7%)**, reflecting right-skewness and the dominance of median-reporting large community cohorts.
   - Adding back the 3 candidates excluded by protocol, reporting or plausibility rules moves SDNN to 45.07 ms and RMSSD to 36.25 ms; added alone, Kong (2026) lowers RMSSD to 34.73 ms.
   - Leave-one-cohort-out analysis moves pooled SDNN between 43.76 and 45.45 ms and RMSSD between 35.12 and 36.72 ms; the cohorts with fewer than 500 participants are the same 19 as in the leave-two-largest-out layer.

---

## Comparison Table: Chinese 5-Min Baseline vs. Nunan et al. (2010)

*(Auto-rendered from `data/processed/comparison_vs_nunan2010.csv` via `scripts/06_render_readme_tables.py`)*

<!-- AUTO:COMPARISON_TABLE:START -->
| Metric | Unit | Nunan (2010) Mean ± SD (Range) | China 5-min k (N) | China Unweighted Mean ± SD | China RE Mean (DL 95% CI) | HKSJ 95% CI | China N-Weighted | Δ RE vs. Nunan | Young (<30 y) | Older (≥50 y) |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| Mean RR | ms | 926 ± 90 (785–1160) | 5 (425) | 867.48 ± 123.96 | 861.15 (794.38–927.92) | 713.19–1009.11 | 841.86 | -7.0% | 896.79 | — |
| **SDNN** | ms | 50 ± 16 (32–93) | 21 (7,049) | 44.82 ± 9.85 | **44.45** (40.60–48.29) | 39.95–48.94 | 44.00 | **-11.1%** | 50.10 | 36.10 |
| **RMSSD** | ms | 42 ± 15 (19–75) | 20 (7,015) | 36.83 ± 9.78 | **35.91** (31.79–40.03) | 31.51–40.31 | 34.66 | **-14.5%** | 40.32 | 30.13 |
| LF | ms² | 519 ± 291 (193–1009) | 12 (6,224) | 482.54 ± 266.04 | 378.96 (333.06–424.85) | 262.37–495.54 | 314.73 | **-27.0%** | 604.35 | 208.19 |
| HF | ms² | 657 ± 777 (83–3630) | 12 (6,224) | 452.95 ± 410.23 | 303.44 (239.81–367.07) | 175.46–431.41 | 298.69 | **-53.8%** | 331.77 | 172.46 |
| **LF/HF** | ratio | 2.8 ± 2.6 (1.1–11.6) | 15 (5,918) | 1.71 ± 0.88 | **1.68** (1.38–1.97) | 1.13–2.22 | 1.42 | **-40.0%** | 2.13 | 1.44 |
<!-- AUTO:COMPARISON_TABLE:END -->

*\*Note on `LFnu` / `HFnu`: The 6-study pool includes Wang (2026, N = 3,180) with `LFnorm + HFnorm = 83.55 ≠ 100` and Aimaier (2022) with `55.9 + 48.0 = 103.9`; both denominators are unverifiable. The verified standard-scale row below (k = 4, N = 157: LFnu = 56.68, HFnu = 43.30) is exploratory only.*

---

## Sensitivity Analyses (Strict 5-Min Pool)

<!-- AUTO:SENSITIVITY_TABLE:START -->
| Sensitivity Layer | SDNN (ms) | RMSSD (ms) | LF/HF (ratio) | LFnu (nu) | HFnu (nu) |
| --- | --- | --- | --- | --- | --- |
| Primary: Strict 5-min (All) | 44.45 (k=21, N=7,049) | 35.91 (k=20, N=7,015) | 1.68 (k=13, N=5,795) | 53.34 (k=6, N=3,384) | 44.12 (k=6, N=3,384) |
| ECG-only (exclude PPG) | 44.23 (k=20, N=6,952) | 35.54 (k=19, N=6,918) | 1.68 (k=13, N=5,795) | 53.34 (k=6, N=3,384) | 44.12 (k=6, N=3,384) |
| Leave-two-largest-out (no Anqing/Wuhan) | 44.62 (k=19, N=1,891) | 36.02 (k=18, N=1,857) | 1.72 (k=11, N=637) | 56.59 (k=5, N=204) | 44.22 (k=5, N=204) |
| Original Mean±SD only (no Luo–Wan) | 47.24 (k=15, N=1,029) | 37.63 (k=14, N=995) | 1.96 (k=9, N=404) | 56.59 (k=5, N=204) | 44.22 (k=5, N=204) |
| Excluding cohorts with flagged nu values | 43.95 (k=19, N=3,822) | 35.30 (k=18, N=3,788) | 1.75 (k=11, N=2,568) | 56.68 (k=4, N=157) | 43.30 (k=4, N=157) |
| Primary + 3 cohorts excluded outside plausibility bounds (Kong 2026, Wang 2015, Zhang 2025) | 45.07 (k=24, N=7,144) | 36.25 (k=23, N=7,110) | 1.76 (k=15, N=5,880) | 55.78 (k=8, N=3,469) | 42.29 (k=8, N=3,469) |
| Cohorts with n < 500 only | 44.62 (k=19, N=1,891) | 36.02 (k=18, N=1,857) | 1.72 (k=11, N=637) | 56.59 (k=5, N=204) | 44.22 (k=5, N=204) |
| Without both Tianjin reports (Geng 2022a/b) | 43.81 (k=19, N=7,011) | 35.84 (k=18, N=6,977) | 1.60 (k=11, N=5,757) | 53.34 (k=6, N=3,384) | 44.12 (k=6, N=3,384) |
| Leave-one-cohort-out (min–max) | 43.76–45.45 | 35.12–36.72 | 1.48–1.76 | 50.55–56.59 | 42.61–46.18 |
<!-- AUTO:SENSITIVITY_TABLE:END -->

The last row re-includes the three candidates excluded by protocol, reporting or plausibility rules (Kong 2026, Wang 2015, Zhang 2025; values in `data/extracted/excluded_outside_bounds.csv`). Each is also reported on its own in `data/processed/sensitivity_plausibility_reinclusion.csv`. The rules and the bounds (SDNN 20–80 ms, RMSSD 18–75 ms on five-minute cohort means) are described in [METHODOLOGY.md](METHODOLOGY.md).

---

## Funnel-Plot Asymmetry (Five-Minute Pool)

Funnel-plot asymmetry is assessed with the Egger (1997) intercept test (standard normal deviate = mean/SE regressed on precision = 1/SE; intercept p reported under both conventional OLS and **HC3 heteroscedasticity-robust covariance**, the latter preferred under heterogeneity) and an **exploratory Kendall rank correlation between study means and their estimated sampling variances (SE²)**. Note this rank correlation is *not* the classic Begg–Mazumdar statistic, which centers and rescales effect estimates by a common-effect estimate (as implemented in R `meta::metabias`); ours is a simpler descriptive variant reported for transparency. The verdict column is **Egger(HC3)-based**; the Kendall correlation is reported alongside and never merged into it. Layers with k < 10 are flagged exploratory (Cochrane / `metabias` k.min threshold); metrics with k < 5 are omitted.

No primary metric met the nominal 0.05 threshold with Egger HC3. Total power met that threshold in the sensitivity analysis of originally reported means (six cohorts, p = 0.020). The exploratory Kendall correlations were positive. Sampling variance reflects within-cohort dispersion as well as sample size, and the tests leave the cause of the observed patterns uncertain.

<!-- AUTO:PUBBIAS_TABLE:START -->
| Layer | Metric | k | Egger β₀ | p (OLS) | p (HC3) | Kendall τ | Kendall p | Egger verdict | Power |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| Primary: all studies with SD (incl. Luo–Wan) | SDNN | 21 | 1.055 | 0.730 | 0.835 | 0.409 | 0.009 | no egger asymmetry | k at least 10 |
| Primary: all studies with SD (incl. Luo–Wan) | RMSSD | 20 | 7.061 | 0.026 | 0.171 | 0.453 | 0.005 | no egger asymmetry | k at least 10 |
| Primary: all studies with SD (incl. Luo–Wan) | pNN50 | 9 | 4.125 | 0.133 | 0.520 | 0.444 | 0.119 | no egger asymmetry | exploratory k below 10 |
| Primary: all studies with SD (incl. Luo–Wan) | TP | 11 | 2.732 | 0.288 | 0.263 | 0.636 | 0.006 | no egger asymmetry | k at least 10 |
| Primary: all studies with SD (incl. Luo–Wan) | LF | 12 | 3.237 | 0.082 | 0.070 | 0.697 | 0.001 | no egger asymmetry | k at least 10 |
| Primary: all studies with SD (incl. Luo–Wan) | HF | 12 | 3.929 | 0.418 | 0.372 | 0.485 | 0.031 | no egger asymmetry | k at least 10 |
| Primary: all studies with SD (incl. Luo–Wan) | LF/HF | 13 | 5.058 | 0.131 | 0.261 | 0.487 | 0.022 | no egger asymmetry | k at least 10 |
| Sensitivity: original Mean±SD/SE only | SDNN | 15 | -1.583 | 0.529 | 0.799 | 0.467 | 0.015 | no egger asymmetry | k at least 10 |
| Sensitivity: original Mean±SD/SE only | RMSSD | 14 | 1.148 | 0.551 | 0.720 | 0.429 | 0.036 | no egger asymmetry | k at least 10 |
| Sensitivity: original Mean±SD/SE only | pNN50 | 7 | -1.806 | 0.457 | 0.835 | 0.429 | 0.239 | no egger asymmetry | exploratory k below 10 |
| Sensitivity: original Mean±SD/SE only | TP | 6 | 6.469 | 0.003 | **0.020** | 0.867 | 0.017 | egger asymmetry detected | exploratory k below 10 |
| Sensitivity: original Mean±SD/SE only | LF | 6 | 6.085 | 0.008 | 0.087 | 1.000 | 0.003 | no egger asymmetry | exploratory k below 10 |
| Sensitivity: original Mean±SD/SE only | HF | 6 | 0.557 | 0.749 | 0.893 | 0.600 | 0.136 | no egger asymmetry | exploratory k below 10 |
| Sensitivity: original Mean±SD/SE only | LF/HF | 9 | 3.130 | 0.085 | 0.102 | 0.556 | 0.045 | no egger asymmetry | exploratory k below 10 |
<!-- AUTO:PUBBIAS_TABLE:END -->

The small number of cohorts and high heterogeneity limit the interpretation of the asymmetry tests.

![Publication-bias funnel plots](figures/fig6_publication_bias_funnel.png)

---

## Exploratory Model-Based Percentiles

> **Scope & Methodological Caveats**:
> 1. The percentiles are estimated from reported cohort summaries using a log-normal model. Individual-level use requires validation in the intended population.
> 2. The age and posture strata are summarized separately. Age strata are defined by the mean age of each cohort and include mixed postures.

<!-- AUTO:BANDS_TABLE:START -->
| Stratum | Metric | RE Mean | P5 | P10 | Core Band (P25–P75) | P90 |
| --- | --- | --- | --- | --- | --- | --- |
| Young Cohort-Mean (<30 y) | SDNN (ms) | 50.10 | **24.43** | 28.15 | 35.68–60.41 | 76.57 |
| Young Cohort-Mean (<30 y) | RMSSD (ms) | 40.32 | **13.49** | 16.58 | 23.40–50.33 | 71.04 |
| Young Cohort-Mean (<30 y) | LF/HF | 2.13 | 0.60 | 0.76 | 1.12–2.67 | **3.95** |
| Middle Cohort-Mean (30–49 y) | SDNN (ms) | 42.76 | **21.86** | 24.98 | 31.21–51.20 | 63.97 |
| Middle Cohort-Mean (30–49 y) | RMSSD (ms) | 32.27 | **13.62** | 16.10 | 21.28–39.59 | 52.35 |
| Middle Cohort-Mean (30–49 y) | LF/HF | 1.28 | 0.27 | 0.35 | 0.56–1.60 | **2.56** |
| Older Cohort-Mean (≥50 y) | SDNN (ms) | 36.10 | **17.27** | 19.97 | 25.46–43.64 | 55.62 |
| Older Cohort-Mean (≥50 y) | RMSSD (ms) | 30.13 | **15.68** | 17.86 | 22.20–35.98 | 44.71 |
| Older Cohort-Mean (≥50 y) | LF/HF | 1.44 | 0.23 | 0.32 | 0.54–1.77 | **3.02** |
| Posture: Supine (5-min) | SDNN (ms) | 46.16 | **19.39** | 22.94 | 30.37–56.66 | 75.01 |
| Posture: Supine (5-min) | RMSSD (ms) | 39.15 | **12.54** | 15.53 | 22.17–48.96 | 69.93 |
| Posture: Supine (5-min) | LF/HF | 1.10 | 0.29 | 0.37 | 0.56–1.38 | **2.08** |
| Posture: Seated (5-min) | SDNN (ms) | 43.40 | **22.39** | 25.54 | 31.83–51.90 | 64.67 |
| Posture: Seated (5-min) | RMSSD (ms) | 33.44 | **16.85** | 19.31 | 24.23–40.13 | 50.36 |
| Posture: Seated (5-min) | LF/HF | 2.33 | 0.57 | 0.74 | 1.13–2.92 | **4.48** |
<!-- AUTO:BANDS_TABLE:END -->

---

## Visual Overview

### 1. PRISMA 2020 Selection Flow
![PRISMA 2020 Flow Diagram](figures/fig1_prisma_flow.png)

### 2. Chinese 5-Min Baseline vs. Nunan et al. (2010)
![China vs Nunan 2010](figures/fig2_china_vs_nunan2010.png)

### 3. Forest Plot of Strict 5-Min SDNN & RMSSD (Sorted by Cohort Mean Age; 95% t-CIs and 95% Prediction Intervals)
![Forest Plot](figures/fig3_forest_sdnn_rmssd.png)

### 4. Study-Level Age Meta-Regression & Posture Sensitivity
![Age and Posture Trends](figures/fig4_age_posture_trends.png)

### 5. Reference Bands by Cohort Mean-Age Stratum (Mixed Postures; Non-Diagnostic)
![Screening Reference Bands](figures/fig5_screening_bands.png)

### 6. Publication-Bias Funnel Plots (SDNN & RMSSD; Egger Intercept + Exploratory Kendall Rank Correlation)
![Publication Bias Funnel](figures/fig6_publication_bias_funnel.png)

---

## Repository Structure

```
china-hrv-norms/
├── README.md / README_zh.md                      # Synced bilingual project documentation
├── METHODOLOGY.md                                # PRISMA, formulas, QC decisions & statistical caveats
├── DATA_DICTIONARY.md                            # Complete schema for all extracted & processed CSVs
├── LICENSE                                       # MIT
├── CITATION.cff                                  # CFF 1.2.0 citation metadata
├── requirements.txt                              # CI tested on Python 3.11–3.13; locally verified on 3.15
├── .github/workflows/ci.yml                      # Automated offline rebuild & test CI
├── data/
│   ├── raw/
│   │   ├── pmc_search_results.json               # 312 deduplicated PMC records snapshot
│   │   ├── screening_log_auto.csv                # Automated title + XML filter audit trail
│   │   └── (xml_cache/ — gitignored; rebuild via scripts/02_fetch_and_mine_tables.py)
│   ├── extracted/
│   │   ├── china_hrv_studies.csv                 # 24 audited studies (PMCID/PMID/DOI/Table)
│   │   ├── manual_verification_log.csv           # Decision log for all 162 candidates; `decision_origin` marks manual notes vs rules
│   │   ├── excluded_outside_bounds.csv           # 3 candidates excluded outside the plausibility bounds (sensitivity use only)
│   │   ├── sex_stratified_chinese_hrv.csv        # Sex-disaggregated tables (Wang 2026 & Chang 2024)
│   │   ├── nunan_2010_reference.csv              # Nunan (2010) verified via PMC5624990 Table 6
│   │   └── prisma_counts.json                    # Exact PRISMA flow counts derived from logs
│   └── processed/                                # All synthesis, sensitivity & band CSVs
├── scripts/
│   ├── 01_search_epmc.py                         # Live NCBI PMC E-utilities search (5 queries)
│   ├── 02_fetch_and_mine_tables.py               # Batch JATS XML fetch (with retries) & table mining
│   ├── 02b_generate_manual_log.py                # Reproducible 162-row candidate decision log builder
│   ├── 03_build_verified_dataset.py              # Audited study registry + Cochrane/SE/Luo-Wan transforms
│   ├── 04_analyze_norms.py                       # DL & HKSJ meta-analysis, meta-regression, sensitivity & bands
│   ├── 05_generate_figures.py                    # 300 DPI publication-grade figures (dynamic axes)
│   └── 06_render_readme_tables.py                # Auto-sync processed CSV tables into both READMEs
├── figures/                                      # Generated PNG figures (fig1–fig5)
└── tests/
    └── test_pipeline.py                          # Provenance, bounds, PRISMA, nu-sum, README==CSV & XML audits
```

---

## Quick Reproduction

```bash
pip install -r requirements.txt

# Offline full rebuild (works directly on a fresh git clone without XML cache)
python scripts/03_build_verified_dataset.py
python scripts/04_analyze_norms.py
python scripts/05_generate_figures.py
python scripts/06_render_readme_tables.py
python -m unittest discover -s tests -v

# Optional: rebuild raw PMC XML cache (includes PMC5624990) to unlock verbatim XML unit tests
python scripts/01_search_epmc.py
python scripts/02_fetch_and_mine_tables.py
python -m unittest discover -s tests -v
```

---

## Included Studies (24 Chinese Adult Cohorts, N = 7,138)

All 24 studies carry verified `PMCID`, `PMID`, `DOI`, and exact source table references in `data/extracted/china_hrv_studies.csv`:

| # | Study | Region / City | N | Mean Age (y) | Protocol | Sensor |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Wang J (2026) · `PMC13263787` | Mainland / Anqing | 3,180 | 19.6 | 5 min Supine | 12-lead ECG |
| 2 | Feng Y (2014) · `PMC4393852` | Mainland / Wuhan | 1,978 | 50.4 | 5 min Seated | 3-ch ECG |
| 3 | Li X (2012) · `PMC3443084` | Mainland / Wuhan | 470 | 42.9 | 5 min Seated | 3-ch ECG |
| 4 | Chang LH (2024) · `PMC11207773` | Taiwan / Kaohsiung | 311 | 39.3 | 5 min Seated | Lead II ECG |
| 5 | Li Y (2026) · `PMC12868892` | Mainland / Chengdu | 200 | 33.2 | 5 min Supine | ECG |
| 6 | Tang R (2025) · `PMC12826916` | Mainland / Shiyan | 159 | 41.9 | 5 min Seated | ECG |
| 7 | Tao M (2024) · `PMC11329759` | Mainland / Jinhua | 132 | 24.0 | 5 min Seated | ECG strap |
| 8 | Ho BYW (2026) · `PMC13796441` | Hong Kong | 97 | 31.5 | 5 min Seated | Earlobe PPG |
| 9 | Lan JY (2022) · `PMC9740393` | Taiwan / Taipei–Hualien | 78 | 40.8 | 5 min Supine | ECG |
| 10 | Yang S (2026) · `PMC13522768` | Taiwan / Hualien | 64 | 50.6 | 5 min Supine | Lead II ECG |
| 11 | Xu Y (2025) · `PMC12829249` | Mainland / Hangzhou | 59 | 22.3 | 5 min Seated | Portable ECG |
| 12 | Ko FY (2013) · `PMC3574854` | Mainland / Shanghai | 55 | 58.0 | 5 min Rest | ECG |
| 13 | Aimaier G (2022) · `PMC9139412` | Mainland / Shanghai | 47 | 49.8 | 5 min Supine | ECG |
| 14 | He B (2020) · `PMC7765716` | Mainland / Shenyang | 45 | 26.5 | 5 min Supine | ECG |
| 15 | Liu H (2023) · `PMC10282182` | Mainland / Beijing | 41 | 23.1 | 10 min Supine* | Lead II ECG |
| 16 | Li L (2025) · `PMC12644030` | Mainland / Huaihua | 35 | 19.3 | 5 min Supine | ECG |
| 17 | Wu DW (2022) · `PMC9225566` | Taiwan / Kaohsiung | 34 | 61.4 | 5 min Seated | Lead II ECG |
| 18 | Chen H (2023) · `PMC10729458` | Hong Kong | 33 | 59.3 | 5 min Supine | Polar H10 ECG |
| 19 | Chen S (2026) · `PMC13130245` | Mainland / Guangzhou | 30 | 24.5 | 10 min Supine* | ECG |
| 20 | Geng D (2022a) · `PMC9632923` | Mainland / Tianjin | 24 | 24.1 | 5 min Seated | ECG |
| 21 | Zhong Z (2022) · `PMC9500473` | Mainland / Chongqing | 24 | 24.0 | 5 min Supine | Polar H10 ECG |
| 22 | Goldbeck F (2021) · `PMC8208883` | Mainland / Shanghai | 18 | 28.8 | 7 min Supine* | ECG |
| 23 | Geng D (2022b) · `PMC8830655` | Mainland / Tianjin | 14 | 23.4 | 5 min Seated | ECG |
| 24 | Yijing Z (2015) · `PMC4475552` | Mainland / Beijing | 10 | 23.3 | 5 min Seated | 3-lead ECG |

*\*Studies marked with `*` (7–10 min resting ECG) are excluded from the strict 5-min primary synthesis and retained in the 5–10 min all-short-term sensitivity layer.*

---

## License and reuse

- **Code** (`scripts/`, `tests/`, figure scripts): MIT, see [`LICENSE`](LICENSE).
- **Extracted data and screening records** (`data/extracted/*.csv`, `data/extracted/prisma_counts.json`, `data/raw/screening_log_auto.csv`, `data/raw/pmc_search_results.json`): **CC BY 4.0**. Reuse is permitted with attribution to this repository and its DOI.
- **Third-party full texts** (PubMed Central JATS XML): not redistributed. They are re-downloaded by `scripts/02_fetch_and_mine_tables.py`, and each source article keeps its own license.
- **Figures**: generated from the released data by `scripts/05_generate_figures.py`; reuse them under the same CC BY 4.0 terms.

If you use the dataset or the synthesis pipeline, cite the version you used: version DOI `10.5281/zenodo.24743351` for release v1.3.0, or the concept DOI `10.5281/zenodo.24741127` for the latest version. `CITATION.cff` contains the machine-readable form.
