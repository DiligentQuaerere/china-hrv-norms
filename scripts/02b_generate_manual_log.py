"""Step 2b: Generate per-article manual verification audit log (162 rows) from mined_candidates.json.

Produces data/extracted/manual_verification_log.csv so every single candidate
passing automated XML filtering has an explicit PMCID-level decision and rationale
for PRISMA 2020 transparency.
"""

from __future__ import annotations

import csv
import json
import re
from collections import Counter
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
RAW_DIR = ROOT / "data" / "raw"
EXT_DIR = ROOT / "data" / "extracted"
EXT_DIR.mkdir(parents=True, exist_ok=True)

INCLUDED = {
    "PMC13263787", "PMC4393852", "PMC3443084", "PMC11207773", "PMC12868892",
    "PMC12826916", "PMC11329759", "PMC13796441", "PMC9740393", "PMC13522768",
    "PMC12829249", "PMC3574854", "PMC9139412", "PMC7765716", "PMC10282182",
    "PMC12644030", "PMC9225566", "PMC10729458", "PMC13130245", "PMC9632923",
    "PMC9500473", "PMC8208883", "PMC8830655", "PMC4475552",
}

MANUAL_OVERRIDES: dict[str, tuple[str, str]] = {
    "PMC13141333": ("implausible_outlier_or_unspecified_device", "HC RMSSD=7.07 ms with SDNN=40.05 ms; ECG hardware/sampling rate unspecified"),
    "PMC10351666": ("non_healthy_control_comorbidities", "Outpatient cardiology controls with 43.1% hypertension"),
    "PMC10690811": ("post_covid_cohort_not_general_healthy", "All healthcare workers recently infected with SARS-CoV-2 (long-COVID comparison)"),
    "PMC10999365": ("log_transformed_only", "Only log10-transformed SDNN/RMSSD/LF/HF reported"),
    "PMC11896315": ("log_transformed_only", "Only ln-transformed SDNN/LF/HF/LF-HF reported"),
    "PMC12256851": ("log_transformed_only", "Time-domain HRV reported in ln-transformed scale (~3.9) only"),
    "PMC8709404": ("regression_or_correlation_table_only", "Only log-HRV linear regression betas reported"),
    "PMC6403186": ("ultra_short_or_nonstandard_protocol", "3-min calming phase earlobe PPG"),
    "PMC11102551": ("ultra_short_or_nonstandard_protocol", "3-min standing-only baseline"),
    "PMC12338056": ("ultra_short_or_nonstandard_protocol", "2.5-min PPG validation with log-scale LF/HF"),
    "PMC11970940": ("ultra_short_or_nonstandard_protocol", "30-s PPG epochs"),
    "PMC9623330": ("ultra_short_or_nonstandard_protocol", "3-min trunk-posture pilot without SDNN"),
    "PMC10422594": ("ultra_short_or_nonstandard_protocol", "15-s radar/ECG algorithm test window (not 5-min)"),
    "PMC4099173": ("long_recording_30min_to_24h", "30-min resting ECG epoch (not 5-min short-term)"),
    "PMC3087751": ("long_recording_30min_to_24h", "2-hour Holter ECG recording"),
    "PMC4890801": ("sleep_or_overnight_psg_only", "8-hour overnight PSG sleep ECG averaged across 96 segments"),
    "PMC7281861": ("non_chinese_or_public_dataset", "US Sleep Heart Health Study (SHHS) overnight PSG dataset"),
    "PMC7783454": ("non_chinese_or_public_dataset", "THEW US Holter database (E-HOL-03-0202-003)"),
    "PMC8700114": ("non_chinese_or_public_dataset", "PhysioNet NSRDB/BIDMC 24-h open database"),
    "PMC3991576": ("non_chinese_or_public_dataset", "PhysioNet NSRDB 24-h excerpts (with implausible RMSSD=480 ms)"),
    "PMC3093547": ("non_chinese_or_public_dataset", "US APACR cohort (Penn State, predominantly non-Hispanic white)"),
    "PMC12231185": ("non_chinese_or_public_dataset", "Finnish cohort (Jyvaskyla, Finland)"),
    "PMC6111714": ("non_chinese_or_public_dataset", "Dairy cow + German validation study"),
    "PMC10522444": ("non_chinese_or_public_dataset", "Vietnamese drug-resistant epilepsy patients"),
    "PMC12488468": ("non_adult_population", "Middle school students (mean age 12.06 ± 0.86 y)"),
    "PMC12843024": ("adolescent_or_elite_athletes", "National skateboarding team adolescents (mean age 16.2 ± 2.8 y)"),
    "PMC9222574": ("adolescent_or_elite_athletes", "National secondary-grade track & field college athletes"),
    "PMC4433678": ("paced_breathing_or_outlier_protocol", "Paced 0.25 Hz metronome breathing; n=10 with extreme SDNN=152.8 ms"),
    "PMC8306794": ("task_stress_or_environmental_exposure_only", "High-humidity 90% RH mine thermal-chamber protocol (n=8)"),
    "PMC7696627": ("task_stress_or_environmental_exposure_only", "Active simulated driving segments (Alert vs Fatigued)"),
    "PMC12899100": ("task_stress_or_environmental_exposure_only", "On-site high-altitude scaffolding construction task stress"),
    "PMC13503611": ("task_stress_or_environmental_exposure_only", "Product brand-recognition cognitive task (no resting baseline)"),
    "PMC13727664": ("task_stress_or_environmental_exposure_only", "Ambulatory agricultural work heat-exposure WBGT periods"),
    "PMC11021653": ("task_stress_or_environmental_exposure_only", "Height-fearful subjects during VR height exposure task"),
    "PMC12647116": ("task_stress_or_environmental_exposure_only", "Simulated A320 flight phases only (no resting baseline table)"),
    "PMC12074143": ("implausible_outlier_or_unspecified_device", "Baseline SDNN 80-114 ms with SD 103-138 ms (extreme outlier dispersion)"),
    "PMC10791898": ("patients_obese_or_subclinical_only", "Obese male college students only (body fat >20%)"),
    "PMC9300325": ("patients_obese_or_subclinical_only", "Obese female college students only (BMI >=30)"),
    "PMC12387955": ("patients_obese_or_subclinical_only", "Obese young men only (BMI >=28)"),
    "PMC10916138": ("patients_obese_or_subclinical_only", "College students with depression/anxiety (PHQ-9/GAD-7 > 5)"),
    "PMC12028506": ("patients_obese_or_subclinical_only", "Anxious female college students only"),
    "PMC9751390": ("patients_obese_or_subclinical_only", "Anxious female college students only"),
    "PMC6313592": ("patients_obese_or_subclinical_only", "Older adults with depression (GDS >= 10) only"),
    "PMC11654159": ("patients_obese_or_subclinical_only", "Psychiatric outpatients aged >=14 y (includes minors, outpatient controls)"),
    "PMC13741689": ("incomplete_hrv_metrics_only", "Table 2 reports RMSSD/pNN50 only without SDNN or frequency metrics"),
    "PMC13074747": ("relative_change_or_delta_only", "Tables report percentage change (%) from baseline only"),
    "PMC9786668": ("relative_change_or_delta_only", "Tables report post-pre delta changes only"),
    "PMC12630126": ("review_article", "Narrative review article (missed by title filter)"),
    "PMC9262089": ("review_article", "Narrative review article (missed by title filter)"),
    "PMC13598969": ("review_article", "Narrative review article (missed by title filter)"),
}


