# Five-Minute Resting Heart Rate Variability in Chinese Adult Cohorts: An Open, Reproducible Meta-analysis

**Authors:** [First Author]¹, [Co-authors TBD]¹
**Affiliations:** ¹ [University / Institution, City, China]
**Correspondence:** [email]

> NOTE TO AUTHORS: fill names/affiliations before submission. medRxiv requires real names and e-mail addresses; ORCID is recommended.

**Keywords:** heart rate variability; pooled baseline; cohort-level reference values; Chinese adults; systematic review; meta-analysis; reproducibility; autonomic nervous system

---

## Abstract

**Background** Short-term (5-minute) heart rate variability (HRV) is widely used as a non-specific marker of cardiac autonomic regulation, yet the dominant pooled reference (Nunan et al., 2010; 44 studies, N = 21,438) is drawn predominantly from Western cohorts published 1997–2008. No open, provenance-verified pooled baseline of short-term HRV for Chinese adult cohorts was available.

**Methods** Following PRISMA 2020, five structured queries against PubMed Central (2010–2026) yielded 312 unique records; 247 full texts were mined as JATS XML and 162 entered per-article manual verification with an audited decision log. Twenty-four independent Chinese adult cohorts (N = 7,138; strict 5-minute primary pool: 21 cohorts, N = 7,049) were synthesized. Every extracted value was verified verbatim against source XML, and all screening decisions, extracted tables, transforms, and analysis code are public. We report DerSimonian–Laird random-effects pooled means with Wald and Knapp–Hartung (HKSJ) 95% confidence intervals, cohort-mean-age and posture strata, a narrow-age young-adult pool, weighted age meta-regression, model-estimated exploratory percentiles, four sensitivity layers, and Egger funnel-asymmetry tests with heteroscedasticity-robust (HC3) covariance.

**Results** Pooled 5-min SDNN was 44.45 ms (Wald 95% CI 40.60–48.29; HKSJ 39.95–48.94) and RMSSD 35.91 ms (31.79–40.03; 31.51–40.31) — 11.1% and 14.5% below the Nunan summary; absolute HF power was 53.8% lower. Narrow-age college cohorts (18–26 y, N = 3,478) closely matched the Western summary (SDNN 50.09 ms), whereas cohorts with mean age ≥50 y fell far below (SDNN 36.10 ms). Weighted meta-regression showed SDNN declining 4.31 ms per decade of cohort mean age (p = 0.003). Pooled LF/HF differed 2.1-fold between supine and seated strata (1.10 vs 2.33). Under HC3-robust Egger tests, no primary-layer metric reached significance; a consistently positive Kendall correlation between study means and their sampling variances (exploratory) was most plausibly consistent with heterogeneity-driven small-study effects under I² > 95%.

**Conclusions** Pooled five-minute HRV estimates in Chinese adult cohorts were below historical Western-derived summaries and varied substantially across cohorts by age stratum and posture. We provide an open, auditable dataset (Zenodo DOI 10.5281/zenodo.24741127) and analysis code for protocol-specific comparisons. Model-based percentiles are exploratory and require validation in the intended population before use in individual screening.

---

## 1. Introduction

Heart rate variability (HRV) quantifies beat-to-beat fluctuation of the cardiac rhythm and is widely used as a non-specific marker of cardiac autonomic regulation (Task Force, 1996; Shaffer & Ginsberg, 2017). Five-minute resting HRV is attractive for large-scale work because it is inexpensive and reproducible; it is also explicitly *non-specific* — reduced values indicate deviation from a reference distribution, not a specific condition (Wang Z et al., 2025).

The de-facto default reference remains the quantitative systematic review of Nunan et al. (2010), pooling 44 studies (N = 21,438) published 1997–2008 in predominantly Western populations; downstream tools such as Kubios HRV ship Nunan-derived defaults. Since then, regional baselines have appeared for South Korea (Lee et al., 2018), Brazil (ELSA-Brasil; Dantas et al., 2018), Denmark (Brinth et al., 2024), and Taiwan (Chang et al., 2024). A recent systematic review of HRV reference values (Brozat et al., 2025; 58 studies, 1989–2022) concluded that no generally accepted reference values exist; mainland China — with the largest East-Asian population — has no pooled open baseline. The only published Chinese short-term reference with explicit cutoffs (Zeng et al., 2014) is a single-center study of 371 participants (mean age 56.5 y) reporting frequency-domain cutoffs only, from pulse-wave recordings with an unreported analysis window; its recording and analysis protocol therefore differs from the 5-minute ECG-protocol synthesis targeted here. Separately, the ultra-short-term HRV norms literature has been criticized for methodological fragility (Shaffer et al., 2020), underlining the value of protocol-strict, provenance-verified pooling.

