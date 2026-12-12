"""Step 4: Statistical synthesis, DerSimonian-Laird random-effects meta-analysis,
subgroup & sensitivity analyses, age meta-regression, publication-bias assessment
(Egger regression and exploratory Kendall tau), Nunan (2010) comparison,
and age-stratified screening reference bands.

Outputs (data/processed/):
- pooled_norms_overall.csv         (Strict 5-min & All short-term 5-10 min)
- pooled_norms_by_age.csv          (Young <30, Middle 30-49, Older >=50)
- pooled_norms_by_posture.csv      (Supine vs Seated)
- sensitivity_analyses.csv         (Strict 5-min ECG-only, Mean±SD-only, Leave-largest-out)
- sensitivity_plausibility_reinclusion.csv (strict 5-min pool plus the candidates excluded outside
                                     the plausibility bounds, one at a time and all together)
- sensitivity_leave_one_out.csv     (each strict 5-min cohort removed in turn; cohorts with n < 500;
                                     pool without both Tianjin reports)
- age_meta_regression.csv          (Weighted regression of HRV vs mean age)
- publication_bias.csv             (Egger intercept test and exploratory Kendall tau)
- comparison_vs_nunan2010.csv      (Chinese pooled norms vs Nunan et al. 2010)
- screening_reference_bands.csv    (Age-stratified population reference bands for anomaly screening)
"""

from __future__ import annotations

import math
from pathlib import Path
import numpy as np
import pandas as pd
from scipy import stats
from scipy.stats import t as t_dist

ROOT = Path(__file__).resolve().parents[1]
EXT_DIR = ROOT / "data" / "extracted"
PROC_DIR = ROOT / "data" / "processed"
PROC_DIR.mkdir(parents=True, exist_ok=True)

METRICS = [
    ("RR_mean", "ms"),
    ("HR", "bpm"),
    ("SDNN", "ms"),
    ("RMSSD", "ms"),
    ("pNN50", "%"),
    ("TP", "ms2"),
    ("LF", "ms2"),
    ("HF", "ms2"),
    ("LF_nu", "nu"),
    ("HF_nu", "nu"),
    ("LF_HF", "ratio"),
]


def dersimonian_laird(means: np.ndarray, sds: np.ndarray, ns: np.ndarray) -> dict:
    """DerSimonian-Laird random-effects meta-analysis of single-group means.

    Reports both conventional Wald (normal) 95% CI and Knapp-Hartung / HKSJ
    adjusted 95% CI (with standard truncation q_adj = max(1, Q_RE / (k-1)))
    plus 95% prediction interval.
    """
    k = len(means)
    if k == 0:
        return {}
    if k == 1:
        se = sds[0] / math.sqrt(ns[0])
        return {
            "re_mean": float(means[0]),
            "re_se": float(se),
            "re_ci_low": float(means[0] - 1.96 * se),
            "re_ci_high": float(means[0] + 1.96 * se),
            "hksj_ci_low": np.nan,
            "hksj_ci_high": np.nan,
            "re_pi_low": np.nan,
            "re_pi_high": np.nan,
            "tau2": 0.0,
            "I2_pct": 0.0,
            "Q_stat": 0.0,
            "Q_p": 1.0,
        }

    vi = (sds ** 2) / ns
    vi = np.maximum(vi, 1e-9)
    wi_fe = 1.0 / vi
    mu_fe = np.sum(wi_fe * means) / np.sum(wi_fe)
    Q = float(np.sum(wi_fe * ((means - mu_fe) ** 2)))
    df = k - 1
    C = float(np.sum(wi_fe) - np.sum(wi_fe ** 2) / np.sum(wi_fe))
    tau2 = max(0.0, (Q - df) / C) if C > 0 else 0.0
    I2 = max(0.0, 100.0 * (Q - df) / Q) if Q > 0 else 0.0
    Q_p = float(1.0 - stats.chi2.cdf(Q, df))

    wi_re = 1.0 / (vi + tau2)
    sum_w = float(np.sum(wi_re))
    mu_re = float(np.sum(wi_re * means) / sum_w)
    se_re = math.sqrt(1.0 / sum_w)
    ci_low = mu_re - 1.96 * se_re
    ci_high = mu_re + 1.96 * se_re

    # Knapp-Hartung / HKSJ (2003) adjustment with standard truncation at 1.0
    q_re = float(np.sum(wi_re * ((means - mu_re) ** 2))) / df
    se_hksj = math.sqrt(max(1.0, q_re) / sum_w)
    t_crit = float(t_dist.ppf(0.975, df=df))
    hksj_low = mu_re - t_crit * se_hksj
    hksj_high = mu_re + t_crit * se_hksj

    if k >= 3:
        t_crit_pi = float(t_dist.ppf(0.975, df=k - 2))
        pi_half = t_crit_pi * math.sqrt(tau2 + se_re ** 2)
        pi_low = mu_re - pi_half
        pi_high = mu_re + pi_half
    else:
        pi_low, pi_high = np.nan, np.nan

    return {
        "re_mean": mu_re,
        "re_se": se_re,
        "re_ci_low": ci_low,
        "re_ci_high": ci_high,
        "hksj_ci_low": hksj_low,
        "hksj_ci_high": hksj_high,
        "re_pi_low": pi_low,
        "re_pi_high": pi_high,
        "tau2": tau2,
        "I2_pct": I2,
        "Q_stat": Q,
        "Q_p": Q_p,
    }


