# Five-Minute Resting Heart Rate Variability in Chinese Adult Cohorts: An Open, Reproducible Meta-analysis

**Authors:** [First Author]¹, [Co-authors TBD]¹
**Affiliations:** ¹ [University / Institution, City, China]
**Correspondence:** [email]

> NOTE TO AUTHORS: fill names/affiliations before submission. medRxiv requires real names and e-mail addresses; ORCID is recommended.

**Keywords:** heart rate variability; Chinese adults; systematic review; meta-analysis; reproducibility

---

## Abstract

**Background** Five-minute heart rate variability (HRV) measures vary with the study population and recording protocol. We assembled an open dataset of published Chinese adult cohorts to summarize resting HRV and compare the estimates with the historical review by Nunan et al. (2010).

**Methods** We searched PubMed Central for publications from 2010 to 2026 and included 24 cohorts (7,138 participants), of which 21 (7,049 participants) contributed five-minute resting epochs to the primary synthesis. Cohorts used varying health eligibility criteria, and some included participants with chronic conditions. We estimated random-effects means with modified Hartung–Knapp–Sidik–Jonkman (HKSJ) confidence intervals and summarized results by cohort mean age and recording posture. Screening records, source-table references, extracted summaries, and analysis code are public.

**Results** The pooled standard deviation of normal-to-normal intervals (SDNN) was 44.45 ms (modified HKSJ 95% CI 39.95–48.94). The pooled root mean square of successive differences (RMSSD) was 35.91 ms (31.51–40.31). These estimates were 11.1% and 14.5% below the historical summaries, respectively, with substantial heterogeneity (I² = 98.9% and 99.2%). Pooled SDNN was 50.09 ms in the selected young-adult cohorts and 36.10 ms in cohorts with mean age ≥50 years. Pooled LF/HF was 1.10 in the supine stratum and 2.33 in the seated stratum.

**Conclusions** The available Chinese adult cohorts showed substantial variation in five-minute resting HRV. The open dataset and analysis code support comparisons among published cohorts with similar protocols. The model-based percentiles are exploratory and require validation in the intended population before individual use.

---

## 1. Introduction

Heart rate variability (HRV) quantifies beat-to-beat fluctuations in cardiac rhythm. Five-minute recordings are widely used in autonomic research, and their interpretation depends on recording and analysis conditions (Task Force, 1996; Shaffer & Ginsberg, 2017).

Nunan et al. (2010) summarized short-term HRV across 44 studies that enrolled 21,438 participants in total. Subsequent studies reported estimates for cohorts in South Korea (Lee et al., 2018), Brazil (Dantas et al., 2018), Denmark (Brinth et al., 2024), Taiwan (Chang et al., 2024), and mainland China (Zeng et al., 2014). The choice of cohort and acquisition protocol matters when comparing these summaries.

China-HRV-Norms summarizes five-minute resting HRV in published Chinese adult cohorts. Its study registry links the extracted summaries to original tables, and the open code reproduces the pooling, stratification, and sensitivity analyses. We use the Nunan summary as a historical comparator.

---

## 2. Methods

### 2.1 Search, eligibility, and cohort health screening

We ran five queries in NCBI PubMed Central on 1 December 2026, with a publication date filter from 1 January 2010 through 31 December 2026 (Supplement S1). After screening, the reference lists of all included cohorts were screened for additional eligible cohorts (backward citation): 1,008 references were harvested, of which 941 were unique and 318 had HRV-related titles; after removing 14 records already screened, 304 were assessed, and no additional eligible cohort was identified. Figure 1 presents the selection flow using PRISMA 2020 reporting conventions (Page et al., 2021). The searches returned 475 hits and 312 distinct records. After title screening, we retrieved 247 full texts as JATS XML. The automated full-text filter retained 162 records based on study affiliation, protocol text, and HRV tables. The candidate log records a decision for each of the 162 candidates and how it was reached: 24 inclusion entries and 60 hand-written exclusion notes, and 78 rule-based exclusions inferred from titles and table text. The title and XML screening log and the candidate decision log are both public.

