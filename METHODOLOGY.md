# Methodology & Quality Control Audit

## 1. Alignment with and Extensions Beyond Nunan et al. (2010)

Nunan et al. (2010) (*Pacing Clin Electrophysiol*, 33(11):1379–1394) established the most widely cited short-term resting HRV reference by pooling 44 studies (N = 21,438) published between 1997 and 2008. This repository follows the same quantitative systematic-review paradigm for **healthy Chinese adults published between 2010 and 2026**, while adding five methodological upgrades:

1. **Strict Full-Text XML Provenance**: Every extracted value is verified verbatim against NCBI PubMed Central JATS full-text XML (`data/raw/xml_cache/`, gitignored to respect mixed PMC OA licenses and reproducible via `scripts/02_fetch_and_mine_tables.py`), with `PMCID`, `PMID`, `DOI`, and exact source table label logged in `data/extracted/china_hrv_studies.csv`. All 162 full-text candidates have explicit per-article decisions in `data/extracted/manual_verification_log.csv`.
2. **Dual Time-Window Stratification**: Primary synthesis restricts strictly to **5-minute resting recordings** (`strict_5min = True`, k = 21, N = 7,049), while retaining 7–10 min resting studies (k = 3, N = 89) in an explicit sensitivity layer (`China_All_ShortTerm_5to10min`).
3. **Random-Effects Meta-Analysis with HKSJ Adjustment**: Alongside Nunan-style unweighted means/ranges and sample-size weighted means, we compute DerSimonian–Laird random-effects pooled means, both conventional Wald 95% CIs and **Knapp–Hartung / HKSJ adjusted 95% CIs** (truncated at $q_{\text{adj}} = \max(1, Q_{\text{RE}}/(k-1))$, addressing the known anticonservatism of DL CIs under high $I^2$ and small $k$), $I^2$, $\tau^2$, and 95% prediction intervals.
4. **Explicit Ecological & Posture Separation**: Study-level age groupings (`Young (<30)`, `Middle (30-49)`, `Older (>=50)`) are explicitly flagged as **cohort mean-age strata** (not individual age cutoffs). We additionally publish a **narrow-age young adult / college cohort pool** (`pooled_norms_narrow_young.csv`, 8 studies, N = 3,478, ages 18–26) and **posture-stratified reference bands** (`Supine` vs. `Seated`) so posture variance does not artificially widen screening thresholds.
5. **Log-Normal Reference Bands for Anomaly Screening**: Right-skewed HRV metrics yield impossible negative lower bounds under $\mu \pm 1.96\sigma$. We derive population quantiles (`P5`–`P95`) via a log-normal total-variance model ($\sigma_{\text{total}}^2 = \bar{\sigma}_{\text{within}}^2 + \tau^2$).

---

## 2. Search Strategy & Eligibility Criteria

### Database & Queries
Five structured queries (`scripts/01_search_epmc.py`, with NCBI `tool`/`email` identification and `count <= retmax` truncation guards) were executed against NCBI PubMed Central on **2026-12-01** covering **2010-01-01 to 2026-12-31**:
- Total hits across 5 queries: **475**; deduplicated unique records: **312**.
- Title & metadata screening excluded **65** records → **247** passed to JATS XML retrieval (**247/247 retrieved**, with automatic retries and network-failure vs. OA-restriction separation).
- Automated XML filtering excluded **85** records → **162** candidates entered per-article manual verification (`data/extracted/manual_verification_log.csv`).
- Manual full-text and verbatim table verification excluded **138** records → **24 independent cohorts (N = 7,138)** included (**21 strict 5-min, N = 7,049**).

### Eligibility Criteria
- **Inclusion**: Healthy Chinese adults (age ≥ 18 y; Mainland China, Taiwan, Hong Kong, or Macau); awake short-term resting HRV (primary 5 min; sensitivity 7–10 min); explicit analyzed sample size $n$ and ≥2 linear-scale HRV metrics.
- **Exclusion**: Pediatric/adolescent (<18 y), pregnant, elite athletes, strictly obese (BMI ≥ 28–30), or patient/subclinical-only studies without healthy controls; 24-h Holter, sleep-only, active task/exercise/stress-only, standing-only, or ultra-short (<3 min) recordings; correlation/regression/definition/delta-only tables; log-transformed-only linear scales; non-Chinese open datasets (PhysioNet, THEW, SHHS).