def summarize_subset(df: pd.DataFrame, subset_label: str, exclude_pmids: set[str] | None = None) -> list[dict]:
    if exclude_pmids:
        df = df[~df["pmcid"].isin(exclude_pmids)]
    rows = []
    for metric, unit in METRICS:
        m_col = f"{metric}_mean"
        s_col = f"{metric}_sd"
        sub = df[df[m_col].notna()].copy()
        k = len(sub)
        if k == 0:
            continue
        vals = sub[m_col].astype(float).to_numpy()
        ns = sub["n"].astype(float).to_numpy()

        # Nunan-style unweighted cross-study summary
        uw_mean = float(np.mean(vals))
        uw_sd = float(np.std(vals, ddof=1)) if k > 1 else np.nan
        uw_q1, uw_med, uw_q3 = [float(x) for x in np.percentile(vals, [25, 50, 75])]
        vmin, vmax = float(np.min(vals)), float(np.max(vals))
        nw_mean = float(np.sum(vals * ns) / np.sum(ns))

        # Random-effects meta-analysis on studies that also have SD
        sub_sd = sub[sub[s_col].notna()].copy()
        if len(sub_sd) > 0:
            re = dersimonian_laird(
                sub_sd[m_col].astype(float).to_numpy(),
                sub_sd[s_col].astype(float).to_numpy(),
                sub_sd["n"].astype(float).to_numpy(),
            )
            # Pooled within-study SD (sample-size weighted variance) + between-study tau2
            sds_arr = sub_sd[s_col].astype(float).to_numpy()
            ns_sd = sub_sd["n"].astype(float).to_numpy()
            pooled_within_var = float(np.sum((ns_sd - 1) * (sds_arr ** 2)) / max(np.sum(ns_sd - 1), 1.0))
            total_pop_sd = math.sqrt(pooled_within_var + re["tau2"])
        else:
            re = {
                "re_mean": np.nan, "re_se": np.nan, "re_ci_low": np.nan, "re_ci_high": np.nan,
                "hksj_ci_low": np.nan, "hksj_ci_high": np.nan,
                "re_pi_low": np.nan, "re_pi_high": np.nan, "tau2": np.nan, "I2_pct": np.nan,
                "Q_stat": np.nan, "Q_p": np.nan,
            }
            pooled_within_var = np.nan
            total_pop_sd = np.nan

        rows.append(
            {
                "subset": subset_label,
                "metric": metric,
                "unit": unit,
                "k_studies": k,
                "k_with_sd": len(sub_sd),
                "re_n": int(np.sum(ns_sd)) if len(sub_sd) > 0 else 0,
                "total_n": int(np.sum(ns)),
                "unweighted_mean": round(uw_mean, 2),
                "unweighted_sd": round(uw_sd, 2) if not np.isnan(uw_sd) else np.nan,
                "unweighted_median": round(uw_med, 2),
                "unweighted_q1": round(uw_q1, 2),
                "unweighted_q3": round(uw_q3, 2),
                "study_min": round(vmin, 2),
                "study_max": round(vmax, 2),
                "n_weighted_mean": round(nw_mean, 2),
                "re_pooled_mean": round(re["re_mean"], 2) if not np.isnan(re["re_mean"]) else np.nan,
                "re_ci_low": round(re["re_ci_low"], 2) if not np.isnan(re["re_ci_low"]) else np.nan,
                "re_ci_high": round(re["re_ci_high"], 2) if not np.isnan(re["re_ci_high"]) else np.nan,
                "hksj_ci_low": round(re["hksj_ci_low"], 2) if not np.isnan(re["hksj_ci_low"]) else np.nan,
                "hksj_ci_high": round(re["hksj_ci_high"], 2) if not np.isnan(re["hksj_ci_high"]) else np.nan,
                "re_pi_low": round(re["re_pi_low"], 2) if not np.isnan(re["re_pi_low"]) else np.nan,
                "re_pi_high": round(re["re_pi_high"], 2) if not np.isnan(re["re_pi_high"]) else np.nan,
                "I2_pct": round(re["I2_pct"], 1) if not np.isnan(re["I2_pct"]) else np.nan,
                "tau2": round(re["tau2"], 3) if not np.isnan(re["tau2"]) else np.nan,
                "within_study_sd": round(math.sqrt(pooled_within_var), 2) if not np.isnan(pooled_within_var) else np.nan,
                "total_pop_sd": round(total_pop_sd, 2) if not np.isnan(total_pop_sd) else np.nan,
            }
        )
    return rows


