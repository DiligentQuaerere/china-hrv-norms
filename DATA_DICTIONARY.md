# Data Dictionary

This document describes every file and column in `data/extracted/` and `data/processed/`.

---

## 1. `data/extracted/china_hrv_studies.csv`

One row per independent healthy Chinese adult cohort (24 rows; 21 strict 5-min + 3 sensitivity 7–10 min).

### Study Metadata & Provenance Columns

| Column | Type | Description |
| --- | --- | --- |
| `study_id` | string | Unique slug `<FirstAuthor>_<Year>_<City>` |
| `first_author` | string | First author name as indexed in PubMed Central |
| `year` | int | Publication year (2010–2026) |
| `pmcid` | string | PubMed Central ID (matches `data/raw/xml_cache/<pmcid>.xml`) |
| `pmid` | string | PubMed ID |
| `doi` | string | Digital Object Identifier |
| `region` | string | `Mainland China`, `Taiwan, China`, or `Hong Kong, China` |
| `city` | string | Study city / metropolitan site |
| `population_type` | string | Sampling source (e.g., `College students`, `Community adults`, `Healthy controls`) |
| `n` | int | Exact analyzed sample size for the HRV arm |
| `n_male`, `n_female` | int / blank | Sex counts when reported for the analyzed HRV arm |
| `pct_male` | float / blank | Percentage male (`100 * n_male / n`) |
| `age_mean`, `age_sd` | float / blank | Cohort mean age and SD (years); estimated midpoints documented in `notes` |
| `age_range` | string | Reported cohort age range or population description |
| `age_group` | string | Study-level **cohort mean age** stratum (`Young (<30)`, `Middle (30-49)`, `Older (>=50)`) — ecological grouping, not individual age cutoffs |
| `narrow_young_adult` | bool | `True` only for narrow-range young adult/student cohorts (18–26 y), excluding wide-age cohorts |
| `nu_scale_standard` | bool | `True` when normalized spectral units satisfy `LFnu + HFnu ≈ 100`; `False` for Wang 2026 (`38.33 + 45.22 = 83.55`) |
| `duration_min` | float | Resting ECG/PPG analysis epoch in minutes (`5.0`, `7.0`, or `10.0`) |
| `strict_5min` | bool | `True` if `duration_min == 5.0` (primary synthesis pool) |
| `posture` | string | `Supine`, `Seated`, or `Unspecified` |
| `sensor` | string | `ECG` or `PPG` |
| `report_format` | string | Source summary statistic style (`Mean ± SD`, `Median (Q1, Q3)`, `Mean ± SE`, etc.) |
| `table_ref` | string | Verbatim table number and arm label in the source paper |
| `notes` | string | Hardware, sampling rate, pooling/QC notes, and caveats |

### HRV Metric Column Groups (11 Metrics × 8 Columns = 88 Columns)

Metrics: `RR_mean` (`ms`), `HR` (`bpm`), `SDNN` (`ms`), `RMSSD` (`ms`), `pNN50` (`%`), `TP` (`ms²`), `LF` (`ms²`), `HF` (`ms²`), `LF_nu` (`nu`), `HF_nu` (`nu`), `LF_HF` (`ratio`).

For each metric `<M>`:

| Column | Description |
| --- | --- |
| `<M>_raw_center` | Verbatim central value from source table (mean or median) |
| `<M>_raw_disp` | Verbatim dispersion from source table (SD, SE, `Q1-Q3`, or IQR width) |
| `<M>_mean` | Harmonized sample mean used in synthesis (original mean, or Luo et al. 2018 estimate) |
| `<M>_sd` | Harmonized sample SD used in meta-analysis (original SD, `SE*sqrt(n)`, or Wan et al. 2014 estimate; blank when source dispersion was an audited typo) |
| `<M>_q1`, `<M>_med`, `<M>_q3` | Verbatim quartiles when reported as Median (Q1, Q3) |
| `<M>_scale` | Harmonization provenance tag: `mean_sd`, `mean_se_converted`, `median_iqr_luowan`, or `median_iqr_width_wan` |

---

## 2. Other `data/extracted/` Files

- **`manual_verification_log.csv`**: All 162 candidates passing automated XML filters with per-article `pmcid`, `decision` (`include`/`exclude`), `category`, and `audit_note`.
- **`nunan_2010_reference.csv`**: Nunan et al. (2010) short-term norms verified verbatim against Shaffer & Ginsberg (2017) `PMC5624990` Table 6.
- **`sex_stratified_chinese_hrv.csv`**: Sex-disaggregated baselines from Wang (2026, N=3,180) and Chang (2024, N=311).
- **`prisma_counts.json`**: Conservation-checked PRISMA 2020 counts computed directly from `screening_log_auto.csv` and `manual_verification_log.csv`.

---

## 3. `data/processed/` Output Files

| File | Description |
| --- | --- |
| `pooled_norms_overall.csv` | Unweighted, N-weighted, DerSimonian–Laird RE, Wald & HKSJ 95% CIs, 95% prediction intervals, $I^2$, $\tau^2$, and total population SD for strict 5-min and 5–10 min pools |
| `pooled_norms_by_age.csv` | Cohort-mean-age strata (`Young (<30)`, `Middle (30-49)`, `Older (>=50)`) with ecological caveat |
| `pooled_norms_narrow_young.csv` | Strict 5-min narrow-age young adult / college cohorts only (k=8, N=3,478) |
| `pooled_norms_by_posture.csv` | Strict 5-min `Supine` vs. `Seated` subgroups |
| `sensitivity_analyses.csv` | Four sensitivity layers: `ECG-only`, `OriginalMeanOnly_NoLuoWan`, `LeaveTwoLargestOut`, and `StandardNuScale` (verified `LFnu+HFnu≈100` only) |
| `sensitivity_standard_nu_scale.csv` | Verified-standard-nu output (excludes Wang 2026 sum=83.55 and Aimaier 2022 sum=103.9, both unverifiable denominators); exploratory |
| `age_meta_regression.csv` | Random-effects WLS meta-regression slopes (per year & per decade), $R^2_w$, $p$-values, and Spearman $\rho$ |
| `publication_bias.csv` | Egger (1997) intercept test (OLS of SND = mean/SE on precision 1/SE: intercept, SE/t/p under both OLS and HC3 robust covariance, slope) and an exploratory Kendall τ (study means vs estimated sampling variances SE²; a descriptive variant — the classic Begg-Mazumdar statistic additionally centers/rescales by a common-effect estimate, as in `meta::metabias`), per metric × layer (`Strict_5min_All` incl. Luo–Wan; `Strict_5min_OriginalMeanOnly_NoLuoWan`); `egger_verdict` (HC3-based, α=0.05) and `power_note` (`exploratory_k_below_10` flag) columns; metrics with k < 5 omitted |
| `comparison_vs_nunan2010.csv` | Side-by-side metric comparison of Chinese strict 5-min synthesis vs. Nunan et al. (2010) |
| `screening_reference_bands.csv` | Log-normal total-variance percentiles (`P5`–`P95`) by cohort-mean-age strata and by posture (`Supine` vs. `Seated`) |