---

## 3. Data Harmonization & Audit Decisions

All transforms are deterministic and encoded in `scripts/03_build_verified_dataset.py`:

1. **Multi-Arm Baseline Pooling**: Randomized baseline arms from the same healthy cohort (Tao 2024, Lan 2022, Xu 2025, Liu 2023, Zhong 2022) were pooled via the exact **Cochrane Handbook Table 6.5.a** formula.
2. **Repeated-Measure Deduplication**: Crossover / multi-session studies (Geng 2022a morning/evening; Geng 2022b taVNS/staVNS; Chen 2023 supine/seated/standing; Li 2025 3-day washout) contribute only a single baseline with single $n$.
3. **Sample Size Verification**: In Geng (2022a, `PMC9632923`), 27 volunteers were recruited but 3 were excluded for abnormal ECG/respiration, leaving **n = 24** analyzed (confirmed in main text and Table 4: 15 + 9 = 24); we record `n = 24`. Note also that Geng (2022a) and Geng (2022b, `PMC8830655`) originate from the same laboratory in the same year; while experimental protocols differ, minor campus volunteer pool overlap cannot be ruled out from published text.
4. **SE-to-SD Conversion**: Mean ± SE studies (Ho 2026, He 2020, Goldbeck 2021, Yijing 2015) converted via $\text{SD} = \text{SE}\sqrt{n}$.
5. **Median (Q1, Q3) Conversion**: Converted using **Luo et al. (2018)** (*Stat Methods Med Res*, 27:1785–1805, Eq. 15) for mean and **Wan et al. (2014)** (*BMC Med Res Methodol*, 14:135, Eq. 16) for SD. Sensitivity layer `Strict_5min_OriginalMeanOnly_NoLuoWan` quantifies conversion impact (LF/HF shifts +16.7%, documented transparently in both READMEs).
6. **Strict Unit, Scale & Typo Auditing**:
   - **PSD density isolation**: Wu DW (2022, `PMC9225566`) and Lan JY (2022, `PMC9740393`) report `ms²/Hz` PSD columns; excluded from integrated `ms²` pools.
   - **Non-standard normalized units (`LFnu`/`HFnu`)**: Wang (2026, `PMC13263787`) reports median `LFnorm = 38.33` and `HFnorm = 45.22` (sum = `83.55 ≠ 100`), indicating a denominator different from `LF + HF`. It is flagged `nu_scale_standard = False` and excluded in `Strict_5min_StandardNuScale_NoWang2026` (k = 5, N = 204: LFnu = 56.59, HFnu = 44.22).
   - **Source typo omissions (uniform rule)**:
     - He B (2020, `PMC7765716`) Table 1 prints 5-min `LF/HF` SE as `10.17` (vs. `0.17` at 10 min and `0.19` at 2 min) → mean retained (`1.32`), SD omitted.
     - Lan JY (2022, `PMC9740393`) Table 2 Group LMf prints `LF/HF = 1.03 ± 0.07` (vs. SD `1.46/1.50/1.57` in the other three n=18–20 arms) → weighted mean across all 78 subjects retained (`1.766`), pooled SD omitted.
   - **Implausible outlier exclusion**: Kong S (2026, `PMC13141333`) reported HC `RMSSD = 7.07 ms` with `SDNN = 40.05 ms` and unspecified ECG hardware → excluded in `manual_verification_log.csv`.

---

## 4. Known Limitations

1. **Open-Access English Indexing Bias**: Automated PMC retrieval misses paywalled Chinese databases (CNKI, Wanfang, VIP).
2. **High Heterogeneity ($I^2 > 95\%$) & Ecological Grouping**: Both DL and HKSJ intervals reflect high between-study variance across age, posture, spectral algorithms (FFT vs. AR vs. Lomb–Scargle), and detrending. Prefer narrow-age and posture-stratified estimates over a grand mean.
3. **Summary-Level Synthesis vs. IPD**: Log-normal reference bands are parametric approximations rather than empirical individual-level quantiles; local pilot calibration (30–50 subjects on the target hardware/posture) remains recommended.
4. **Sensitivity Cohort Composition**: Goldbeck (2021, `PMC8208883`, 7-min rest) recruited experienced Qigong practitioners and is excluded from the primary strict 5-min synthesis.