This paper reports **China-HRV-Norms**: a PRISMA-compliant meta-analysis of five-minute resting HRV in Chinese adult cohorts (2010–2026), in which every extracted value is verified verbatim against PubMed Central JATS full-text XML, every one of the 162 full-text screening decisions is publicly logged, and all transforms, statistics, figures, and tests are open-source (MIT) with continuous-integration verification (Python 3.11–3.13) and archival DOI 10.5281/zenodo.24741127. The synthesis is positioned as a pooled **cohort-level** baseline: participating cohorts applied their own study-level health screening, with heterogeneous criteria across studies (Section 2.1), as is also the case across the Nunan pool.

---

## 2. Methods

The design extends the Nunan et al. (2010) paradigm with five upgrades: (i) verbatim full-text XML provenance for every value; (ii) a strictly 5-minute primary pool with an explicit 7–10 min sensitivity layer; (iii) Wald and HKSJ confidence intervals on DerSimonian–Laird random-effects means; (iv) cohort-mean-age strata (with ecological caveats), a narrow-age young-adult pool, and posture strata; and (v) model-estimated exploratory percentiles. All statistics were implemented in Python (numpy, pandas, scipy) and covered by a public unit-test suite.

### 2.1 Search, eligibility, and cohort health screening

Five structured queries were run against NCBI PubMed Central on 2026-12-01 covering 2010–2026: 475 hits, 312 deduplicated records, 247 retrieved as JATS XML, 162 entering per-article manual verification (each decision recorded in `manual_verification_log.csv`), and **24 included cohorts (N = 7,138)**, of which **21 used strict 5-minute protocols (N = 7,049)**; three 7–10-minute cohorts are retained only in a sensitivity layer.

**Inclusion**: Chinese adult cohorts (age ≥ 18 y; mainland China, Taiwan, Hong Kong, Macau) whose publications report study-level health screening; awake, short-term, resting HRV (primary: 5 min; sensitivity: 7–10 min); explicit analyzed *n* and ≥ 2 linear-scale HRV metrics. **Exclusion**: pediatric samples, pregnancy, elite athletes, strictly obese samples (BMI ≥ 28–30), patient-only samples without healthy comparison arms, 24-h Holter, sleep-only, task/exercise/stress-only, standing-only, ultra-short (<3 min) recordings, correlation/regression-only tables, log-only scales, and non-Chinese open datasets.

Health screening was heterogeneous across cohorts — as it also is across the Nunan pool — and we describe rather than normalize this: the Wuhan community cohort (Feng et al., 2014; N = 1,978) excluded major cardiovascular disease, cancer, and arrhythmia but includes 7.8% participants with diabetes (verified verbatim in the source XML); the Hong Kong frailty study contributes its non-frail arm only (Chen et al., 2023; 4/33 report comorbidities); college cohorts (e.g., Wang et al., 2026) span full BMI distributions. Per-cohort screening descriptions are carried in the public registry (`population_type`, `notes` columns) and Table S1. Consequently, results are pooled **cohort-level** estimates, not strictly-healthy individual norms.

### 2.2 Data harmonization and auditing

All transforms are deterministic (`scripts/03_build_verified_dataset.py`): multi-arm baseline pooling via the Cochrane Handbook formula; repeated-measure deduplication (one baseline per cohort); SE→SD conversion (SD = SE·√n); median(IQR)→mean/SD conversion using Luo et al. (2018) and Wan et al. (2014), quantified in a dedicated sensitivity layer; and unit/scale/typo auditing — PSD-density (ms²/Hz) columns isolated from integrated ms² pools; two studies with non-standard normalized-unit denominators flagged (Wang 2026: LFnu+HFnu = 83.55; Aimaier 2022: LFnu+HFnu = 103.9, with no absolute powers to verify the denominator) and excluded from the verified-nu layer; two source-typo dispersions handled by a uniform rule; one implausible outlier excluded with a logged reason. Every extracted value is verified verbatim against the cached JATS XML; unit tests re-verify XML tokens when the cache is present (spot-checks, not full re-verification).

### 2.3 Statistical synthesis

