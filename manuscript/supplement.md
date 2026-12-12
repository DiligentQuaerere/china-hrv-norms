# Supplementary material

## Supplement S1. PubMed Central search

The search used the NCBI ESearch endpoint with database set to PMC and was run on 1 December 2026. The strings below are reproduced from the search script. The publication date filter was set to 1 January 2010 through 31 December 2026.

### Q1_normative_chinese

```text
("heart rate variability"[Title/Abstract] OR "HRV"[Title/Abstract]) AND ("Chinese"[Body - All Words] OR "China"[Affiliation]) AND ("normative"[Body - All Words] OR "reference values"[Body - All Words] OR "normal values"[Body - All Words] OR "healthy adults"[Body - All Words] OR "healthy Chinese"[Body - All Words]) AND ("5 min"[Body - All Words] OR "5-min"[Body - All Words] OR "5 minutes"[Body - All Words] OR "five minutes"[Body - All Words] OR "short-term"[Body - All Words]) AND "SDNN"[Body - All Words] AND "RMSSD"[Body - All Words] AND "2010/01/01"[PDAT] : "2026/12/31"[PDAT]
```

### Q2_healthy_controls_students

```text
"heart rate variability"[Title/Abstract] AND "SDNN"[Body - All Words] AND "RMSSD"[Body - All Words] AND "LF/HF"[Body - All Words] AND ("China"[Affiliation] AND ("Chinese"[Body - All Words] OR "Beijing"[Body - All Words] OR "Shanghai"[Body - All Words] OR "Guangzhou"[Body - All Words] OR "Wuhan"[Body - All Words] OR "Chengdu"[Body - All Words] OR "Nanjing"[Body - All Words] OR "Taiwan"[Body - All Words])) AND ("healthy controls"[Body - All Words] OR "healthy volunteers"[Body - All Words] OR "college students"[Body - All Words] OR "university students"[Body - All Words] OR "healthy subjects"[Body - All Words] OR "healthy participants"[Body - All Words]) AND ("5 min"[Body - All Words] OR "5-min"[Body - All Words] OR "5 minutes"[Body - All Words] OR "five-minute"[Body - All Words]) AND "2010/01/01"[PDAT] : "2026/12/31"[PDAT]
```

### Q3_title_hrv_chinese_healthy

```text
"heart rate variability"[Title] AND ("Chinese"[Title/Abstract] OR "China"[Affiliation]) AND ("healthy"[Title/Abstract] OR "control"[Title/Abstract] OR "students"[Title/Abstract]) AND "SDNN"[Body - All Words] AND "RMSSD"[Body - All Words] AND "2010/01/01"[PDAT] : "2026/12/31"[PDAT]
```

### Q4_chinese_5min_healthy_broad

```text
"heart rate variability"[Title/Abstract] AND ("healthy controls"[Body - All Words] OR "healthy adults"[Body - All Words] OR "healthy volunteers"[Body - All Words] OR "healthy subjects"[Body - All Words]) AND ("5-min"[Body - All Words] OR "5 min"[Body - All Words] OR "five-minute"[Body - All Words]) AND ("China"[Affiliation] OR "Taiwan"[Affiliation] OR "Hong Kong"[Affiliation]) AND "SDNN"[Body - All Words] AND "RMSSD"[Body - All Words] NOT "24-hour"[Title] NOT "24-h"[Title] NOT "Holter"[Title] AND "2010/01/01"[PDAT] : "2026/12/31"[PDAT]
```

### Q5_chinese_taiwanese_normative_community

```text
"heart rate variability"[Title/Abstract] AND ("Chinese"[Title/Abstract] OR "Taiwanese"[Title/Abstract]) AND ("healthy"[Title/Abstract] OR "normal"[Title/Abstract] OR "normative"[Title/Abstract] OR "reference"[Title/Abstract] OR "adults"[Title/Abstract] OR "students"[Title/Abstract]) AND "SDNN"[Body - All Words] AND ("5 min"[Body - All Words] OR "5-min"[Body - All Words] OR "5 minutes"[Body - All Words] OR "short-term"[Body - All Words]) NOT "24-hour"[Title] NOT "Holter"[Title] AND "2010/01/01"[PDAT] : "2026/12/31"[PDAT]
```

