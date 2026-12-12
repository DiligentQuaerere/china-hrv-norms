# Methodology & Quality Control Audit

## 1. Alignment with and Extensions Beyond Nunan et al. (2010)

Nunan et al. (2010) (*Pacing Clin Electrophysiol*, 33(11):1407–1417) established the most widely cited short-term resting HRV reference by pooling 44 studies (N = 21,438) published between 1997 and 2008. This repository follows the same quantitative systematic-review paradigm for **Chinese adult cohorts in studies published between 2010 and 2026**, while adding five methodological upgrades:

1. **Strict Full-Text XML Provenance**: Every extracted value is verified verbatim against NCBI PubMed Central JATS full-text XML (`data/raw/xml_cache/`, gitignored to respect mixed PMC OA licenses and reproducible via `scripts/02_fetch_and_mine_tables.py`), with `PMCID`, `PMID`, `DOI`, and exact source table label logged in `data/extracted/china_hrv_studies.csv`. All 162 full-text candidates have an explicit decision in `data/extracted/manual_verification_log.csv`, and its `decision_origin` column records how each was reached: 24 inclusion entries and 60 hand-written exclusion notes (`manual_confirmed`), and 78 decisions by text-pattern rules (`rule_based`). No candidate falls through to a default exclusion.
2. **Dual Time-Window Stratification**: Primary synthesis restricts strictly to **5-minute resting recordings** (`strict_5min = True`, k = 21, N = 7,049), while retaining 7–10 min resting studies (k = 3, N = 89) in an explicit sensitivity layer (`China_All_ShortTerm_5to10min`).
3. **Random-Effects Meta-Analysis with HKSJ Adjustment**: Alongside Nunan-style unweighted means/ranges and sample-size weighted means, we compute DerSimonian–Laird random-effects pooled means, both conventional Wald 95% CIs and **Knapp–Hartung / HKSJ adjusted 95% CIs** (truncated at $q_{\text{adj}} = \max(1, Q_{\text{RE}}/(k-1))$, addressing the known anticonservatism of DL CIs under high $I^2$ and small $k$), $I^2$, $\tau^2$, and 95% prediction intervals.
4. **Explicit Ecological & Posture Separation**: Study-level age groupings (`Young (<30)`, `Middle (30-49)`, `Older (>=50)`) are explicitly flagged as **cohort mean-age strata** (not individual age cutoffs). We additionally publish a **narrow-age young adult / college cohort pool** (`pooled_norms_narrow_young.csv`, 8 studies, N = 3,478, selected for young age profiles) and **posture-stratified reference bands** (`Supine` vs. `Seated`) to describe protocol-specific pooled distributions.
5. **Exploratory Log-Normal Percentiles**: Right-skewed HRV metrics yield impossible negative lower bounds under $\mu \pm 1.96\sigma$. We derive population quantiles (`P5`–`P95`) via a log-normal total-variance model ($\sigma_{\text{total}}^2 = \bar{\sigma}_{\text{within}}^2 + \tau^2$).

---

## 2. Search Strategy & Eligibility Criteria

### Database & Queries
Five structured queries (`scripts/01_search_epmc.py`, with NCBI `tool`/`email` identification and `count <= retmax` truncation guards) were executed against NCBI PubMed Central on **2026-12-01** covering **2010-01-01 to 2026-12-31**:
- Total hits across 5 queries: **475**; deduplicated unique records: **312**.
- Title & metadata screening excluded **65** records → **247** passed to JATS XML retrieval (**247/247 retrieved**, with automatic retries and network-failure vs. OA-restriction separation).
- Automated XML filtering excluded **85** records → **162** candidates received an explicit decision in the candidate log: 24 manually confirmed inclusions, 60 manually confirmed exclusions and 78 rule-based exclusions (`data/extracted/manual_verification_log.csv`).
- Candidate assessment (inclusion entries, manual overrides, and rule-based decisions) excluded **138** records → **24 cohorts (N = 7,138)** included (**21 strict 5-min, N = 7,049**).

### Eligibility Criteria
- **Inclusion**: Chinese adult cohorts (age ≥ 18 y; Mainland China, Taiwan, Hong Kong, or Macau) whose publications report study-level health screening of participants; awake short-term resting HRV (primary 5 min; sensitivity 7–10 min); explicit analyzed sample size $n$ and ≥2 linear-scale HRV metrics.
- **Exclusion**: Pediatric/adolescent (<18 y), pregnant, elite athletes, strictly obese (BMI ≥ 28–30), or patient/subclinical-only studies without healthy controls; 24-h Holter, sleep-only, active task/exercise/stress-only, standing-only, or ultra-short (<3 min) recordings; correlation/regression/definition/delta-only tables; log-transformed-only linear scales; non-Chinese open datasets (PhysioNet, THEW, SHHS). From the 2026-12-12 re-screening: fixed-rate paced breathing; reports that do not identify the signal used for beat detection, directly or through a named single-principle device; and cohort means outside the plausibility bounds for five-minute recordings (SDNN 20–80 ms, RMSSD 18–75 ms).