For each metric and subset we report unweighted means, N-weighted means, and DerSimonian–Laird (DL) random-effects pooled means with conventional Wald 95% CIs and Knapp–Hartung/HKSJ-adjusted 95% CIs (truncated at q_adj = max(1, Q_RE/(k−1))), plus I², τ², and 95% prediction intervals. Subsets: cohort-mean-age strata (Young <30, Middle 30–49, Older ≥50 — grouped by *study* mean age, an ecological grouping), a narrow-age young-adult pool (18–26 y), and posture strata (Supine vs Seated). Age meta-regression: weighted least squares of study means on cohort mean age with random-effects weights, reported with weighted R², p-value, and Spearman ρ.

Model-estimated percentiles: because μ ± 1.96σ bands produce impossible negative bounds for right-skewed HRV metrics, population quantiles (P5–P95) are derived from a log-normal total-variance model, σ²_total = σ̄²_within + τ². These are **model-estimated, exploratory values**, not validated individual-level thresholds; they are reported per cohort-mean-age stratum and per posture stratum.

Sensitivity layers: (1) ECG-only; (2) leave-two-largest-out (excluding the Anqing N = 3,180 and Wuhan N = 1,978 cohorts); (3) original Mean±SD/SE only (no Luo–Wan conversions); (4) verified normalized-unit scale only.

Funnel-plot asymmetry: the Egger (1997) intercept test — standard normal deviate SND = mean/SE regressed on precision 1/SE — with intercept p-values under conventional OLS and **HC3 heteroscedasticity-robust covariance** (HC3 preferred under random-effects heterogeneity, where Var(SND) ≈ 1 + τ²/SE² inflates small-study variance and OLS standard errors are anticonservative). Additionally, an **exploratory Kendall rank correlation** between study means and their estimated sampling variances (SE²) is reported. This is *not* the classic Begg–Mazumdar statistic, which centers and rescales effect estimates by a common-effect estimate before correlating with variances (implementation verified from the R `meta` package source); ours is the simpler descriptive variant, reported for transparency. Verdicts are Egger(HC3)-based; the Kendall correlation is reported alongside, never merged. Layers with k < 10 are flagged exploratory; metrics with k < 5 are omitted.

### 2.4 Openness, automation, and reproducibility disclosure

The repository (github.com/DiligentQuaerere/china-hrv-norms; Zenodo DOI 10.5281/zenodo.24741127) ships the search scripts, XML fetch/mine pipeline, the audited registry with PMCID/PMID/DOI/source-table for all 24 cohorts, the 162-row manual verification log, all synthesis CSVs, figure scripts, a bilingual README with CSV-rendered tables, a data dictionary, and a nine-test suite (CI on Python 3.11–3.13) covering provenance, PRISMA count conservation, physiological bounds, statistical anchors (Cochrane pooling, Luo–Wan estimators, HKSJ, Egger OLS/HC3, Kendall), and byte-level README–CSV sync. A fresh clone rebuilds all outputs offline.

Automation disclosure: the search/extraction pipeline and statistical code were built with AI assistance (GLM, Qwen, DeepSeek, GPT) under author supervision; every screening decision is logged and every extracted value was verified against source XML and reviewed by the authors. The review protocol was **not preregistered**, and no formal risk-of-bias instrument (e.g., ROBINS-I) was applied; both are stated as limitations.

---

## 3. Results

### 3.1 Included cohorts

Twenty-four independent cohorts (N = 7,138; publications 2010–2026) span 17 sites in mainland China, Taiwan, and Hong Kong (Table S1; repository registry). Sensor type: 23 ECG-derived (including Polar H10 chest straps), 1 earlobe PPG. Posture: 12 supine, 11 seated, 1 unspecified; within the strict 5-min pool (21 cohorts): 20 ECG, 1 PPG; 9 supine, 11 seated, 1 unspecified. Cohort sizes range 10–3,180; cohort mean ages 19.3–61.4 y. The two largest cohorts (Anqing, N = 3,180; Wuhan, N = 1,978) contribute 72% of participants and are handled in a leave-two-largest-out sensitivity layer.

### 3.2 Pooled 5-min estimates vs the Nunan (2010) summary

Table 1 summarizes the strict 5-min pool. All comparisons to Nunan et al. (2010) are **cohort-level and descriptive**: the two syntheses differ in era, sample composition, measurement protocols, and weighting.

**Table 1. Pooled five-minute HRV in Chinese adult cohorts vs Nunan et al. (2010).**