def run_age_meta_regression(df: pd.DataFrame) -> pd.DataFrame:
    """Weighted least-squares meta-regression of HRV metrics against study mean age (strict 5-min)."""
    rows = []
    strict = df[df["strict_5min"] == True].copy()
    for metric, unit in [("SDNN", "ms"), ("RMSSD", "ms"), ("pNN50", "%"), ("LF", "ms2"), ("HF", "ms2"), ("TP", "ms2"), ("LF_HF", "ratio")]:
        m_col = f"{metric}_mean"
        s_col = f"{metric}_sd"
        sub = strict[strict[m_col].notna() & strict[s_col].notna() & strict["age_mean"].notna()].copy()
        if len(sub) < 5:
            continue
        x = sub["age_mean"].astype(float).to_numpy()
        y = sub[m_col].astype(float).to_numpy()
        sd = sub[s_col].astype(float).to_numpy()
        n = sub["n"].astype(float).to_numpy()

        # Estimate tau2 first via DL for random-effects weights
        re = dersimonian_laird(y, sd, n)
        w = 1.0 / ((sd ** 2) / n + re["tau2"])

        # Weighted linear regression y = a + b * age
        W = np.sum(w)
        x_bar = np.sum(w * x) / W
        y_bar = np.sum(w * y) / W
        sxx = np.sum(w * ((x - x_bar) ** 2))
        sxy = np.sum(w * (x - x_bar) * (y - y_bar))
        slope = sxy / sxx
        intercept = y_bar - slope * x_bar
        y_hat = intercept + slope * x
        resid = y - y_hat
        df_reg = len(x) - 2
        mse_w = np.sum(w * (resid ** 2)) / df_reg
        se_slope = math.sqrt(mse_w / sxx)
        t_stat = slope / se_slope
        p_val = float(2 * (1 - stats.t.cdf(abs(t_stat), df=df_reg)))
        r2_w = 1.0 - float(np.sum(w * (resid ** 2)) / np.sum(w * ((y - y_bar) ** 2)))

        # Also Spearman rank correlation (robust to outliers)
        rho, p_rho = stats.spearmanr(x, y)

        rows.append(
            {
                "metric": metric,
                "unit": unit,
                "k_studies": len(sub),
                "total_n": int(np.sum(n)),
                "intercept": round(float(intercept), 3),
                "slope_per_year": round(float(slope), 4),
                "slope_per_decade": round(float(slope * 10.0), 3),
                "se_slope_per_year": round(float(se_slope), 4),
                "p_value_wls": round(p_val, 5),
                "weighted_R2": round(r2_w, 3),
                "spearman_rho": round(float(rho), 3),
                "spearman_p": round(float(p_rho), 5),
            }
        )
    return pd.DataFrame(rows)