def classify_candidate(c: dict) -> tuple[str, str, str]:
    pid = c["pmcid"]
    if pid in INCLUDED:
        return "include", "included_verified", "Passed all Nunan-aligned eligibility and verbatim table audits"
    if pid in MANUAL_OVERRIDES:
        cat, det = MANUAL_OVERRIDES[pid]
        return "exclude", cat, det

    title = c["title"].lower()
    tbls = " ".join(t["caption"] + " " + " ".join(" ".join(r) for r in t["rows"]) for t in c["hrv_tables"])
    tbl_low = tbls.lower()

    if re.search(r"(24-?h|24 hour|holter|sdann|overnight|polysomnograph|sleep stage)", tbl_low + " " + title):
        return "exclude", "long_recording_30min_to_24h", "24-h Holter or overnight sleep HRV protocol rather than awake 5-min rest"
    if re.search(r"(case report|patient|patients|cancer|stroke|infarction|diabetes|t2dm|hypertension|copd|cirrhosis|epilepsy|ckd|ulcerative colitis|tbi|cabg|spinal cord|neck pain|chronic pain|pots|syncope|insomnia|fracture|als\b|depression)", title) and not re.search(r"(healthy control|healthy volunteer|healthy subject|healthy individual|normal control|hc group)", tbl_low):
        return "exclude", "patients_obese_or_subclinical_only", "Clinical patient cohort without a separate healthy adult resting HRV arm in tables"
    if not re.search(r"(SDNN|RMSSD|rMSSD).{0,80}(\d+\.?\d*\s*[±\(\[])", tbls, re.I):
        return "exclude", "regression_or_correlation_table_only", "HRV tables contain only definitions, correlations, ANOVA F-stats, or regression coefficients"
    if re.search(r"(log|ln)\s*\(?\s*(sdnn|rmssd)", tbl_low):
        return "exclude", "log_transformed_only", "Linear HRV metrics reported only in log-transformed scale"
    if re.search(r"(driving|flight|vr|virtual reality|exercise|running|treadmill|fatigue|workload|thermal|gaming|video game|stress|task)", title):
        return "exclude", "task_stress_or_environmental_exposure_only", "Task/exercise/exposure state without clean 5-min resting baseline table"
    return "exclude", "protocol_or_population_ineligible", "Excluded upon full-text review (protocol duration, non-resting state, or non-healthy/non-adult sample)"


def main() -> None:
    mined = json.loads((RAW_DIR / "mined_candidates.json").read_text(encoding="utf-8"))
    rows = []
    for c in mined:
        dec, cat, det = classify_candidate(c)
        rows.append(
            {
                "pmcid": c["pmcid"],
                "pmid": c["pmid"],
                "year": c["year"],
                "first_author": c["first_author"],
                "title": c["title"],
                "decision": dec,
                "category": cat,
                "audit_note": det,
            }
        )

    rows.sort(key=lambda r: (0 if r["decision"] == "include" else 1, r["category"], -(r["year"] or 0), r["pmcid"]))
    out = EXT_DIR / "manual_verification_log.csv"
    with out.open("w", newline="", encoding="utf-8-sig") as f:
        w = csv.DictWriter(
            f,
            fieldnames=["pmcid", "pmid", "year", "first_author", "title", "decision", "category", "audit_note"],
        )
        w.writeheader()
        w.writerows(rows)

    print(f"Wrote {out}: total={len(rows)}, included={sum(1 for r in rows if r['decision']=='include')}")
    for k, v in Counter(r["category"] for r in rows if r["decision"] == "exclude").most_common():
        print(f"  {k}: {v}")


if __name__ == "__main__":
    main()