## Table S1. Included cohorts

The epoch column describes the analysis epoch or the epoch length used in the original summary. The reported age field preserves the source description in the registry. A linked DOI identifies each source article.

| Cohort | Analyzed N | Mean age, y | Age range or description | Epoch, min | Posture | Sensor | Source table | Eligibility or acquisition notes |
| --- | ---: | ---: | --- | ---: | --- | --- | --- | --- |
| [Wang_2026_Anqing](https://doi.org/10.1155/crp/5718188) | 3180 | 19.56 | 18-24 | 5.0 | Supine | ECG | Table 1 (Overall) | 12-lead ECG (CONTE 8000G, 1000 Hz), 5-min supine rest; largest Chinese young adult cohort. Note: Table 1 LFnorm+HFnorm medians sum to 83.55 (non-standard denominator vs LF+HF=100), so flagged nu_scale_standard=False. |
| [Feng_2014_Wuhan](https://doi.org/10.1136/oemed-2013-101884) | 1978 | 50.4 | 20-74 | 5.0 | Seated | ECG | Table 1 (Total population) | 3-channel digital ECG (Lifecard CF, 1024 Hz), >=5-min rest seated, 5-min epoch; serious conditions and selected medications excluded; 7.8% had diabetes. |
| [Li_2012_Wuhan](https://doi.org/10.1371/journal.pone.0044562) | 470 | 42.9 | Adult workers | 5.0 | Seated | ECG | Table 2 & Table 3 (Control group) | Office control group (non-coke-oven workers); 3-channel 1024 Hz ECG seated after >=5-min rest, 5-min epoch. |
| [Chang_2024_Kaohsiung](https://doi.org/10.3390/s24124003) | 311 | 39.29 | 20-70 | 5.0 | Seated | ECG | Table 2 (HC Group) | Dedicated 5-min normative database; Lead II ECG (Infiniti 6.0, 2048 Hz) sitting-rest; frequency indices reported as ln(ms2/Hz) only. |
| [Li_2026_Chengdu](https://doi.org/10.1038/s41598-025-34682-0) | 200 | 33.2 | 18-65 | 5.0 | Supine | ECG | Table 1 & Table 2 (HC Supine resting test) | West China Hospital of Sichuan University; community-recruited HC, 5-min supine resting ECG; age reported as median 33.2 (IQR 24.6-41.8). |
| [Tang_2025_Shiyan](https://doi.org/10.1161/JAHA.125.044585) | 159 | 41.94 | 20-70 | 5.0 | Seated | ECG | Table 1 (n=159) | Shiyan community adults free of tumor/CVD; 1024 Hz ECG (10-min recording, standard 5-min short-term epoch per HUST protocol). |
| [Tao_2024_Jinhua](https://doi.org/10.1038/s41598-024-69578-y) | 132 | 24.023 | Young adults | 5.0 | Seated | ECG | Table 1 & Table 5 (Pre-test) | 4 randomized baseline arms (n=33 each) pooled via Cochrane formula; Firstbeat wearable ECG 5-min pre-exercise baseline. |
| [Ho_2026_HongKong](https://doi.org/10.3389/fpsyt.2026.1972071) | 97 | 31.5 | 18-60 | 5.0 | Seated | PPG | Table 1 & Table 3 (N=97) | Healthy Chinese adults with normal BMI (18.5-22.9); 15-min rest + 5-min seated earlobe PPG (emWave Pro Plus); age estimated from bracket midpoints. |
| [Lan_2022_Taipei](https://doi.org/10.3390/s22239258) | 78 | 40.821 | Adult ASA-I | 5.0 | Supine | ECG | Table 1 & Table 2 (Baseline/Awake) | ASA I healthy adults free of CVD/DM; supine >=5-min rest baseline ECG (no premedication); LFP/HFP excluded from ms2 pool due to ms2/Hz label; Group LMf LF/HF SD=0.07 suspected source typo so pooled LF/HF SD omitted. |
| [Yang_2026_Hualien](https://doi.org/10.3389/fcvm.2026.1899142) | 64 | 50.63 | 24-79 | 5.0 | Supine | ECG | Table 1 (Group 1, standard RRI) | Healthy individuals (HbA1c < 6.5%) from Hualien Hospital health examination center; Lead II ECG standard RRI row only. |
| [Xu_2025_Hangzhou](https://doi.org/10.1186/s40359-025-03823-5) | 59 | 22.29 | University students | 5.0 | Seated | ECG | Table 2 & Table 3 (T1 baseline) | Zhejiang University healthy students; 200 Hz portable ECG seated resting T1 baseline before TSST; LF/HF reported as ln only. |
| [Ko_2013_Shanghai](https://doi.org/10.1186/1471-230X-13-18) | 55 | 58.0 | Older adults | 5.0 | Unspecified | ECG | Table 1 (Healthy control) | Shuguang Hospital Shanghai HC free of liver/mental disease; 5-min 256 Hz resting ECG; spectral powers in ln(ms2/Hz). |
| [Aimaier_2022_Shanghai](https://doi.org/10.3390/brainsci12050671) | 47 | 49.79 | 18-75 | 5.0 | Supine | ECG | Table 1 & Table 3 (Wakefulness stage) | Zhongshan Hospital Fudan Univ non-epilepsy HC free of CVD/psychiatric/systemic disease; average of three 5-min supine awake ECG epochs. Note: Table 3 reports LFnu=55.9 and HFnu=48.0 (sum=103.9 != 100) with no absolute LF/HF powers to verify the denominator; flagged nu_scale_standard=False (external review 2026-12-02). |
| [He_2020_Shenyang](https://doi.org/10.1155/2020/6503715) | 45 | 26.5 | 18-35 | 5.0 | Supine | ECG | Table 1 (5 min normal respiration) | China Medical University; 45 healthy volunteers aged 18-35 (midpoint 26.5); 200 Hz supine 5-min ECG; LF/HF SE typo (10.17) omitted. |
| [Liu_2023_Beijing](https://doi.org/10.3389/fnins.2023.1197598) | 41 | 23.063 | Young adults | 10.0 | Supine | ECG | Table 1 & Table 3 (Baseline) | PLA General Hospital / BSU healthy students; Lead II Biopac MP160 ECG + Kubios 2.2; 10-min supine baseline (sensitivity stratum). |
| [Li_2025_Huaihua](https://doi.org/10.3389/fnhum.2025.1676863) | 35 | 19.3 | 18-25 | 5.0 | Supine | ECG | Table 1 & Table 2 (Baseline) | Hunan University of Medicine; 10-min supine rest + 5-min ECG baseline; 3 washout-day baselines averaged with n=35 (no repeated counting). |
| [Wu_2022_Kaohsiung](https://doi.org/10.3390/jpm12060960) | 34 | 61.38 | >37 (older) | 5.0 | Seated | ECG | Table 1 (HC Group) | Kaohsiung Siaogang Hospital HC free of severe physical/mental illness; Lead II 2048 Hz 5-min ECG; LF/HF ms2/Hz PSD columns excluded from ms2. |
| [Chen_2023_HongKong](https://doi.org/10.1186/s12877-023-04585-8) | 33 | 59.27 | >=50 | 5.0 | Supine | ECG | Table 1 & Table 2 (Non-frail Lying) | Hong Kong non-frail community adults >=50y; 4/33 reported comorbidities; Polar H10 chest ECG + Kubios 3.5.0, 5-min lying (seated/standing saved separately for posture pairing). |
| [Chen_2026_Guangzhou](https://doi.org/10.1017/neu.2026.10064) | 30 | 24.47 | 18-44 | 10.0 | Supine | ECG | Table 1 & Table 2 (HC RS-HRV) | Han Chinese HC screened via SCID-5 & HAMD<8; 4100 Hz ECG + Kubios Premium; 10-min supine awake rest (sensitivity stratum). |
| [Geng_2022a_Tianjin](https://doi.org/10.1371/journal.pone.0277090) | 24 | 24.08 | Young adults | 5.0 | Seated | ECG | Table 1, Table 2 & Table 4 (Morning Baseline, n=24 analyzed) | Hebei Univ of Tech; 27 recruited, 3 excluded (abnormal ECG/respiration), n=24 analyzed (Table 4: 15+9=24); PC-80B 1024 Hz ECG 5-min morning baseline. Same lab/year as Geng_2022b (potential campus volunteer pool overlap noted). |
| [Zhong_2022_Chongqing](https://doi.org/10.3389/fphys.2022.950086) | 24 | 23.96 | Young males | 5.0 | Supine | ECG | Table 1 & Table 3 (Day 1 Normoxic) | Army Medical Univ healthy males at low altitude (400m normoxic day 1); Polar H10 + Kubios 3.3.1, 5-min supine rest. |
| [Goldbeck_2021_Shanghai](https://doi.org/10.1155/2021/6673190) | 18 | 28.81 | Adults | 7.0 | Supine | ECG | Table 1 & Table 7 (Chinese sample RS0) | Shanghai Univ of Sport Chinese subsample (n=18 valid HRV of 21 recruited); 7-min supine initial rest RS0 (sensitivity stratum). |
| [Geng_2022b_Tianjin](https://doi.org/10.1371/journal.pone.0263833) | 14 | 23.42 | College students | 5.0 | Seated | ECG | Table 2 (taVNS Baseline) | Hebei Univ of Tech Study 1 (distinct experimental protocol from PMC9632923, though same lab/year campus volunteer pool); 10-min rest + 5-min block seated ECG. |
| [Yijing_2015_Beijing](https://doi.org/10.1155/2015/687020) | 10 | 23.27 | 21-26 | 5.0 | Seated | ECG | Table 1 & Table 2 (Control IGI) | China Astronaut Research & Training Center control group (n=10 healthy males seated still); 3-lead 250 Hz ECG, 5-min window. |

## Table S2. Candidates excluded by protocol, reporting or plausibility rules

These three candidates met the basic eligibility criteria but were excluded under the rules in Section 2.1 of the manuscript. Their values are kept in the repository (`data/extracted/excluded_outside_bounds.csv`) and are re-included in the sensitivity analysis reported in Section 3.5.

| Candidate | Arm used | Analyzed N | SDNN, ms | RMSSD, ms | Rule |
| --- | --- | ---: | ---: | ---: | --- |
| [Kong_2026_Anhui](https://doi.org/10.1186/s12888-026-08000-5) | Healthy controls, seated 5 min, Spirit biofeedback system | 50 | 40.045 ± 8.640 | 7.071 ± 2.383 | Signal type not reported (modular device); RMSSD below 18 ms |
| [Zhang_2025_Beijing](https://doi.org/10.1097/MD.0000000000042346) | Pooled pre-exercise baseline of three arms, supine, Polar V800 heart-rate monitor | 35 | 103.51 ± 124.75 | 124.95 ± 161.90 | SDNN and RMSSD above 80 and 75 ms in all three arms |
| [Wang_2015_Ganzhou](https://doi.org/10.1155/2015/268471) | Healthy students before GUASHA, seated, metronome-paced breathing | 10 | 152.82 ± 90.37 | 149.37 ± 90.59 | Fixed-rate paced breathing (0.25 Hz); SDNN and RMSSD above the bounds |

Values are mean ± SD. For Zhang (2025) the three arms (n = 10, 13 and 12) were combined with the same formula used for the included cohorts; the text of that report states 34 analyzed participants.