Eligible reports provided awake resting HRV summaries from adult cohorts recruited in mainland China, Taiwan, Hong Kong, or Macau, with an analyzed sample size and at least two HRV metrics on their original scales. The primary analysis used five-minute analysis epochs, including epochs selected from longer recordings or averaged within participants. We retained three cohorts with 7–10-minute resting epochs for a duration sensitivity analysis. We excluded pediatric, pregnant, elite-athlete, obesity-only, and patient-only cohorts without an eligible comparison group, as well as sleep, active-task, exercise, standing-only, and out-of-window results. We also excluded reports that used fixed-rate paced breathing, reports that did not identify the signal used for beat detection, and cohorts whose reported five-minute means fell outside plausibility bounds for five-minute recordings (SDNN 20–80 ms, RMSSD 18–75 ms). These bounds had guarded the included cohorts since the first release of the dataset; they were applied to the remaining candidates on 12 December 2026 and are reported as an analysis rule rather than a preregistered criterion.

We used the eligible samples as defined by the source studies, with varying health screening. The Wuhan community sample excluded serious disease and some medications affecting HRV, and 7.8% of its 1,978 participants had diabetes (Feng et al., 2014). Four of the 33 participants in the Hong Kong non-frail group reported comorbidities (Chen et al., 2023). The full Anqing student cohort included participants across BMI categories (Wang et al., 2026). Table S1 and the registry document the samples used. The estimates describe the included cohorts under these eligibility rules.

### 2.2 Data harmonization and auditing

The dataset builder combines disjoint baseline arms using the Cochrane Handbook formula, selects one baseline condition per cohort for repeated measurements, converts SE to SD (SD = SE × √n), and uses Luo et al. (2018) and Wan et al. (2014) to approximate means and SDs from medians and quartiles. Where only the median and IQR width were available, the median approximated the mean and the IQR width informed the SD estimate. Values reported as power spectral density (ms²/Hz) were kept separate from integrated power (ms²). We omitted two flagged LF/HF dispersions from variance-based synthesis and retained the corresponding means for descriptive summaries. Three otherwise eligible candidates were excluded under these rules (Table S2): one did not report its signal type, one used fixed-rate paced breathing, and all three reported five-minute means outside the bounds. A sensitivity analysis re-includes them (Section 3.5).

We flagged normalized LF and HF when the reported values could not be reconciled with complementary normalized powers. The normalized medians in Wang et al. (2026) sum to 83.55. The LF and HF entries in Aimaier et al. (2022) sum to 103.9, and the table does not clearly specify their units. The registry retains the reported values, while the restricted normalized-unit summary excludes both cohorts. XML checks in the automated test suite spot-check selected source values when the cache is present.

### 2.3 Statistical synthesis

For each metric we calculated unweighted and sample-size-weighted means and, for cohorts with both a mean and an SD, a DerSimonian–Laird random-effects mean. We report Wald 95% CIs, modified HKSJ 95% CIs with the variance multiplier bounded below at 1, I², τ², and prediction intervals for study means where estimable. We grouped cohorts by mean age (<30, 30 to <50, and ≥50 years) and, separately, by posture (supine or seated). A further subset consisted predominantly of college cohorts selected for their young age profiles. The age analysis used weighted least squares with cohort mean age as the sole predictor and weights based on the intercept-only random-effects synthesis. For three cohorts the age value is not a reported mean: 33.2 years is a median (Chengdu cohort), 31.5 years is estimated from age-group counts (Hong Kong cohort), and 26.5 years is the midpoint of the reported 18–35 year range (Shenyang cohort). We report weighted R², nominal p-values, and Spearman ρ.

We estimated exploratory P5–P95 percentiles by matching a log-normal distribution to the random-effects mean and the sum of the pooled within-cohort variance and estimated between-cohort variance. We used degrees-of-freedom weighting for the pooled within-cohort variance. We report point estimates of these percentiles for the full five-minute pool and for separate cohort mean-age and posture strata. These estimates depend on the assumed distribution and the cohorts contributing to each metric.