def egger_regression_test(means: np.ndarray, sds: np.ndarray, ns: np.ndarray) -> dict:
    """Egger intercept test and exploratory rank correlation for cohort means.

    Egger: standard normal deviate SND_i = mean_i / SE_i regressed (OLS) on
    precision_i = 1/SE_i; a non-zero intercept indicates small-study effects.
    Two p-values are reported for the intercept: the conventional OLS p and a
    HC3 heteroscedasticity-robust p. Under random-effects heterogeneity
    the variance of the standardized response is approximately
    1 + tau2/SE_i², which increases with precision. HC3 is used for the
    reporting flag and OLS is reported for comparison.

    Kendall tau correlates unstandardized study means with their estimated
    sampling variances (SE²). The legacy begg_* output keys are kept for
    compatibility. The classic Begg–Mazumdar test uses centered, standardized
    effects instead.
    """
    se = sds / np.sqrt(ns)
    se = np.maximum(se, 1e-9)
    snd = means / se
    prec = 1.0 / se
    k = len(se)

    X = np.column_stack([np.ones(k), prec])
    XtX_inv = np.linalg.pinv(X.T @ X)
    beta = XtX_inv @ (X.T @ snd)
    resid = snd - X @ beta
    dof = k - 2
    s2 = float(resid @ resid) / dof
    cov_ols = s2 * XtX_inv
    se_b0_ols = math.sqrt(float(cov_ols[0, 0]))
    t_ols = float(beta[0]) / se_b0_ols
    p_ols = float(2.0 * (1.0 - stats.t.cdf(abs(t_ols), df=dof)))

    # HC3 heteroscedasticity-robust covariance for the intercept
    h = np.einsum("ij,jk,ik->i", X, XtX_inv, X)  # leverage h_ii
    omega = (resid ** 2) / ((1.0 - h) ** 2)
    meat = (X * omega[:, None]).T @ X
    cov_hc3 = XtX_inv @ meat @ XtX_inv
    se_b0_hc3 = math.sqrt(float(cov_hc3[0, 0]))
    t_hc3 = float(beta[0]) / se_b0_hc3
    p_hc3 = float(2.0 * (1.0 - stats.t.cdf(abs(t_hc3), df=dof)))

    tau, p_tau = stats.kendalltau(means, se ** 2)

    return {
        "egger_intercept": float(beta[0]),
        "egger_intercept_se_ols": se_b0_ols,
        "egger_t_ols": t_ols,
        "egger_p_ols": p_ols,
        "egger_intercept_se_hc3": se_b0_hc3,
        "egger_t_hc3": t_hc3,
        "egger_p_hc3": p_hc3,
        "egger_slope": float(beta[1]),
        "begg_tau": float(tau),
        "begg_p": float(p_tau),
    }


def run_publication_bias(df: pd.DataFrame) -> pd.DataFrame:
    """Funnel-plot asymmetry assessment on the strict 5-min pool.

    Primary layer uses all studies with mean + SD (Luo-Wan median conversions
    included; their SDs are Wan-equation approximations, so their SEs are
    approximate). Sensitivity layer repeats on original Mean±SD/SE studies only.
    Metrics with fewer than 5 studies are skipped (test degenerate); layers with
    k < 10 are flagged `exploratory_k_below_10` (metabias k.min / Cochrane
    Handbook threshold for interpreting asymmetry tests).
    """
    strict = df[df["strict_5min"] == True].copy()
    df_mean_only = strict.copy()
    for metric, _ in METRICS:
        mask = df_mean_only[f"{metric}_scale"].isin(["median_iqr_luowan", "median_iqr_width_wan"])
        df_mean_only.loc[mask, f"{metric}_mean"] = np.nan
        df_mean_only.loc[mask, f"{metric}_sd"] = np.nan

    rows = []
    for label, layer in [
        ("Strict_5min_All", strict),
        ("Strict_5min_OriginalMeanOnly_NoLuoWan", df_mean_only),
    ]:
        for metric, unit in [("SDNN", "ms"), ("RMSSD", "ms"), ("pNN50", "%"), ("TP", "ms2"), ("LF", "ms2"), ("HF", "ms2"), ("LF_HF", "ratio")]:
            m_col, s_col = f"{metric}_mean", f"{metric}_sd"
            sub = layer[layer[m_col].notna() & layer[s_col].notna()]
            k = len(sub)
            if k < 5:
                continue
            means = sub[m_col].astype(float).to_numpy()
            sds = sub[s_col].astype(float).to_numpy()
            ns = sub["n"].astype(float).to_numpy()
            res = egger_regression_test(means, sds, ns)
            # Verdict is explicitly Egger-based (HC3-robust p, preferred under
            # heterogeneity). Exploratory Kendall tau is reported separately.
            verdict = "egger_asymmetry_detected" if res["egger_p_hc3"] < 0.05 else "no_egger_asymmetry"
            power = "exploratory_k_below_10" if k < 10 else "k_at_least_10"
            rows.append(
                {
                    "subset": label,
                    "metric": metric,
                    "unit": unit,
                    "k_studies": k,
                    "total_n": int(ns.sum()),
                    **{kk: round(vv, 4) for kk, vv in res.items()},
                    "egger_verdict": verdict,
                    "power_note": power,
                }
            )
    return pd.DataFrame(rows)


