"""Step 2b: Build the per-article candidate decision log (162 rows) from mined_candidates.json.

Produces data/extracted/manual_verification_log.csv so every single candidate passing
automated XML filtering has an explicit PMCID-level decision and rationale for PRISMA 2020
transparency. The file name is kept for compatibility: the `decision_origin` column records
whether each row was manually confirmed (inclusion entries and hand-written exclusion notes)
or produced by a rule. This script does not read the papers; the manual notes were written
from the full texts and are transcribed here so the log can be rebuilt deterministically.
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
    # Protocol, reporting and plausibility rules (re-screened 2026-12-12). All three also have a
    # five-minute cohort mean outside PLAUSIBILITY_BOUNDS and are re-included in one sensitivity
    # layer; see build_excluded_outside_bounds() in 03_build_verified_dataset.py.
    "PMC13141333": ("unreported_signal_type_or_device", "Kong S 2026: report names a 'Spirit biofeedback system' but not the sensor type or signal principle (modular device); HC n=50 SDNN 40.045, RMSSD 7.071 ms (below 18 ms bound)"),
    "PMC4433678": ("fixed_rate_paced_breathing", "Wang X 2015: fixed-rate paced breathing (1 breath/4 s, 0.25 Hz) with an electric metronome; healthy n=10 SDNN 152.82, RMSSD 149.37 ms also outside bounds"),
    "PMC12074143": ("outside_physiological_bounds", "Zhang Y 2025: baseline SDNN 80.17/111.54/114.26 ms and RMSSD 95.79/135.28/138.07 ms in three arms (SD > mean in each), outside 20-80 / 18-75 ms bounds"),
    # Re-screened 2026-12-12 from the mined candidate tables and cached full texts; these replace the
    # generic default-branch notes that the 2026-12-05 review flagged.
    "PMC13453828": ("long_recording_30min_to_24h", "Du L 2026: 24-h ambulatory ECG monitoring (Methods 2.7); HC n=75, SDNN 141.91 ms"),
    "PMC5832772": ("long_recording_30min_to_24h", "Liu HY 2018: 24-hour ECG recordings (Methods); HC n=50, SDNN 157 ms"),
    "PMC12225205": ("regression_or_correlation_table_only", "Wei Y 2025: index definitions and fixed-effects statistics only; no cohort means or SDs"),
    "PMC11583904": ("task_stress_or_environmental_exposure_only", "Li J 2024: early vs late breathing-training periods; no resting baseline summary"),
    "PMC10032001": ("regression_or_correlation_table_only", "Yan SP 2023: regression coefficients, AUC values and coefficients of variation only"),
    "PMC9961384": ("no_original_cohort_summary", "Shan YC 2023: only reference values cited from another publication"),
    "PMC9823989": ("sleep_or_overnight_psg_only", "Li Y 2022: feature definitions for sleep-stage recognition; no resting cohort summary"),
    "PMC4541821": ("no_original_cohort_summary", "Pirbhulal 2015: biometric algorithm paper; per-subject averages only, no cohort summary"),
    "PMC4086245": ("log_transformed_only", "Zhang J 2013: log-transformed HRV and association estimates only; no linear cohort means"),
    "PMC2831973": ("task_stress_or_environmental_exposure_only", "Wu S 2010: air-pollution exposure panel (taxi drivers, repeated periods); no single resting baseline summary"),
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
    "PMC8306794": ("task_stress_or_environmental_exposure_only", "High-humidity 90% RH mine thermal-chamber protocol (n=8)"),
    "PMC7696627": ("task_stress_or_environmental_exposure_only", "Active simulated driving segments (Alert vs Fatigued)"),
    "PMC12899100": ("task_stress_or_environmental_exposure_only", "On-site high-altitude scaffolding construction task stress"),
    "PMC13503611": ("task_stress_or_environmental_exposure_only", "Product brand-recognition cognitive task (no resting baseline)"),
    "PMC13727664": ("task_stress_or_environmental_exposure_only", "Ambulatory agricultural work heat-exposure WBGT periods"),
    "PMC11021653": ("task_stress_or_environmental_exposure_only", "Height-fearful subjects during VR height exposure task"),
    "PMC12647116": ("task_stress_or_environmental_exposure_only", "Simulated A320 flight phases only (no resting baseline table)"),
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


def classify_candidate(c: dict) -> tuple[str, str, str, str]:
    """Return (decision, category, audit_note, decision_origin)."""
    pid = c["pmcid"]
    if pid in INCLUDED:
        return "include", "included_verified", "Passed all Nunan-aligned eligibility and verbatim table audits", "manual_confirmed"
    if pid in MANUAL_OVERRIDES:
        cat, det = MANUAL_OVERRIDES[pid]
        return "exclude", cat, det, "manual_confirmed"

    # Rule-based decisions. Each note states what the rule actually matched in the mined title and
    # tables; it is an inference from text patterns, not a reading of the full paper.
    title = c["title"].lower()
    tbls = " ".join(t["caption"] + " " + " ".join(" ".join(r) for r in t["rows"]) for t in c["hrv_tables"])
    tbl_low = tbls.lower()

    if re.search(r"(24-?h|24 hour|holter|sdann|overnight|polysomnograph|sleep stage)", tbl_low + " " + title):
        return "exclude", "long_recording_30min_to_24h", "Rule: 24-h, Holter, overnight or sleep terms in title or HRV tables", "rule_based"
    if re.search(r"(case report|patient|patients|cancer|stroke|infarction|diabetes|t2dm|hypertension|copd|cirrhosis|epilepsy|ckd|ulcerative colitis|tbi|cabg|spinal cord|neck pain|chronic pain|pots|syncope|insomnia|fracture|als\b|depression)", title) and not re.search(r"(healthy control|healthy volunteer|healthy subject|healthy individual|normal control|hc group)", tbl_low):
        return "exclude", "patients_obese_or_subclinical_only", "Rule: clinical population term in title and no healthy-control arm in HRV tables", "rule_based"
    if not re.search(r"(SDNN|RMSSD|rMSSD).{0,80}(\d+\.?\d*\s*[±\(\[])", tbls, re.I):
        return "exclude", "regression_or_correlation_table_only", "Rule: no SDNN or RMSSD value with a reported dispersion in HRV tables", "rule_based"
    if re.search(r"(log|ln)\s*\(?\s*(sdnn|rmssd)", tbl_low):
        return "exclude", "log_transformed_only", "Rule: log- or ln-transformed SDNN/RMSSD in HRV tables", "rule_based"
    if re.search(r"(driving|flight|vr|virtual reality|exercise|running|treadmill|fatigue|workload|thermal|gaming|video game|stress|task)", title):
        return "exclude", "task_stress_or_environmental_exposure_only", "Rule: task, exercise or exposure term in title", "rule_based"
    return "exclude", "protocol_or_population_ineligible", "Default exclusion: no inclusion entry, no manual note and no rule match; not individually reviewed", "rule_default"


def main() -> None:
    mined = json.loads((RAW_DIR / "mined_candidates.json").read_text(encoding="utf-8"))
    rows = []
    for c in mined:
        dec, cat, det, origin = classify_candidate(c)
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
                "decision_origin": origin,
            }
        )

    rows.sort(key=lambda r: (0 if r["decision"] == "include" else 1, r["category"], -(r["year"] or 0), r["pmcid"]))
    out = EXT_DIR / "manual_verification_log.csv"
    with out.open("w", newline="", encoding="utf-8-sig") as f:
        w = csv.DictWriter(
            f,
            fieldnames=[
                "pmcid", "pmid", "year", "first_author", "title",
                "decision", "category", "audit_note", "decision_origin",
            ],
        )
        w.writeheader()
        w.writerows(rows)

    print(f"Wrote {out}: total={len(rows)}, included={sum(1 for r in rows if r['decision']=='include')}")
    print("  decision_origin:", dict(Counter(r["decision_origin"] for r in rows)))
    for k, v in Counter(r["category"] for r in rows if r["decision"] == "exclude").most_common():
        print(f"  {k}: {v}")


if __name__ == "__main__":
    main()