| Metric | Nunan (2010) mean ± SD of study means | China RE mean (Wald 95% CI) | HKSJ 95% CI | Δ RE vs Nunan |
| --- | --- | --- | --- | --- |
| SDNN (ms) | 50 ± 16 | 44.45 (40.60–48.29) | 39.95–48.94 | −11.1% |
| RMSSD (ms) | 42 ± 15 | 35.91 (31.79–40.03) | 31.51–40.31 | −14.5% |
| LF (ms²) | 519 ± 291 | 378.96 (333.06–424.85) | 262.37–495.54 | −27.0% |
| HF (ms²) | 657 ± 777 | 303.44 (239.81–367.07) | 175.46–431.41 | −53.8% |
| LF/HF | 2.8 ± 2.6 | 1.68 (1.38–1.97) | 1.13–2.22 | −40.0% |

Absolute spectral powers show the largest offsets (LF −27.0%, HF −53.8%). Normalized units (LFnu/HFnu) could not be compared reliably: the two largest contributors to the normalized-unit pool report unverifiable denominators (LFnu+HFnu = 83.55 and 103.9 vs the required ≈100), leaving a verified subset of only k = 4, N = 157 (LFnu 56.68, HFnu 43.30) — exploratory values, reported in the repository but not used for inference.

### 3.3 Age strata and meta-regression

Cohort-mean-age strata show steep between-stratum differences: Older (mean age ≥50 y) strata SDNN 36.10 ms and RMSSD 30.13 ms vs Young strata 50.10 and 40.32 ms. The narrow-age young-adult pool (8 cohorts, 18–26 y, N = 3,478) closely matches the Nunan summary (SDNN 50.09 ms [Wald 46.01–54.16]; RMSSD 40.24 ms [37.13–43.34]) — i.e., the between-synthesis offset concentrates in older cohort strata rather than being uniform. Weighted meta-regression: SDNN −4.31 ms per decade of cohort mean age (weighted R² = 0.382, p = 0.0028; Spearman ρ = −0.666, p = 0.0010); RMSSD −4.16 ms per decade (R² = 0.387, p = 0.0034; ρ = −0.669, p = 0.0013). These slopes describe **cohort-mean-level associations** and cannot be extrapolated to individual aging trajectories.

### 3.4 Posture strata

Pooled supine vs seated (strict 5-min): RMSSD 39.15 vs 33.44 ms (−15%); HF 519.59 vs 235.21 ms² (−55%); LF/HF 1.10 (Wald 0.86–1.34; HKSJ 0.72–1.49) vs 2.33 (Wald 1.70–2.96; HKSJ 1.24–3.42) — a 2.1-fold between-stratum difference in pooled LF/HF (Wald CIs non-overlapping, HKSJ CIs overlapping; no formal between-strata test was performed, and the ratio difference is not interpreted as sympatho-vagal causation). These cohort-level differences motivate protocol-matched comparisons: reference values from mixed-posture pooling should not be applied to data collected in a single standardized posture when posture-stratified estimates are available.

### 3.5 Sensitivity layers

**Table 2. Sensitivity analyses (strict 5-min pool; k and N are the counts entering each random-effects estimate).**

| Layer | SDNN (ms) | RMSSD (ms) | LF/HF |
| --- | --- | --- | --- |
| Primary (all with SD) | 44.45 (k=21, N=7,049) | 35.91 (k=20, N=7,015) | 1.68 (k=13, N=5,795) |
| ECG-only | 44.23 (k=20, N=6,952) | 35.54 (k=19, N=6,918) | 1.68 (k=13, N=5,795) |
| Leave-two-largest-out | 44.62 (k=19, N=1,891) | 36.02 (k=18, N=1,857) | 1.72 (k=11, N=637) |
| Original Mean±SD only (no Luo–Wan) | 47.24 (k=15, N=1,029) | 37.63 (k=14, N=995) | 1.96 (k=9, N=404) |
| Verified nu scale | 43.95 (k=19, N=3,822) | 35.30 (k=18, N=3,788) | 1.75 (k=11, N=2,568) |

Time-domain estimates are stable (< 0.5 ms drift) across ECG-only and leave-two-largest-out checks. The largest shifts appear when Luo–Wan median conversions are excluded (SDNN +6.3%, RMSSD +4.8%, LF/HF +16.7%), consistent with right-skewness and the weight of median-reporting community cohorts; this layer is retained as a transparent alternative rather than a replacement.

### 3.6 Funnel-plot asymmetry

