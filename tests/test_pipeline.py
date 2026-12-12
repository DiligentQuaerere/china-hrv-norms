"""Automated verification test suite for China-HRV-Norms.

Verifies:
1. Provenance metadata & 162-row candidate decision log consistency, including the
   `decision_origin` split between manual notes and rule-based decisions (runs offline on fresh clones).
2. Verbatim JATS XML spot-checks for included studies, the candidates excluded outside the
   plausibility bounds, and Nunan (2010) Table 6 in PMC5624990
   (automatically skipped if local gitignored xml_cache/ is absent).
3. Physiological plausibility bounds (single source of truth: PLAUSIBILITY_BOUNDS in script 03) &
   standard LFnu + HFnu ≈ 100 scale check, plus consistency of the excluded-outside-bounds file.
4. PRISMA 2020 count conservation across auto + manual audit logs.
5. Mathematical accuracy of Cochrane pooling, Luo-Wan estimators, DL & HKSJ random-effects CI,
   and the Egger (1997) funnel-asymmetry regression.
6. Exact byte-level sync between processed CSVs and auto-rendered tables in README.md & README_zh.md.
7. CITATION.cff required CFF 1.2.0 fields & figure completeness.
8. Leave-one-cohort-out coverage, and agreement of the n < 500 subset with the leave-two-largest-out layer.
"""

from __future__ import annotations

import importlib.util
import json
import math
import re
import sys
import unittest
from pathlib import Path
from lxml import etree
import numpy as np
import pandas as pd
from scipy import stats

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "scripts"))


def load_module(name: str, path: Path):
    spec = importlib.util.spec_from_file_location(name, path)
    mod = importlib.util.module_from_spec(spec)
    assert spec and spec.loader
    spec.loader.exec_module(mod)
    return mod


build_mod = load_module("build_mod", ROOT / "scripts" / "03_build_verified_dataset.py")
ana_mod = load_module("ana_mod", ROOT / "scripts" / "04_analyze_norms.py")
render_mod = load_module("render_mod", ROOT / "scripts" / "06_render_readme_tables.py")