def run_plausibility_reinclusion(df: pd.DataFrame) -> pd.DataFrame:
    """Sensitivity layer that re-includes the candidates excluded outside PLAUSIBILITY_BOUNDS.

    The main synthesis never sees these rows (they live in
    data/extracted/excluded_outside_bounds.csv). Each is added to the strict 5-min pool on its
    own and then all together, so readers can see what the exclusion rule is worth.
    """
    path = EXT_DIR / "excluded_outside_bounds.csv"
    if not path.exists():
        return pd.DataFrame()
    strict = df[df["strict_5min"] == True]
    excluded = pd.read_csv(path)
    rows = []
    for _, r in excluded.iterrows():
        one = excluded[excluded["pmcid"] == r["pmcid"]]
        rows.extend(
            summarize_subset(pd.concat([strict, one], ignore_index=True), f"Strict_5min_Plus_{r['study_id']}")
        )
    rows.extend(
        summarize_subset(
            pd.concat([strict, excluded], ignore_index=True), "Strict_5min_Plus_AllOutsideBounds"
        )
    )
    return pd.DataFrame(rows)


def run_leave_one_out(df: pd.DataFrame) -> pd.DataFrame:
    """Leave-one-cohort-out sensitivity on the strict 5-min pool, plus two related checks.

    Each cohort is removed in turn and the rest is re-pooled. Two further subsets are reported
    alongside: cohorts with fewer than 500 participants, and the pool without both Tianjin reports
    (Geng 2022a/b), whose campus volunteer pools may overlap.
    """
    strict = df[df["strict_5min"] == True]
    rows = []
    for sid in strict["study_id"]:
        rows.extend(
            summarize_subset(strict[strict["study_id"] != sid], f"Strict_5min_LeaveOneOut_{sid}")
        )
    rows.extend(summarize_subset(strict[strict["n"] < 500], "Strict_5min_SmallCohorts_n_lt_500"))
    rows.extend(
        summarize_subset(
            strict[~strict["study_id"].isin(["Geng_2022a_Tianjin", "Geng_2022b_Tianjin"])],
            "Strict_5min_Without_BothTianjin",
        )
    )
    return pd.DataFrame(rows)


def build_screening_bands(age_df: pd.DataFrame) -> pd.DataFrame:
    """Derive exploratory log-normal percentiles (P5, P10, P25, P50, P75, P90, P95)
    from random-effects pooled mean and total population SD (sqrt(within_var + tau2)).

    Log-normal parameterization avoids physiologically impossible negative lower bounds on right-skewed HRV metrics.
    For a log-normal variable with mean mu and sd sigma:
      s2 = ln(1 + (sigma / mu)^2),  m = ln(mu) - 0.5 * s2
      P_q = exp(m + z_q * sqrt(s2))
    """
    rows = []
    target_metrics = {"SDNN", "RMSSD", "pNN50", "LF", "HF", "TP", "LF_HF"}
    for _, r in age_df.iterrows():
        if r["metric"] not in target_metrics:
            continue
        mu = r["re_pooled_mean"]
        sig = r["total_pop_sd"]
        if pd.isna(mu) or pd.isna(sig) or mu <= 0 or sig <= 0:
            continue
        s2 = math.log(1.0 + (sig / mu) ** 2)
        s = math.sqrt(s2)
        m = math.log(mu) - 0.5 * s2
        qs = {
            "P5": math.exp(m + stats.norm.ppf(0.05) * s),
            "P10": math.exp(m + stats.norm.ppf(0.10) * s),
            "P25": math.exp(m + stats.norm.ppf(0.25) * s),
            "P50_lognorm": math.exp(m),
            "P75": math.exp(m + stats.norm.ppf(0.75) * s),
            "P90": math.exp(m + stats.norm.ppf(0.90) * s),
            "P95": math.exp(m + stats.norm.ppf(0.95) * s),
        }
        rows.append(
            {
                "age_stratum": r["subset"],
                "metric": r["metric"],
                "unit": r["unit"],
                "k_studies": int(r["k_with_sd"]),
                "total_n": int(r["re_n"]),
                "re_pooled_mean": r["re_pooled_mean"],
                "total_pop_sd": r["total_pop_sd"],
                **{k: round(v, 2) for k, v in qs.items()},
                "band_type": "model_estimated_exploratory_percentiles",
            }
        )
    return pd.DataFrame(rows)