Under HC3-robust Egger intercepts, **no primary-layer metric reached significance** (SDNN p = 0.835; RMSSD p = 0.171; LF p = 0.070; HF p = 0.372; LF/HF p = 0.261). The exploratory Kendall correlation between study means and sampling variances was consistently positive (larger means accompanying larger estimated variances — a pattern also produced by larger within-study SDs) and significant for several metrics (SDNN τ = 0.409, p = 0.009; RMSSD τ = 0.453, p = 0.005; LF τ = 0.697, p = 0.001). The only flagged Egger signal is the exploratory TP sensitivity layer (k = 6, HC3 p = 0.020). With I² > 95%, asymmetry tests inherently conflate publication bias with heterogeneity-driven small-study effects: detected asymmetry would evidence small-study effects, not proven publication bias — and at k ≈ 10–21 both tests are underpowered, so the null verdicts must equally not be read as "no publication bias".

### 3.7 Model-estimated percentiles

Log-normal total-variance percentiles (P5–P95) are provided per cohort-mean-age stratum and per posture stratum (repository CSV and bilingual README). Examples: young stratum SDNN P5 = 24.43 ms; older stratum SDNN P5 = 17.27 ms; supine LF/HF P90 = 2.08 vs seated 4.48. These are **model-estimated, exploratory values** derived from pooled summaries rather than individual-data quantiles; they are intended for protocol-specific comparison and require validation in the intended population before any individual screening use.

---

## 4. Discussion

### 4.1 Principal findings

At cohort level, pooled five-minute HRV in Chinese adult cohorts sits below the historical Western-derived Nunan summary, with metric-dependent offsets concentrated in absolute spectral power; the offset is not uniform — narrow-age college cohorts match the historical summary almost exactly, while older strata fall well below it (age meta-regression slope −4.31 ms/decade for SDNN). Pooled LF/HF differs 2.1-fold between posture strata. No primary-layer metric reached the robust Egger significance threshold; a consistently positive exploratory Kendall correlation is most plausibly a heterogeneity-related small-study-effect signature.

### 4.2 Relation to prior Chinese and Asian baselines

Our pooled estimates are consistent in direction with the single-center Chinese reference of Zeng et al. (2014): their Shanghai sample (371 participants, mean age 56.5 y, supine, pulse-wave acquisition, frequency-domain only, unreported analysis window) reported LF/HF 1.53 ± 1.79, which lies between our supine (1.10) and seated (2.33) strata, and TP percentile cutoffs from an older, heavily screened subsample. We do not treat this as mutual validation — the acquisition modality, analysis window, and population differ — but the coexistence of a Chinese single-center reference below historical Caucasian values (Bigger et al., 1995, as cited by Zeng et al.) and our pooled deficit versus the Western-derived Nunan summary indicates the comparison is worth pursuing with protocol-matched data. Korean (Lee et al., 2018) and Taiwanese (Chang et al., 2024, included in our pool) baselines likewise sit near or below Nunan, suggesting the offset is regional rather than China-specific.

### 4.3 Strengths

The contribution we emphasize is not a new claim of "first", but the audit trail: every extracted value is verbatim-verified against source XML; all 162 full-text screening decisions are public; every transform is deterministic and versioned; every statistical primitive is covered by unit tests with published anchors; and the whole pipeline rebuilds offline from a fresh clone. Methodologically, the dual Wald/HKSJ inference, explicit ecological caveats with a narrow-age pool, posture strata, quantified Luo–Wan sensitivity, HC3-robust asymmetry testing, and honest labeling of the Kendall variant are, to our knowledge, more complete than prior HRV pooling efforts in this population.

### 4.4 Limitations

First, the "healthy" criterion is **study-level and heterogeneous** across cohorts (e.g., the Wuhan community cohort includes 7.8% participants with diabetes; the Hong Kong non-frail arm includes 4/33 with comorbidities); results are therefore cohort-level baselines, not strictly-healthy individual norms — the same caveat applies to the Nunan pool, but users should match strata and posture rather than apply pooled means as individual cutoffs. Second, automated retrieval covers PubMed Central open-access journals only: paywalled journals in any language (e.g., Zeng et al. 2014, which additionally lacks a reported analysis window, reports frequency-domain metrics only, and uses pulse-wave acquisition) and Chinese-language databases (CNKI, Wanfang, VIP) are not covered; verified cohorts can be appended and the pipeline re-run. Third, heterogeneity is extreme (I² > 95%); strata and the narrow-age pool, not the grand mean, are the intended outputs. Fourth, percentiles are model-estimated from summary statistics, not individual-data quantiles. Fifth, the review was not preregistered and no formal risk-of-bias instrument was applied; the automation disclosure in Section 2.4 describes the human–AI division of labor. Sixth, funnel-asymmetry tests at k ≈ 10–21 are underpowered screening tools under extreme heterogeneity.