Sensitivity analyses used (1) ECG-only data, (2) data excluding the Anqing and Wuhan cohorts, (3) metrics with an originally reported mean and SD or SE, and (4) data excluding the two cohorts with flagged normalized units. The fourth exclusion applies to the entire cohort in that analysis. We also repeated the synthesis with the 7–10-minute cohorts included. A further layer adds the three candidates excluded under the protocol, reporting and plausibility rules, each alone and all together.

For the Egger intercept test (Egger et al., 1997), we regressed study mean divided by SE on 1/SE. We calculated nominal p-values using conventional OLS and HC3 covariance and used HC3 for the asymmetry flag. Under an additive random-effects model, the approximate variance of the standardized response is 1 + τ²/SE², which increases with precision when τ² is positive. We separately report an exploratory Kendall rank correlation between study means and estimated sampling variances (SE²), using the unstandardized means. Tests with fewer than 10 cohorts are flagged as exploratory, and tests with fewer than five cohorts are omitted. The tests were interpreted in light of heterogeneity and the limited number of cohorts.

### 2.4 Openness, automation, and reproducibility disclosure

The public repository contains the search and selection scripts, study registry, decision logs, statistical code, output tables, figure scripts, and unit tests. With dependencies installed, a fresh clone can rebuild the extracted analysis dataset, pooled estimates, figures, and README tables from the committed inputs. A new literature search and retrieval of source XML require network access.