**On the "healthy adults" scope**: health screening was applied at study level and is heterogeneous across the 24 cohorts — as it also is across the 44 cohorts of Nunan et al. (2010). Examples: the Wuhan community cohort (Feng 2014, N = 1,978) excluded major CVD/cancer/arrhythmia but includes 7.8% participants with diabetes (verified verbatim in the source XML); the Hong Kong frailty study contributes only its non-frail arm (Chen 2023, 4/33 reporting comorbidities); college cohorts (e.g., Wang 2026) are obesity-index studies with full BMI heterogeneity. This synthesis is therefore positioned as a pooled **cohort-level baseline for Chinese adult cohorts**, not a strictly-healthy individual norm; per-cohort screening descriptions are carried in `data/extracted/china_hrv_studies.csv` (`population_type`, `notes`) and Table S1 of the companion manuscript.

### Authorship, automation & review disclosure
- The search/extraction pipeline and statistical code were built with AI assistance (GLM, Qwen, DeepSeek, GPT) and every extraction/decision is logged in machine-readable audit files (`manual_verification_log.csv`, `screening_log_auto.csv`); study-level values were verified verbatim against JATS XML and reviewed by the authors. The synthesis protocol was **not preregistered** and no formal risk-of-bias instrument (e.g., ROBINS-I) was applied — both are stated as limitations. Candidate screening combined text-pattern rules over the mined title and tables with hand-written notes for inclusions and hard cases; an external review on 2026-12-05 found that the earlier wording ("all 162 manually verified") overstated this, and the log now carries `decision_origin`.
- The default CI rebuild re-runs the full synthesis offline; the verbatim XML audit in the test suite requires the local (gitignored) XML cache and spot-checks key studies rather than re-verifying every token of every table on each run.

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
   - **Non-standard normalized units (`LFnu`/`HFnu`)**: Wang (2026, `PMC13263787`) reports median `LFnorm = 38.33` and `HFnorm = 45.22` (sum = `83.55 ≠ 100`), and Aimaier (2022, `PMC9139412`) reports `LFnu = 55.9`, `HFnu = 48.0` (sum = `103.9 ≠ 100`, with no absolute LF/HF powers to verify the denominator). Both are flagged `nu_scale_standard = False` and excluded from the verified-nu layer `Strict_5min_StandardNuScale` (k = 4, N = 157: LFnu = 56.68, HFnu = 43.30 — exploratory only).
   - **Source typo omissions (uniform rule)**:
     - He B (2020, `PMC7765716`) Table 1 prints 5-min `LF/HF` SE as `10.17` (vs. `0.17` at 10 min and `0.19` at 2 min) → mean retained (`1.32`), SD omitted.
     - Lan JY (2022, `PMC9740393`) Table 2 Group LMf prints `LF/HF = 1.03 ± 0.07` (vs. SD `1.46/1.50/1.57` in the other three n=18–20 arms) → weighted mean across all 78 subjects retained (`1.766`), pooled SD omitted.
6. **Protocol, Reporting and Plausibility Exclusions (re-screened 2026-12-12)**: Three otherwise protocol-eligible candidates are excluded and kept in `data/extracted/excluded_outside_bounds.csv` for a sensitivity analysis (Section 5). Each breaks a rule that does not depend on the direction of its result, and each also has a five-minute cohort mean outside the bounds applied to every included cohort:
   - **Kong S (2026, `PMC13141333`)**: the report names a Spirit biofeedback system but not the sensor type or signal principle (a modular device that accepts several), so an ECG or PPG origin cannot be established. Healthy controls (n = 50) reported `SDNN = 40.045 ms` and `RMSSD = 7.071 ms`, below the 18 ms bound.
   - **Wang X (2015, `PMC4433678`)**: fixed-rate paced breathing (0.25 Hz, electric metronome). The healthy arm (n = 10) reported `SDNN = 152.82 ± 90.37 ms` and `RMSSD = 149.37 ± 90.59 ms`, and the report is inconsistent on the sensor (ear sensor in the methods, chest-wall electrodes elsewhere).
   - **Zhang Y (2025, `PMC12074143`)**: baseline `SDNN` (80.17–114.26 ms) and `RMSSD` (95.79–138.07 ms) exceeded the bounds in all three arms with SD greater than the mean in each (Polar V800 heart-rate monitor, supine 10-min baseline analysed in 5-min segments).

   The bounds (`PLAUSIBILITY_BOUNDS` in `scripts/03_build_verified_dataset.py`) have guarded the included cohorts since v1.1.0. They were chosen after the first 24 cohorts were extracted, and the 2026-12-12 re-screening applied them to every remaining candidate. They are reported as an analysis rule, not as a preregistered criterion.