### 4.5 Use

The intended use is protocol-specific comparison: given a 5-minute resting recording with known posture and cohort age structure, choose the matching stratum from the open tables (or the narrow-age pool for university samples), rather than applying a mixed pooled mean as a default. Model percentiles require local validation before any individual screening deployment.

## Data availability

All data, code, audit logs, figures, and tests: github.com/DiligentQuaerere/china-hrv-norms (MIT). Archival: Zenodo DOI 10.5281/zenodo.24741127 (concept DOI, resolves to latest release). The repository rebuilds all outputs offline from a fresh clone; CI runs the nine-test suite on Python 3.11–3.13.

## References

*(to be finalized in journal format; verified records in refs_draft.txt)*

- Bigger JT Jr, Fleiss JL, Steinman RC, Rolnitzky LM, Schneider WJ, Stein PK (1995) RR variability in healthy, middle-aged persons compared with patients with chronic coronary heart disease or recent acute myocardial infarction. Circulation 91:1936–1943.
- Brozat M, Böckelmann I, Sammito S (2025) Systematic Review on HRV Reference Values. J Cardiovasc Dev Dis 12:214. DOI: 10.3390/jcdd12060214.
- Brinth LS, Jørgensen T, Mehlsen J et al. (2024) Normative values of short-term heart rate variability in a cross-sectional study of a Danish population. The DanFunD study. Scand J Public Health. DOI: 10.1177/14034948221124020.
- Chang LH, Huang MH, Lin IM (2024) Developing a Five-Minute Normative Database of Heart Rate Variability for Diagnosing Cardiac Autonomic Dysregulation for Patients with Major Depressive Disorder. Sensors 24. DOI per registry (PMC11207773).
- Dantas EM, Kemp AH, Andreão RV et al. (2018) Reference values for short-term resting-state heart rate variability in healthy adults: Results from the Brazilian Longitudinal Study of Adult Health—ELSA-Brasil. Psychophysiology 55:e13052.
- Lee CH, Lee JH, Son JW et al. (2018) Normative Values of Short-Term Heart Rate Variability Parameters in Koreans and Their Clinical Value for the Prediction of Mortality. Heart Lung Circ. DOI: 10.1016/j.hlc.2017.04.009.
- Luo D, Wan X, Liu J, Kemp AH (2018) Optimally estimating the sample mean from the median, range, and/or interquartile range. Stat Methods Med Res 27:1785–1805.
- Nunan D, Sandercock GR, Brodie DA (2010) A quantitative systematic review of Normal Values for Short-Term Heart Rate Variability in Healthy Adults. Pacing Clin Electrophysiol 33:1379–1394.
- Rocha ASL et al. (2024) Reference values for heart rate variability in older adults: a systematic review. Psychophysiology 61:e14661.
- Shaffer F, Ginsberg JP (2017) An Overview of Heart Rate Variability Metrics and Norms. Front Public Health 5:258.
- Shaffer F, Meehan ZM, Zerr CL (2020) A Critical Review of Ultra-Short-Term Heart Rate Variability Norms Research. Front Neurosci 14:594880.
- Task Force of the European Society of Cardiology and the North American Society of Pacing and Electrophysiology (1996) Heart rate variability: standards of measurement, physiological interpretation, and clinical use. Eur Heart J 17:354–381.
- Wan X, Wang W, Liu J, Tong T (2014) Estimating the sample mean and standard deviation from the sample size, median, range and/or interquartile range. BMC Med Res Methodol 14:135.
- Wang Z, Zou Y, Liu J et al. (2025) Heart rate variability in mental disorders: an umbrella review of meta-analyses. Transl Psychiatry. DOI: 10.1038/s41398-025-03339-x.
- Zeng F, Tang ZH, Li Z, Yu X, Zhou L (2014) Normative reference of short-term heart rate variability and estimation of cardiovascular autonomic neuropathy prevalence in Chinese people. J Endocrinol Invest 37:385–391.
- *(The 24 included cohorts are cited from the verified registry `data/extracted/china_hrv_studies.csv`; full author/year/title/journal/DOI records in refs_draft.txt.)*