class TestChinaHRVNorms(unittest.TestCase):
    @classmethod
    def setUpClass(cls) -> None:
        cls.studies = pd.read_csv(ROOT / "data" / "extracted" / "china_hrv_studies.csv")
        cls.manual_log = pd.read_csv(ROOT / "data" / "extracted" / "manual_verification_log.csv")
        cls.nunan = pd.read_csv(ROOT / "data" / "extracted" / "nunan_2010_reference.csv")
        cls.prisma = json.loads((ROOT / "data" / "extracted" / "prisma_counts.json").read_text(encoding="utf-8"))
        cls.overall = pd.read_csv(ROOT / "data" / "processed" / "pooled_norms_overall.csv")
        cls.comp = pd.read_csv(ROOT / "data" / "processed" / "comparison_vs_nunan2010.csv")
        cls.bands = pd.read_csv(ROOT / "data" / "processed" / "screening_reference_bands.csv")
        cls.pubbias = pd.read_csv(ROOT / "data" / "processed" / "publication_bias.csv")
        cls.excluded_bounds = pd.read_csv(ROOT / "data" / "extracted" / "excluded_outside_bounds.csv")

    def test_provenance_metadata_and_manual_log(self) -> None:
        self.assertGreaterEqual(len(self.studies), 20)
        self.assertEqual(self.studies["pmcid"].nunique(), len(self.studies), "Duplicate PMCIDs found")
        for _, row in self.studies.iterrows():
            self.assertTrue(str(row["pmcid"]).startswith("PMC"))
            self.assertTrue(2010 <= int(row["year"]) <= 2026)
            self.assertTrue(len(str(row["table_ref"]).strip()) > 3)

        # Manual audit log must cover every automated candidate and match included PMCIDs 1:1
        self.assertEqual(len(self.manual_log), self.prisma["manual_table_verification_assessed"])
        inc_pmcids = set(self.manual_log.loc[self.manual_log["decision"] == "include", "pmcid"])
        self.assertEqual(inc_pmcids, set(self.studies["pmcid"]))

        # Every decision states where it came from; the log is not "162 manual reviews"
        self.assertIn("decision_origin", self.manual_log.columns)
        origins = self.manual_log["decision_origin"].value_counts().to_dict()
        self.assertEqual(origins, self.prisma["manual_log_decision_origin"])
        self.assertTrue(set(origins) <= {"manual_confirmed", "rule_based", "rule_default"})
        self.assertTrue(
            (self.manual_log.loc[self.manual_log["decision"] == "include", "decision_origin"] == "manual_confirmed").all()
        )
        # Rule-based notes must say so: they are pattern inferences, not readings of the paper
        is_rule = self.manual_log["decision_origin"] != "manual_confirmed"
        self.assertTrue(
            self.manual_log.loc[is_rule, "audit_note"].str.startswith(("Rule:", "Default exclusion")).all()
        )
        self.assertEqual(origins.get("rule_default", 0), 0, "A default exclusion was not individually reviewed; write a manual note for it")

    def test_verbatim_xml_spot_audit(self) -> None:
        """Verify extracted values & Nunan 2010 Table 6 verbatim against cached JATS XMLs (skips on fresh clone)."""
        xml_dir = ROOT / "data" / "raw" / "xml_cache"
        if not xml_dir.exists() or not any(xml_dir.glob("PMC*.xml")):
            self.skipTest("Local gitignored data/raw/xml_cache/ not present; run scripts/02_fetch_and_mine_tables.py to enable XML verbatim audit.")

        # 1. Every included study XML exists in cache
        for pmcid in self.studies["pmcid"]:
            self.assertTrue((xml_dir / f"{pmcid}.xml").exists(), f"Missing XML cache for {pmcid}")

        # 2. Verbatim value spot checks across key studies
        def xml_text(pmcid: str) -> str:
            root = etree.fromstring((xml_dir / f"{pmcid}.xml").read_bytes())
            return " ".join("".join(root.xpath(".//table-wrap//text()")).split())

        wang_txt = xml_text("PMC13263787")
        for tok in ["3180", "49.22", "37.70", "63.83", "40.74", "38.33", "45.22"]:
            self.assertIn(tok, wang_txt, f"Wang 2026 token {tok} missing from XML tables")

        chang_txt = xml_text("PMC11207773")
        for tok in ["311", "41.95", "16.26", "31.41", "16.06"]:
            self.assertIn(tok, chang_txt, f"Chang 2024 token {tok} missing from XML tables")

        lan_txt = xml_text("PMC9740393")
        for tok in ["41.47", "58.43", "50.57", "45.22", "66.09", "33.91"]:
            self.assertIn(tok, lan_txt, f"Lan 2022 token {tok} missing from XML tables")

        # 2b. Candidates excluded outside the plausibility bounds (excluded_outside_bounds.csv)
        for pmcid, toks in {
            "PMC13141333": ["40.045", "8.640", "7.071", "2.383", "0.653", "0.347", "2.334"],
            "PMC12074143": [
                "80.17", "103.61", "111.54", "134.20", "114.26", "137.74",
                "95.79", "151.48", "135.28", "169.13", "138.07", "173.07",
            ],
            "PMC4433678": ["152.82", "90.37", "149.37", "90.59", "45.011"],
        }.items():
            self.assertTrue((xml_dir / f"{pmcid}.xml").exists(), f"Missing XML cache for {pmcid}")
            txt = xml_text(pmcid)
            for tok in toks:
                self.assertIn(tok, txt, f"{pmcid} token {tok} missing from XML tables")

        # 3. Verify Nunan (2010) Table 6 verbatim against Shaffer & Ginsberg (2017) PMC5624990
        nunan_xml = xml_dir / "PMC5624990.xml"
        if nunan_xml.exists():
            sg_txt = xml_text("PMC5624990")
            for tok in ["926", "50 (16)", "42 (15)", "519 (291)", "657 (777)", "2.8 (2.6)"]:
                self.assertIn(tok, sg_txt, f"Nunan 2010 Table 6 token {tok} missing from PMC5624990")

    def test_physiological_bounds_and_standard_nu_sum(self) -> None:
        # Single source of truth for the bounds; changing them is a protocol change
        bounds = build_mod.PLAUSIBILITY_BOUNDS
        self.assertEqual(bounds, {"SDNN": (20.0, 80.0), "RMSSD": (18.0, 75.0)})
        self.assertEqual(self.prisma["plausibility_bounds_ms"], {"SDNN": [20.0, 80.0], "RMSSD": [18.0, 75.0]})

        s5 = self.studies[self.studies["strict_5min"] == True]
        sdnn = s5["SDNN_mean"].dropna()
        rmssd = s5["RMSSD_mean"].dropna()
        sdnn_lo, sdnn_hi = bounds["SDNN"]
        rmssd_lo, rmssd_hi = bounds["RMSSD"]
        self.assertTrue(((sdnn >= sdnn_lo) & (sdnn <= sdnn_hi)).all(), f"Out-of-range 5-min SDNN: {sdnn.tolist()}")
        self.assertTrue(((rmssd >= rmssd_lo) & (rmssd <= rmssd_hi)).all(), f"Out-of-range 5-min RMSSD: {rmssd.tolist()}")

        lf = s5["LF_mean"].dropna()
        hf = s5["HF_mean"].dropna()
        self.assertTrue(((lf >= 80) & (lf <= 1500)).all(), f"Out-of-range LF ms2: {lf.tolist()}")
        self.assertTrue(((hf >= 80) & (hf <= 2000)).all(), f"Out-of-range HF ms2: {hf.tolist()}")

        lfhf = s5["LF_HF_mean"].dropna()
        self.assertTrue(((lfhf >= 0.4) & (lfhf <= 6.0)).all(), f"Out-of-range LF/HF: {lfhf.tolist()}")

        # Standard nu scale check: studies marked nu_scale_standard=True must satisfy LFnu + HFnu ≈ 100
        std_nu = s5[(s5["nu_scale_standard"] == True) & s5["LF_nu_mean"].notna() & s5["HF_nu_mean"].notna()]
        self.assertGreaterEqual(len(std_nu), 4)
        for _, r in std_nu.iterrows():
            nu_sum = float(r["LF_nu_mean"]) + float(r["HF_nu_mean"])
            self.assertTrue(
                95.0 <= nu_sum <= 105.0,
                f"{r['study_id']} marked nu_scale_standard=True but LFnu+HFnu={nu_sum:.2f}",
            )

    def test_excluded_outside_bounds_file(self) -> None:
        """Candidates kept out of the synthesis by the plausibility rule: each must violate a bound,
        be a manually confirmed exclusion in the decision log, and never appear in the main dataset."""
        excl = self.excluded_bounds
        self.assertEqual(len(excl), self.prisma["excluded_outside_bounds_reincluded_in_sensitivity"])
        self.assertEqual(set(excl["synthesis_role"]), {"excluded_outside_bounds_sensitivity_only"})
        log_excl = self.manual_log[self.manual_log["decision"] == "exclude"].set_index("pmcid")
        for _, r in excl.iterrows():
            self.assertTrue(build_mod.outside_bounds(r.to_dict()), f"{r['study_id']} respects the bounds")
            self.assertIn(r["pmcid"], log_excl.index)
            self.assertEqual(log_excl.loc[r["pmcid"], "decision_origin"], "manual_confirmed")
            self.assertNotIn(r["pmcid"], set(self.studies["pmcid"]))

        # The re-inclusion layer reports each candidate alone and all together
        reincl = pd.read_csv(ROOT / "data" / "processed" / "sensitivity_plausibility_reinclusion.csv")
        labels = set(reincl["subset"])
        self.assertIn("Strict_5min_Plus_AllOutsideBounds", labels)
        for sid in excl["study_id"]:
            self.assertIn(f"Strict_5min_Plus_{sid}", labels)

    def test_leave_one_out_output(self) -> None:
        """Leave-one-cohort-out must cover every strict 5-min cohort. The n < 500 subset is, with the
        present cohorts, the same set as the leave-two-largest-out layer, so the two must agree."""
        loo = pd.read_csv(ROOT / "data" / "processed" / "sensitivity_leave_one_out.csv")
        sens = pd.read_csv(ROOT / "data" / "processed" / "sensitivity_analyses.csv")
        strict_ids = set(self.studies.loc[self.studies["strict_5min"] == True, "study_id"])
        prefix = "Strict_5min_LeaveOneOut_"
        covered = {s[len(prefix):] for s in set(loo["subset"]) if s.startswith(prefix)}
        self.assertEqual(covered, strict_ids)
        for m in ("SDNN", "RMSSD"):
            got = loo[(loo["subset"] == "Strict_5min_SmallCohorts_n_lt_500") & (loo["metric"] == m)].iloc[0]
            ref = sens[(sens["subset"] == "Strict_5min_LeaveTwoLargestOut") & (sens["metric"] == m)].iloc[0]
            self.assertEqual(int(got["k_with_sd"]), int(ref["k_with_sd"]))
            self.assertAlmostEqual(float(got["re_pooled_mean"]), float(ref["re_pooled_mean"]), places=2)
        self.assertIn("Strict_5min_Without_BothTianjin", set(loo["subset"]))

    def test_prisma_conservation(self) -> None:
        p = self.prisma
        self.assertEqual(p["unique_records_screened"] - p["excluded_at_title_screen"], p["fulltext_xml_assessed"])
        self.assertEqual(p["fulltext_xml_assessed"] - p["excluded_at_auto_fulltext"], p["manual_table_verification_assessed"])
        self.assertEqual(p["manual_table_verification_assessed"] - p["excluded_at_manual_verification"], p["studies_included_total"])
        self.assertEqual(p["studies_included_total"], len(self.studies))
        self.assertEqual(p["participants_total"], int(self.studies["n"].sum()))
        self.assertEqual(sum(p["manual_exclusion_breakdown"].values()), p["excluded_at_manual_verification"])

    def test_cochrane_luo_wan_and_hksj_math(self) -> None:
        m, sd = build_mod.cochrane_combine([(20, 50.0, 10.0), (20, 50.0, 10.0)])
        self.assertAlmostEqual(m, 50.0, places=3)
        self.assertAlmostEqual(sd, math.sqrt((19 * 100 + 19 * 100) / 39), places=3)

        lm, lsd = build_mod.luo_wan_mean_sd(43.255, 50.0, 56.745, 1000)
        self.assertAlmostEqual(lm, 50.0, places=2)
        self.assertAlmostEqual(lsd, 10.0, places=1)

        # Zero heterogeneity -> tau2=0, I2=0, HKSJ CI >= DL Wald CI
        res0 = ana_mod.dersimonian_laird(
            np.array([40.0, 40.0, 40.0]),
            np.array([10.0, 12.0, 8.0]),
            np.array([50.0, 100.0, 80.0]),
        )
        self.assertAlmostEqual(res0["re_mean"], 40.0, places=6)
        self.assertEqual(res0["tau2"], 0.0)
        self.assertEqual(res0["I2_pct"], 0.0)
        self.assertGreaterEqual(res0["hksj_ci_high"] - res0["hksj_ci_low"], res0["re_ci_high"] - res0["re_ci_low"])

    def test_egger_math_and_publication_bias_outputs(self) -> None:
        """Egger OLS must recover a zero intercept for funnel-symmetric input; the exploratory Kendall tau must
        center on 0 under no bias (the SND-based form is a mechanical artifact); outputs must
        carry sane bounds, Egger-based verdicts, and k<10 exploratory power flags."""
        # 1. Egger math anchor: identical means with varying SE -> SND_i = 40 * precision_i
        #    exactly, so intercept = 0 (up to float error) and slope = 40.
        res = ana_mod.egger_regression_test(
            np.array([40.0, 40.0, 40.0, 40.0, 40.0, 40.0]),
            np.array([10.0, 12.0, 8.0, 11.0, 9.0, 13.0]),
            np.array([30.0, 60.0, 45.0, 80.0, 25.0, 55.0]),
        )
        self.assertAlmostEqual(res["egger_intercept"], 0.0, places=8)
        self.assertAlmostEqual(res["egger_slope"], 40.0, places=6)
        self.assertGreaterEqual(res["egger_p_ols"], 0.05)
        self.assertGreaterEqual(res["egger_p_hc3"], 0.05)

        # 2. Egger asymmetry anchor: inflating small-study means pushes |t| away from 0.
        means_asym = np.array([40.0, 40.0, 40.0, 40.0, 40.0, 40.0])
        sds_asym = np.array([10.0, 12.0, 8.0, 11.0, 20.0, 24.0])
        ns_asym = np.array([300.0, 300.0, 300.0, 300.0, 15.0, 12.0])
        means_asym[4:] += 12.0
        res_asym = ana_mod.egger_regression_test(means_asym, sds_asym, ns_asym)
        self.assertGreater(abs(res_asym["egger_t_hc3"]), abs(res["egger_t_hc3"]))

        # 3. HC3 robust SE must not shrink below the (anticonservative) OLS SE by much
        #    under small-study inflation.
        self.assertGreaterEqual(res_asym["egger_intercept_se_hc3"], 0.9 * res_asym["egger_intercept_se_ols"])

        # 4. Kendall regression guard (added after the 2026-12-02 review): under no bias
        #    (means independent of SE), tau(mean, SE²) must center on ~0, while the buggy
        #    form tau(SE², SND) — used before the review — collapses to ~-1 mechanically
        #    because SND = mean/SE shares its denominator with the variance. The buggy
        #    expectation is kept here on purpose so a regression of that form fails loudly.
        rng = np.random.RandomState(42)
        taus_correct, taus_buggy = [], []
        for _ in range(40):
            se_sim = rng.uniform(0.5, 5.0, size=15)
            mean_sim = rng.normal(40.0, 2.0, size=15)
            snd_sim = mean_sim / se_sim
            t_c, _ = stats.kendalltau(mean_sim, se_sim ** 2)
            t_b, _ = stats.kendalltau(se_sim ** 2, snd_sim)
            taus_correct.append(t_c)
            taus_buggy.append(t_b)
        self.assertLess(abs(float(np.mean(taus_correct))), 0.15, "the exploratory Kendall tau must be unbiased-centered under no bias")
        self.assertLess(float(np.mean(taus_buggy)), -0.9, "Documents the pre-review artifact; if this fails, the artifact form is no longer reproduced")

        # 4b. Implementation binding (2nd-review requirement): egger_regression_test itself
        # must compute the exploratory Kendall tau on (means, SE²) — NOT the artifacted (SE², SND) form.
        # Without this, re-introducing the SND form above would not fail the suite.
        means_bind = np.array([40.0, 44.0, 36.0, 42.0, 38.0, 46.0])
        sds_bind = np.array([9.0, 15.0, 7.0, 13.0, 10.0, 17.0])
        ns_bind = np.array([50.0, 120.0, 35.0, 90.0, 60.0, 150.0])
        res_bind = ana_mod.egger_regression_test(means_bind, sds_bind, ns_bind)
        tau_ref, _ = stats.kendalltau(means_bind, (sds_bind / np.sqrt(ns_bind)) ** 2)
        self.assertAlmostEqual(res_bind["begg_tau"], float(tau_ref), delta=1e-9)

        # 5. Output sanity for every reported layer/metric
        self.assertFalse(self.pubbias.empty)
        for _, r in self.pubbias.iterrows():
            self.assertGreaterEqual(int(r["k_studies"]), 5, "Metrics below k=5 must not be reported")
            self.assertTrue(0.0 <= float(r["egger_p_ols"]) <= 1.0)
            self.assertTrue(0.0 <= float(r["egger_p_hc3"]) <= 1.0)
            self.assertTrue(-1.0 <= float(r["begg_tau"]) <= 1.0)
            self.assertTrue(0.0 <= float(r["begg_p"]) <= 1.0)
            self.assertIn(r["egger_verdict"], {"no_egger_asymmetry", "egger_asymmetry_detected"})
            expected_verdict = (
                "egger_asymmetry_detected" if float(r["egger_p_hc3"]) < 0.05 else "no_egger_asymmetry"
            )
            self.assertEqual(
                r["egger_verdict"], expected_verdict, "Verdict must track the HC3 p threshold (α=0.05)"
            )
            expected_power = "exploratory_k_below_10" if int(r["k_studies"]) < 10 else "k_at_least_10"
            self.assertEqual(r["power_note"], expected_power, "Power flag must track the k<10 threshold")
        # Both layers must be present and cover SDNN & RMSSD (the headline metrics)
        for layer in {"Strict_5min_All", "Strict_5min_OriginalMeanOnly_NoLuoWan"}:
            self.assertIn(layer, set(self.pubbias["subset"]))
            self.assertTrue({"SDNN", "RMSSD"}.issubset(set(self.pubbias[self.pubbias["subset"] == layer]["metric"])))

    def test_screening_bands_monotonicity(self) -> None:
        for _, r in self.bands.iterrows():
            self.assertTrue(r["P5"] < r["P10"] < r["P25"] < r["P50_lognorm"] < r["P75"] < r["P90"] < r["P95"])
            self.assertGreater(r["P5"], 0.0, "Log-normal lower bound must stay strictly positive")

    def test_readme_tables_synced_with_processed_csvs(self) -> None:
        for fname, lang in [("README.md", "en"), ("README_zh.md", "zh")]:
            txt = (ROOT / fname).read_text(encoding="utf-8")
            for marker, expected in [
                ("COMPARISON_TABLE", render_mod.render_comparison_table(lang)),
                ("SENSITIVITY_TABLE", render_mod.render_sensitivity_table(lang)),
                ("PUBBIAS_TABLE", render_mod.render_pubbias_table(lang)),
                ("BANDS_TABLE", render_mod.render_bands_table(lang)),
            ]:
                m = re.search(rf"<!-- AUTO:{marker}:START -->\n(.*?)\n<!-- AUTO:{marker}:END -->", txt, re.S)
                self.assertIsNotNone(m, f"Missing AUTO:{marker} block in {fname}")
                self.assertEqual(
                    m.group(1).strip(),
                    expected.strip(),
                    f"{fname} AUTO:{marker} drifted from processed CSVs; re-run scripts/06_render_readme_tables.py",
                )

    def test_citation_cff_and_figures_valid(self) -> None:
        cff = (ROOT / "CITATION.cff").read_text(encoding="utf-8")
        for req in ["cff-version:", "title:", "authors:", "license:", "repository-code:"]:
            self.assertIn(req, cff, f"CITATION.cff missing required key {req}")

        self.assertEqual(len(self.nunan), 8)
        expected_figs = [
            "fig1_prisma_flow.png",
            "fig2_china_vs_nunan2010.png",
            "fig3_forest_sdnn_rmssd.png",
            "fig4_age_posture_trends.png",
            "fig5_screening_bands.png",
            "fig6_publication_bias_funnel.png",
        ]
        for fn in expected_figs:
            fp = ROOT / "figures" / fn
            self.assertTrue(fp.exists() and fp.stat().st_size > 20_000, f"Figure missing or too small: {fn}")


if __name__ == "__main__":
    unittest.main(verbosity=2)