7. **Cohort age values**: The age regression uses each cohort's mean age. For three cohorts this is a substitute rather than a reported mean: Li (2026, `PMC12868892`) reports a median (33.2 years); Ho (2026, `PMC13796441`) reports age-group counts, weighted to 31.5 years; He (2020, `PMC7765716`) reports an 18–35 year range, taken at its midpoint (26.5 years). The registry notes and the manuscript carry this disclosure. Removing the three changes the SDNN slope from −4.31 to −4.38 ms per decade and the RMSSD slope from −4.16 to −4.01 ms per decade (reproduced 2026-12-12; no such layer is part of the released outputs).

---

## 4. Funnel-Plot Asymmetry

Funnel-plot asymmetry on the strict 5-min pool is assessed in `scripts/04_analyze_norms.py` (`run_publication_bias` → `data/processed/publication_bias.csv`) and visualized in `figures/fig6_publication_bias_funnel.png`:

1. **Egger intercept test**: the study mean divided by its SE is regressed on precision (1/SE). We report conventional OLS and HC3 p-values and use HC3 for the reporting flag. Under the additive random-effects model the standardized response has approximate variance 1 + τ²/SE², which increases with precision.
2. **Exploratory Kendall rank correlation (formerly labeled "Begg-Mazumdar")**: Kendall $\tau$ between the **study means and their estimated sampling variances ($SE_i^2$)**. We deliberately label this *exploratory* rather than "Begg-Mazumdar": the classic statistic (as implemented in R `meta::metabias`, verified from source: `TE.s = (TE − TE.common) / sqrt(seTE² − seTE.common²)`, then `kentau(TE.s, seTE²)`) centers and rescales effect estimates by a common-effect estimate before correlating with variances; ours is the simpler descriptive variant. $SND_i$ is deliberately *not* used on either side: it is mechanically anti-correlated with $SE_i^2$ through its denominator, which would produce a spurious $\tau \approx -1$ independent of bias. Positive $\tau$ means larger study means accompany larger estimated variances — a pattern that can arise from larger within-study SDs as well as from sample-size effects, and cannot be causally decomposed with the present data.
3. **Verdict & power flags**: `egger_verdict` is based on the HC3-robust intercept p (α = 0.05); Kendall tau is reported alongside and never merged into the verdict. Layers with k < 10 are flagged `exploratory_k_below_10` (the `metabias` default k.min / Cochrane threshold); metrics with k < 5 are omitted (test degenerate).
4. **Two layers**: primary (all studies with mean + SD, including Luo–Wan conversions whose SEs are Wan-equation approximations) and sensitivity (original Mean±SD/SE only), mirroring the harmonization transparency of Section 3.

**Interpretation caveats** (in order of importance):
1. **Interpretation**: several factors can contribute to funnel asymmetry, including different cohorts, measurement procedures, and selective reporting.
2. **Power limits**: at the k ≈ 10–21 scale of this synthesis neither test is powerful; non-significant results indicate absence of *detected* asymmetry, not proof of symmetry, and are framed as screening evidence only.
3. **Attribution is hypothesis-level**: the disappearance of the RMSSD primary-layer signal in the sensitivity layer is *consistent with* approximate Luo–Wan SEs and/or right-skewed sampling of small cohorts, but the sensitivity layer also changes composition and k (20→14) — a causal attribution to the conversion method is not warranted; the corresponding pooled-mean shift (35.91→37.63 ms, +4.8%) is evidence that summary estimates depend on harmonization, not evidence about the asymmetry mechanism.
4. **Results**: no tested primary metric met the Egger HC3 threshold. Total power in the original-mean sensitivity analysis met the nominal threshold (k = 6, p = 0.020). Positive Kendall correlations describe the association between cohort means and estimated sampling variances. The analyses do not establish its cause. Possible overlap between the two Geng samples remains unresolved.

---

## 5. Sensitivity Checks Added on 2026-12-12

`run_plausibility_reinclusion` in `scripts/04_analyze_norms.py` adds each of the three candidates from Section 3, item 6 to the strict 5-min pool on its own and then all together (`data/processed/sensitivity_plausibility_reinclusion.csv`). The primary pools are not touched.