GLM, Qwen, DeepSeek, and GPT assisted development of the search, extraction, and analysis code. GLM and GPT also assisted drafting and editing the manuscript; the division of labour between the author and these tools is documented in `AI_USE.md` in the repository. The protocol was not preregistered; it was registered retrospectively on OSF Registries (https://doi.org/10.17605/OSF.IO/DFX3S) using the Generalized Systematic Review Registration form, with the retrospective status and the analyses added after inspecting results stated in the registration record. We did not apply a formal study-level risk-of-bias instrument.

---

## 3. Results

### 3.1 Included cohorts

We included 24 cohorts from 17 site labels in mainland China, Taiwan, and Hong Kong (7,138 participants; Figure 1 and Table S1). Of these, 23 used ECG-derived intervals and one used earlobe photoplethysmography (PPG). Twelve cohorts were recorded supine, 11 seated, and one in an unspecified posture. The primary five-minute pool contained 21 cohorts (7,049 participants; 20 ECG and one PPG; nine supine, 11 seated, and one unspecified). Cohort sizes ranged from 10 to 3,180, and mean ages from 19.3 to 61.4 years. The Anqing and Wuhan cohorts contributed 72% of the participants across all 24 cohorts.

![Study selection flow](../figures/fig1_prisma_flow.png)

**Figure 1.** Selection of eligible cohorts from the PubMed Central search.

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

HF showed the largest relative difference in Table 1. Between-cohort I² was 98.9% for SDNN and 99.2% for RMSSD. The corresponding prediction intervals for study means were 25.86–63.04 ms and 16.44–55.39 ms, respectively (Figure 2). The restricted normalized-unit summary included four cohorts (157 participants) and is provided in the repository as a descriptive result.

![Forest plots for SDNN and RMSSD](../figures/fig3_forest_sdnn_rmssd.png)

**Figure 2.** Cohort estimates and pooled means for SDNN and RMSSD in the primary five-minute analysis. Horizontal lines show cohort-level 95% confidence intervals. Diamonds show pooled estimates and their modified HKSJ 95% confidence intervals. The thin capped line behind each diamond is the 95% prediction interval for the mean of a new cohort.

### 3.3 Age strata and meta-regression

In cohorts with mean age ≥50 years, pooled SDNN and RMSSD were 36.10 and 30.13 ms, respectively. The corresponding estimates in cohorts with mean age <30 years were 50.10 and 40.32 ms. Among eight selected young-adult cohorts (3,478 participants), pooled SDNN was 50.09 ms (Wald 95% CI 46.01–54.16) and RMSSD was 40.24 ms (37.13–43.34). In univariable analyses, a 10-year higher cohort mean age was associated with 4.31 ms lower SDNN (weighted R² = 0.382, p = 0.0028; Spearman ρ = −0.666, p = 0.0010) and 4.16 ms lower RMSSD (weighted R² = 0.387, p = 0.0034; Spearman ρ = −0.669, p = 0.0013).

### 3.4 Posture strata

Pooled RMSSD was 39.15 ms in supine cohorts and 33.44 ms in seated cohorts. Pooled HF was 519.59 and 235.21 ms², respectively. Pooled LF/HF was 1.10 (modified HKSJ 95% CI 0.72–1.49) in six supine cohorts and 2.33 (1.24–3.42) in six seated cohorts. These are separate syntheses of different cohorts.

### 3.5 Sensitivity layers

**Table 2. Sensitivity analyses (strict 5-min pool; k and N are the counts entering each random-effects estimate).**

| Layer | SDNN (ms) | RMSSD (ms) | LF/HF |
| --- | --- | --- | --- |
| Primary (all with SD) | 44.45 (k=21, N=7,049) | 35.91 (k=20, N=7,015) | 1.68 (k=13, N=5,795) |
| ECG-only | 44.23 (k=20, N=6,952) | 35.54 (k=19, N=6,918) | 1.68 (k=13, N=5,795) |
| Leave-two-largest-out | 44.62 (k=19, N=1,891) | 36.02 (k=18, N=1,857) | 1.72 (k=11, N=637) |
| Originally reported mean and SD or SE | 47.24 (k=15, N=1,029) | 37.63 (k=14, N=995) | 1.96 (k=9, N=404) |
| Excluding cohorts with flagged nu values | 43.95 (k=19, N=3,822) | 35.30 (k=18, N=3,788) | 1.75 (k=11, N=2,568) |
| Primary + 3 candidates excluded by analysis rules | 45.07 (k=24, N=7,144) | 36.25 (k=23, N=7,110) | 1.76 (k=15, N=5,880) |
| Cohorts with fewer than 500 participants | 44.62 (k=19, N=1,891) | 36.02 (k=18, N=1,857) | 1.72 (k=11, N=637) |
| Without both Tianjin reports (Geng 2022a/b) | 43.81 (k=19, N=7,011) | 35.84 (k=18, N=6,977) | 1.60 (k=11, N=5,757) |

For SDNN and RMSSD, each of the ECG-only and leave-two-largest-out estimates was within 0.5 ms of the primary estimate. Restricting to originally reported means increased the pooled estimates of SDNN, RMSSD, and LF/HF by 6.3%, 4.8%, and 16.7%, respectively. This restriction also changed the contributing cohorts, so the observed differences combine effects of reporting format and sample composition. Adding the three 7–10-minute cohorts gave pooled SDNN of 45.80 ms and RMSSD of 38.10 ms. Adding the three candidates excluded by the analysis rules gave pooled SDNN of 45.07 ms and RMSSD of 36.25 ms. Added alone, the cohort that did not report its signal type (Kong et al., 2026) lowered RMSSD to 34.73 ms, and the other two raised SDNN to 44.88 ms (Zhang et al., 2025) and 44.92 ms (Wang et al., 2015). In leave-one-cohort-out analysis, pooled SDNN ranged from 43.76 to 45.45 ms and RMSSD from 35.12 to 36.72 ms, depending on the cohort removed. Restricting the synthesis to cohorts with fewer than 500 participants leaves the same 19 cohorts as the leave-two-largest-out layer. Because the two 2022 Tianjin reports (Geng 2022a and Geng 2022b in the repository registry) may share volunteers, we repeated the synthesis without each report and without both: pooled SDNN was 44.35, 43.93 and 43.81 ms and RMSSD 36.14, 35.62 and 35.84 ms.

### 3.6 Funnel-plot asymmetry

No tested metric in the primary pool met the nominal 0.05 threshold with Egger HC3 (for example, SDNN p = 0.835 and RMSSD p = 0.171). Total power met that threshold in the original-mean sensitivity analysis (six cohorts, p = 0.020), where the result is exploratory. The Kendall correlations of study means with estimated sampling variances were positive for the tested metrics, including SDNN (τ = 0.4095, p = 0.009) and RMSSD (τ = 0.4526, p = 0.0047). Sampling variance reflects within-cohort dispersion as well as sample size. With heterogeneous cohorts and few studies per test, the results leave the role of selective reporting uncertain.

### 3.7 Model-estimated percentiles

The fitted SDNN P5 was 24.43 ms for cohorts with mean age <30 years and 17.27 ms for cohorts with mean age ≥50 years. The fitted LF/HF P90 was 2.08 in the supine stratum and 4.48 in the seated stratum. The full set of exploratory percentile estimates is available in the repository.

---

## 4. Discussion

### 4.1 Principal findings

The included cohorts varied substantially in five-minute resting HRV. The pooled SDNN and RMSSD estimates were lower than the historical Nunan summaries, and both metrics were inversely associated with cohort mean age in univariable analyses. The two reviews differed in participant characteristics, protocols, and pooling methods. These descriptive differences therefore have multiple plausible explanations. The age analysis describes associations across cohorts, and the posture analysis compares cohorts measured under different conditions. Breathing, acquisition, and spectral methods can also influence the frequency-domain results.

### 4.2 Relation to prior Chinese and Asian baselines

Zeng et al. (2014) reported frequency-domain measures in 371 adults selected from a Shanghai community study. Their supine pulse-wave protocol had an unspecified analysis epoch, so those data were not pooled here. The Taiwanese sample reported by Chang et al. (2024) contributed to this synthesis. Its results document one of the source cohorts.

### 4.3 Strengths

Readers can trace the contributing cohorts to the source tables and reproduce the synthesis from the archived inputs in the repository. The sensitivity analyses show how estimates change under different cohort and reporting-format restrictions.

### 4.4 Limitations

Searching PubMed Central alone and requiring extractable XML tables may have missed eligible studies. We did not search Chinese bibliographic databases such as CNKI, Wanfang, or VIP. Rule-based exclusions may also have missed studies whose protocols or results were described differently. The review had no preregistered protocol or formal study-level risk-of-bias assessment. Potential participant overlap between the two 2022 Geng reports could not be resolved from the publications, and the synthesis treats them as distinct cohorts. Three candidates were excluded by rules applied after the primary results were known; re-including them shifted the pooled estimates by at most 1.2 ms. Breathing instructions for the resting baseline were described in only a few of the 24 included reports.

Health eligibility and measurement methods varied. Convenience samples, student recruitment, and the large Wuhan community cohort limit generalizability. For example, Wuhan accounted for 1,978 of the 2,164 participants in the ≥50-year cohort-mean-age stratum for SDNN, though its participants ranged from 20 to 74 years. The age and posture strata were summarized separately. The reported age slope can reflect differences in cohort composition and protocol, and the posture comparison can reflect differences between the cohorts contributing to each group. The percentile estimates impose a log-normal distribution on pooled summaries, have no estimated uncertainty intervals, and in some strata and metrics are based on a single cohort.

### 4.5 Use

The tables provide descriptive comparisons for research cohorts measured under similar conditions. Individual screening would require separate validation in the intended population, including the coverage of the proposed percentiles.

## Data availability

The study registry, screening records, synthesis outputs, scripts, and figures are available in the [China-HRV-Norms repository](https://github.com/DiligentQuaerere/china-hrv-norms). Archived releases are indexed under the [Zenodo concept DOI](https://doi.org/10.5281/zenodo.24741127). Full-text XML remains available from the original sources where distributed.

## Supplementary material

[Supplement S1 and Table S1](supplement.md) provide the search queries and the included-cohort registry.

## References

- Aimaier G et al. (2022) Interictal heart rate variability as a biomarker for comorbid depressive disorders among people with epilepsy. Brain Sci 12:671. DOI: 10.3390/brainsci12050671.
- Brinth LS, Jørgensen T, Mehlsen J et al. (2024) Normative values of short-term heart rate variability in a cross-sectional study of a Danish population. The DanFunD study. Scand J Public Health 52:48–57. DOI: 10.1177/14034948221124020.
- Chang LH, Huang MH, Lin IM (2024) Developing a five-minute normative database of heart rate variability for diagnosing cardiac autonomic dysregulation for patients with major depressive disorder. Sensors 24:4003. DOI: 10.3390/s24124003.
- Chen H, Tse MMY, Chung JWY et al. (2023) Effects of posture on heart rate variability in non-frail and prefrail individuals: a cross-sectional study. BMC Geriatr. DOI: 10.1186/s12877-023-04585-8.
- Dantas EM, Kemp AH, Andreão RV et al. (2018) Reference values for short-term resting-state heart rate variability in healthy adults: Results from the Brazilian Longitudinal Study of Adult Health—ELSA-Brasil. Psychophysiology 55:e13052.
- Egger M, Davey Smith G, Schneider M, Minder C (1997) Bias in meta-analysis detected by a simple, graphical test. BMJ 315:629–634. DOI: 10.1136/bmj.315.7109.629.
- Feng Y, Sun H, Song Y et al. (2014) A community study of the effect of polycyclic aromatic hydrocarbon metabolites on heart rate variability using the Framingham score. Occup Environ Med. DOI: 10.1136/oemed-2013-101884.
- Kong S et al. (2026) Differences in anxiety, depression, and heart rate variability between patients with methamphetamine use disorder and heroin use disorder patients on methadone maintenance treatment. BMC Psychiatry. DOI: 10.1186/s12888-026-08000-5.
- Lee CH, Lee JH, Son JW et al. (2018) Normative values of short-term heart rate variability parameters in Koreans and their clinical value for the prediction of mortality. Heart Lung Circ 27:576–587. DOI: 10.1016/j.hlc.2017.04.009.
- Luo D, Wan X, Liu J, Kemp AH (2018) Optimally estimating the sample mean from the median, range, and/or interquartile range. Stat Methods Med Res 27:1785–1805.
- Nunan D, Sandercock GR, Brodie DA (2010) A quantitative systematic review of normal values for short-term heart rate variability in healthy adults. Pacing Clin Electrophysiol 33:1407–1417. DOI: 10.1111/j.1540-8159.2010.02841.x.
- Page MJ et al. (2021) The PRISMA 2020 statement: an updated guideline for reporting systematic reviews. BMJ 372:n71. DOI: 10.1136/bmj.n71.
- Shaffer F, Ginsberg JP (2017) An Overview of Heart Rate Variability Metrics and Norms. Front Public Health 5:258.
- Task Force of the European Society of Cardiology and the North American Society of Pacing and Electrophysiology (1996) Heart rate variability: standards of measurement, physiological interpretation, and clinical use. Eur Heart J 17:354–381.
- Wan X, Wang W, Liu J, Tong T (2014) Estimating the sample mean and standard deviation from the sample size, median, range and/or interquartile range. BMC Med Res Methodol 14:135.
- Wang J, Ding X, Wang J et al. (2026) Association between obesity indices and heart rate variability: A cross-sectional study in Asian young college students. Cardiol Res Pract. DOI: 10.1155/crp/5718188.
- Wang X et al. (2015) Effects of GUASHA on heart rate variability in healthy male volunteers under normal condition and weightlifters after weightlifting training. Evid Based Complement Alternat Med 2015:268471. DOI: 10.1155/2015/268471.
- Zhang Y et al. (2025) Effects of acute exercise programs on heart rate variability and vascular function in sedentary college students: A randomized controlled trial. Medicine. DOI: 10.1097/MD.0000000000042346.
- Zeng F, Tang ZH, Li Z, Yu X, Zhou L (2014) Normative reference of short-term heart rate variability and estimation of cardiovascular autonomic neuropathy prevalence in Chinese people. J Endocrinol Invest 37:385–391.
- *(The 24 included cohorts are cited from the verified registry `data/extracted/china_hrv_studies.csv`; full author/year/title/journal/DOI records in refs_draft.txt.)*