def main() -> None:
    df = pd.read_csv(EXT_DIR / "china_hrv_studies.csv")
    nunan = pd.read_csv(EXT_DIR / "nunan_2010_reference.csv")

    strict_5 = df[df["strict_5min"] == True]

    # 1. Overall norms
    overall_rows = summarize_subset(strict_5, "China_Strict_5min") + summarize_subset(df, "China_All_ShortTerm_5to10min")
    overall_df = pd.DataFrame(overall_rows)
    overall_df.to_csv(PROC_DIR / "pooled_norms_overall.csv", index=False, encoding="utf-8-sig")

    # 2. Age-stratified norms (strict 5-min, grouped by cohort mean age — ecological strata)
    age_rows = []
    for grp in ["Young (<30)", "Middle (30-49)", "Older (>=50)"]:
        age_rows.extend(summarize_subset(strict_5[strict_5["age_group"] == grp], grp))
    age_df = pd.DataFrame(age_rows)
    age_df["stratification_note"] = "Grouped by cohort MEAN age (ecological strata, not individual age cutoffs)"
    age_df.to_csv(PROC_DIR / "pooled_norms_by_age.csv", index=False, encoding="utf-8-sig")

    # 3. Posture-stratified norms (strict 5-min)
    posture_rows = []
    for pos in ["Supine", "Seated"]:
        posture_rows.extend(summarize_subset(strict_5[strict_5["posture"] == pos], pos))
    posture_df = pd.DataFrame(posture_rows)
    posture_df.to_csv(PROC_DIR / "pooled_norms_by_posture.csv", index=False, encoding="utf-8-sig")

    # 4. Sensitivity analyses
    sens_rows = []
    sens_rows.extend(summarize_subset(strict_5[strict_5["sensor"] == "ECG"], "Strict_5min_ECG_only"))
    # Original Mean±SD / Mean±SE only (no Luo-Wan median conversion)
    # Filter per metric inside summarize by creating masked copy
    df_mean_only = strict_5.copy()
    for metric, _ in METRICS:
        mask = df_mean_only[f"{metric}_scale"].isin(["median_iqr_luowan", "median_iqr_width_wan"])
        df_mean_only.loc[mask, f"{metric}_mean"] = np.nan
        df_mean_only.loc[mask, f"{metric}_sd"] = np.nan
    sens_rows.extend(summarize_subset(df_mean_only, "Strict_5min_OriginalMeanOnly_NoLuoWan"))
    sens_rows.extend(
        summarize_subset(
            strict_5[~strict_5["study_id"].isin(["Wang_2026_Anqing", "Feng_2014_Wuhan"])],
            "Strict_5min_LeaveTwoLargestOut",
        )
    )
    sens_rows.extend(
        summarize_subset(
            strict_5[strict_5["nu_scale_standard"] == True],
            "Strict_5min_StandardNuScale",
        )
    )
    sens_df = pd.DataFrame(sens_rows)
    sens_df.to_csv(PROC_DIR / "sensitivity_analyses.csv", index=False, encoding="utf-8-sig")

    # 4b. Re-inclusion of the candidates excluded outside the plausibility bounds (separate file;
    #     the main pools above are untouched)
    reincl_df = run_plausibility_reinclusion(df)
    reincl_df.to_csv(PROC_DIR / "sensitivity_plausibility_reinclusion.csv", index=False, encoding="utf-8-sig")

    # 4c. Leave-one-cohort-out, the small-cohort subset and the Tianjin overlap check
    loo_df = run_leave_one_out(df)
    loo_df.to_csv(PROC_DIR / "sensitivity_leave_one_out.csv", index=False, encoding="utf-8-sig")

    # 5. Age meta-regression
    reg_df = run_age_meta_regression(df)
    reg_df.to_csv(PROC_DIR / "age_meta_regression.csv", index=False, encoding="utf-8-sig")

    # 5b. Funnel asymmetry and exploratory Kendall rank correlation
    pb_df = run_publication_bias(df)
    pb_df.to_csv(PROC_DIR / "publication_bias.csv", index=False, encoding="utf-8-sig")

    # 6. Comparison vs Nunan 2010
    cn_5 = overall_df[overall_df["subset"] == "China_Strict_5min"].set_index("metric")
    cn_young = age_df[age_df["subset"] == "Young (<30)"].set_index("metric")
    cn_older = age_df[age_df["subset"] == "Older (>=50)"].set_index("metric")

    comp_rows = []
    for _, nr in nunan.iterrows():
        m = nr["metric"]
        if m not in cn_5.index or m in {"LF_nu", "HF_nu"}:
            continue
        cr = cn_5.loc[m]
        n_mu = float(nr["nunan_mean"])
        delta_uw = cr["unweighted_mean"] - n_mu
        pct_uw = 100.0 * delta_uw / n_mu
        delta_re = cr["re_pooled_mean"] - n_mu if not pd.isna(cr["re_pooled_mean"]) else np.nan
        pct_re = 100.0 * delta_re / n_mu if not pd.isna(delta_re) else np.nan
        delta_nw = cr["n_weighted_mean"] - n_mu
        pct_nw = 100.0 * delta_nw / n_mu

        y_re = cn_young.loc[m, "re_pooled_mean"] if m in cn_young.index else np.nan
        o_re = cn_older.loc[m, "re_pooled_mean"] if m in cn_older.index else np.nan

        comp_rows.append(
            {
                "metric": m,
                "unit": nr["unit"],
                "nunan_k": int(nr["nunan_studies"]),
                "nunan_mean": n_mu,
                "nunan_sd": nr["nunan_sd"],
                "nunan_range": f"{nr['nunan_min']}-{nr['nunan_max']}",
                "china_5min_k": int(cr["k_studies"]),
                "china_5min_n": int(cr["total_n"]),
                "china_unweighted_mean": cr["unweighted_mean"],
                "china_unweighted_sd": cr["unweighted_sd"],
                "china_study_range": f"{cr['study_min']}-{cr['study_max']}",
                "china_re_mean": cr["re_pooled_mean"],
                "china_re_95ci": f"{cr['re_ci_low']}-{cr['re_ci_high']}",
                "china_hksj_95ci": f"{cr['hksj_ci_low']}-{cr['hksj_ci_high']}",
                "china_n_weighted_mean": cr["n_weighted_mean"],
                "delta_re_vs_nunan": round(delta_re, 2) if not pd.isna(delta_re) else np.nan,
                "pct_diff_re_vs_nunan": round(pct_re, 1) if not pd.isna(pct_re) else np.nan,
                "pct_diff_uw_vs_nunan": round(pct_uw, 1),
                "pct_diff_nweighted_vs_nunan": round(pct_nw, 1),
                "china_young_re_mean": y_re,
                "china_older_re_mean": o_re,
            }
        )
    comp_df = pd.DataFrame(comp_rows)
    comp_df.to_csv(PROC_DIR / "comparison_vs_nunan2010.csv", index=False, encoding="utf-8-sig")

    # 7. Reference bands: cohort-level age strata (labeled as study mean-age strata) + strict posture layer
    #    Column `stratification_basis` makes explicit that grouping is by cohort mean age (ecological), not individual age.
    bands_input = pd.concat(
        [overall_df[overall_df["subset"] == "China_Strict_5min"], age_df], ignore_index=True
    )
    bands_df = build_screening_bands(bands_input)
    bands_df["stratification_basis"] = "cohort_mean_age_ecological_fallacy_caveat"

    # Posture-stratified bands (strict 5-min supine vs seated) to avoid widening bands with posture variance
    posture_bands_input = posture_df.copy()
    posture_bands_df = build_screening_bands(posture_bands_input)
    posture_bands_df["stratification_basis"] = "cohort_posture_supine_or_seated_strict_5min"
    all_bands_df = pd.concat([bands_df, posture_bands_df], ignore_index=True)
    all_bands_df.to_csv(PROC_DIR / "screening_reference_bands.csv", index=False, encoding="utf-8-sig")

    # 8. Narrow-cohort young adult band (<30 y cohorts with narrow age range, e.g. college students)
    narrow = strict_5[(strict_5["narrow_young_adult"] == True)]
    narrow_df = pd.DataFrame(summarize_subset(narrow, "Young_NarrowCohort_CollegePrimarily"))
    narrow_df.to_csv(PROC_DIR / "pooled_norms_narrow_young.csv", index=False, encoding="utf-8-sig")

    # 9. Standard-nu-scale sensitivity: only studies whose normalized units pass the
    #    LFnu + HFnu ~ 100 verification (excludes Wang 2026 sum=83.55 and Aimaier 2022 sum=103.9)
    std_nu = pd.DataFrame(
        summarize_subset(strict_5[strict_5["nu_scale_standard"] == True], "Strict_5min_StandardNuScale")
    )
    std_nu.to_csv(PROC_DIR / "sensitivity_standard_nu_scale.csv", index=False, encoding="utf-8-sig")

    print("=== COMPARISON VS NUNAN 2010 (Strict 5-min Chinese Adults) ===")
    print(
        comp_df[
            [
                "metric", "nunan_mean", "china_unweighted_mean", "china_re_mean",
                "china_n_weighted_mean", "pct_diff_re_vs_nunan", "china_young_re_mean", "china_older_re_mean"
            ]
        ].to_string(index=False)
    )
    print("\n=== SENSITIVITY: cohorts excluded outside the plausibility bounds, re-included ===")
    print(
        reincl_df[reincl_df["metric"].isin(["SDNN", "RMSSD", "LF_HF", "LF_nu", "HF_nu"])][
            ["subset", "metric", "k_with_sd", "re_n", "re_pooled_mean", "hksj_ci_low", "hksj_ci_high", "I2_pct", "tau2"]
        ].to_string(index=False)
    )
    print("\n=== LEAVE-ONE-COHORT-OUT, SMALL COHORTS AND TIANJIN OVERLAP (strict 5-min) ===")
    loo_prefix = "Strict_5min_LeaveOneOut_"
    for metric in ("SDNN", "RMSSD", "LF_HF"):
        loo = loo_df[loo_df["subset"].str.startswith(loo_prefix) & (loo_df["metric"] == metric)]
        if loo.empty:
            continue
        lo_row = loo.loc[loo["re_pooled_mean"].idxmin()]
        hi_row = loo.loc[loo["re_pooled_mean"].idxmax()]
        print(
            f"{metric}: {lo_row['re_pooled_mean']:.2f} (without {lo_row['subset'][len(loo_prefix):]}) "
            f"to {hi_row['re_pooled_mean']:.2f} (without {hi_row['subset'][len(loo_prefix):]})"
        )
    for label in ("Strict_5min_SmallCohorts_n_lt_500", "Strict_5min_Without_BothTianjin"):
        sub = loo_df[(loo_df["subset"] == label) & loo_df["metric"].isin(["SDNN", "RMSSD", "LF_HF"])]
        print(sub[["subset", "metric", "k_with_sd", "re_n", "re_pooled_mean"]].to_string(index=False))

    print("\n=== AGE META-REGRESSION (Strict 5-min) ===")
    print(reg_df.to_string(index=False))
    print("\n=== FUNNEL ASYMMETRY (Egger intercept and exploratory Kendall tau, strict 5-min) ===")
    print(
        pb_df[
            ["subset", "metric", "k_studies", "egger_intercept", "egger_p_ols", "egger_p_hc3", "begg_tau", "begg_p", "egger_verdict", "power_note"]
        ].to_string(index=False)
    )
    print("\n=== POSTURE SUBGROUPS (SDNN, RMSSD, LF, HF, LF_HF) ===")
    print(
        posture_df[posture_df["metric"].isin(["SDNN", "RMSSD", "LF", "HF", "LF_HF"])][
            ["subset", "metric", "k_studies", "total_n", "re_pooled_mean", "re_ci_low", "re_ci_high"]
        ].to_string(index=False)
    )
    print("\n=== SCREENING BANDS (SDNN & RMSSD) ===")
    print(
        bands_df[bands_df["metric"].isin(["SDNN", "RMSSD", "LF_HF"])][
            ["age_stratum", "metric", "re_pooled_mean", "P5", "P10", "P25", "P50_lognorm", "P75", "P90"]
        ].to_string(index=False)
    )


if __name__ == "__main__":
    main()