| Added to the primary pool (SDNN 44.45 ms, k = 21; RMSSD 35.91 ms, k = 20) | SDNN (ms) | RMSSD (ms) | RMSSD τ² (ms²) |
| --- | --- | --- | --- |
| Kong (2026) | 44.23 | 34.73 | 139.0 |
| Zhang (2025) | 44.88 | 36.39 | 81.9 |
| Wang (2015) | 44.92 | 36.47 | 82.1 |
| All three | 45.07 | 36.25 | 139.7 |

Every estimate lies within 1.2 ms of the primary value and inside its modified HKSJ interval. Re-including Kong raises the RMSSD between-cohort variance from 81.5 to 139.0 ms², which is consistent with a device or algorithm effect in that cohort. The layer is descriptive: it shows what the rules are worth and does not decide whether any of the three belongs in the primary analysis.

**Leave-one-cohort-out.** `run_leave_one_out` removes each strict 5-min cohort in turn and re-pools the rest (`data/processed/sensitivity_leave_one_out.csv`). Pooled SDNN ranged from 43.76 ms (without Yijing 2015) to 45.45 ms (without Chen 2023) and RMSSD from 35.12 ms (without Wang 2026) to 36.72 ms (without Li 2012), against 44.45 and 35.91 ms. Under a random-effects model a small cohort carries a weight not far from that of a large one, so single-cohort dependence is larger than the leave-two-largest-out check alone suggests. Every value lies inside the modified HKSJ interval of the primary estimate.

**Small cohorts.** Restricting to cohorts with fewer than 500 participants leaves the same 19 cohorts as the leave-two-largest-out layer (SDNN 44.62 ms, RMSSD 36.02 ms), because only the Anqing and Wuhan cohorts exceed 500 participants.

**Tianjin reports.** Geng (2022a) and Geng (2022b) come from the same laboratory in the same year. Without 2022a, pooled SDNN is 44.35 ms and RMSSD 36.14 ms; without 2022b, 43.93 and 35.62 ms; without both, 43.81 and 35.84 ms. Whether the volunteer pools overlap cannot be determined from the reports.

---

## 6. Known Limitations

1. **Open-Access Indexing Bias**: Automated PMC retrieval misses paywalled journals in any language — not only Chinese databases (CNKI, Wanfang, VIP) but also paywalled English-language outlets. The most salient example is **Zeng et al. (2014, *J Endocrinol Invest* 37:385–391, PMID 24633734)**, a Shanghai community study (3,012 screened → 2,092 analyzed; 371 strictly healthy subsample, mean age 56.5 y, supine) that reports frequency-domain-only normative cutoffs (TP P5 = 356.13 ms², LF P5 = 55.45 ms², HF P5 = 36.64 ms², LF/HF P2.5–P97.5 = 0.3–6.5). Even with full text in hand it would **not** qualify for the strict 5-min primary pool: (i) the HRV analysis window is not reported (15-min recording, unspecified epoch); (ii) frequency-domain metrics only (no SDNN/RMSSD); (iii) recorded via radial-artery pulse-wave transducer (HMX-3C) with the FDP-1 system rather than ECG-derived RR intervals. It is cited as a complementary single-center reference in the Discussion of the companion manuscript rather than synthesized.
2. **High Heterogeneity ($I^2 > 95\%$) & Ecological Grouping**: Both DL and HKSJ intervals reflect high between-study variance across age, posture, spectral algorithms (FFT vs. AR vs. Lomb–Scargle), and detrending. Prefer narrow-age and posture-stratified estimates over a grand mean.
3. **Summary-Level Synthesis vs. IPD**: Log-normal reference bands are parametric approximations rather than empirical individual-level quantiles; coverage in the intended population requires independent validation.
4. **Sensitivity Cohort Composition**: Goldbeck (2021, `PMC8208883`, 7-min rest) recruited experienced Qigong practitioners and is excluded from the primary strict 5-min synthesis.
5. **Analysis rules applied after the primary results were known**: The plausibility bounds have guarded the included cohorts since v1.1.0 but were chosen after those cohorts were extracted, and the paced-breathing and signal-reporting rules were written on 2026-12-12. Re-including the three excluded candidates moves the pooled estimates by at most 1.2 ms (Section 5).
6. **Breathing instructions are mostly unreported**: None of the 24 included reports describes fixed-rate paced breathing for the resting baseline. Ho (2026) states spontaneous breathing, Geng (2022a/b) required at least 10 breaths/min, He (2020) used normal respiration, and Li (2026) mentions metronome guidance only for a separate deep-breathing test. Most reports do not describe the instruction at all. Breathing rate affects short-term HRV, so this remains an unmeasured source of heterogeneity.
