"""
Statistical Analytical Engine for Week 3 Hypothesis Testing.
Executes parametric, non-parametric, categorical, and assumption verification tests
using SciPy and Statsmodels, outputting structured statistical results.
"""

import os
import json
import numpy as np
import pandas as pd
from scipy import stats
from statsmodels.stats.multicomp import pairwise_tukeyhsd

def run_all_statistical_tests(filepath: str = "data/e_commerce_hypothesis_dataset.csv") -> dict:
    """
    Executes full statistical hypothesis testing workflow.
    
    Returns:
        dict: Hierarchical dictionary containing all numerical test metrics.
    """
    df = pd.read_csv(filepath)
    results = {}
    
    # ---------------------------------------------------------
    # 0. DIAGNOSTIC ASSUMPTION TESTS
    # ---------------------------------------------------------
    # Normality of Order Value (Full and per Group)
    std_ov = df[df["checkout_method"] == "Standard Checkout"]["order_value"]
    oneclick_ov = df[df["checkout_method"] == "1-Click Checkout"]["order_value"]
    
    # Shapiro-Wilk (on sample of 500 for computational stability and standard applicability)
    shapiro_std = stats.shapiro(std_ov.sample(500, random_state=42))
    shapiro_1click = stats.shapiro(oneclick_ov.sample(500, random_state=42))
    
    # D'Agostino-Pearson omnibus test on full samples
    dagostino_std = stats.normaltest(std_ov)
    dagostino_1click = stats.normaltest(oneclick_ov)
    
    # Homogeneity of Variance (Levene's Test)
    levene_ov = stats.levene(std_ov, oneclick_ov)
    
    # Normality & Homogeneity for ANOVA (Retention Score)
    retention_groups = [group["retention_score"].values for _, group in df.groupby("promotion_tier")]
    levene_retention = stats.levene(*retention_groups)
    
    # Session Duration Skewness check (Log-Normal vs Normal)
    std_dur = df[df["rec_engine"] == "Standard Recs"]["session_duration_min"]
    ai_dur = df[df["rec_engine"] == "AI-Personalized Recs"]["session_duration_min"]
    shapiro_dur_std = stats.shapiro(std_dur.sample(500, random_state=42))
    
    results["assumptions"] = {
        "order_value_shapiro_standard": {"stat": float(shapiro_std.statistic), "p_value": float(shapiro_std.pvalue)},
        "order_value_shapiro_1click": {"stat": float(shapiro_1click.statistic), "p_value": float(shapiro_1click.pvalue)},
        "order_value_dagostino_standard": {"stat": float(dagostino_std.statistic), "p_value": float(dagostino_std.pvalue)},
        "order_value_levene": {"stat": float(levene_ov.statistic), "p_value": float(levene_ov.pvalue)},
        "retention_levene": {"stat": float(levene_retention.statistic), "p_value": float(levene_retention.pvalue)},
        "session_duration_shapiro": {"stat": float(shapiro_dur_std.statistic), "p_value": float(shapiro_dur_std.pvalue)}
    }

    # ---------------------------------------------------------
    # 1. HYPOTHESIS 1: Parametric Two-Sample t-Test (Order Value)
    # ---------------------------------------------------------
    n1, n2 = len(std_ov), len(oneclick_ov)
    m1, m2 = float(std_ov.mean()), float(oneclick_ov.mean())
    s1, s2 = float(std_ov.std(ddof=1)), float(oneclick_ov.std(ddof=1))
    
    # Student's t-test (equal variance assumed)
    ttest_student = stats.ttest_ind(oneclick_ov, std_ov, equal_var=True)
    # Welch's t-test (unequal variance)
    ttest_welch = stats.ttest_ind(oneclick_ov, std_ov, equal_var=False)
    
    diff_mean = m2 - m1
    pooled_sd = np.sqrt(((n1 - 1) * s1**2 + (n2 - 1) * s2**2) / (n1 + n2 - 2))
    cohen_d = diff_mean / pooled_sd
    
    # 95% Confidence Interval for Mean Difference (Welch approximation)
    se_diff = np.sqrt(s1**2 / n1 + s2**2 / n2)
    # Welch-Satterthwaite degrees of freedom
    df_welch = (s1**2/n1 + s2**2/n2)**2 / ((s1**2/n1)**2/(n1-1) + (s2**2/n2)**2/(n2-1))
    t_crit = stats.t.ppf(0.975, df=df_welch)
    ci_lower = diff_mean - t_crit * se_diff
    ci_upper = diff_mean + t_crit * se_diff
    
    results["hypothesis_1"] = {
        "title": "Two-Sample Independent t-Test: Checkout Method vs. Order Value",
        "sample_size_standard": n1,
        "sample_size_1click": n2,
        "mean_standard": m1,
        "std_standard": s1,
        "mean_1click": m2,
        "std_1click": s2,
        "mean_difference": float(diff_mean),
        "ci_95_lower": float(ci_lower),
        "ci_95_upper": float(ci_upper),
        "t_stat_student": float(ttest_student.statistic),
        "p_value_student": float(ttest_student.pvalue),
        "t_stat_welch": float(ttest_welch.statistic),
        "p_value_welch": float(ttest_welch.pvalue),
        "degrees_of_freedom": float(df_welch),
        "cohens_d": float(cohen_d),
        "decision": "Reject Null Hypothesis (H0)" if ttest_welch.pvalue < 0.05 else "Fail to Reject H0"
    }

    # ---------------------------------------------------------
    # 2. HYPOTHESIS 2: One-Way ANOVA & Tukey HSD (Retention Score)
    # ---------------------------------------------------------
    tier_names = list(df["promotion_tier"].unique())
    group_data = [df[df["promotion_tier"] == tier]["retention_score"].values for tier in tier_names]
    
    anova_res = stats.f_oneway(*group_data)
    
    # Calculate SS_between, SS_within, SS_total, Eta-squared
    overall_mean = df["retention_score"].mean()
    ss_total = np.sum((df["retention_score"] - overall_mean)**2)
    ss_between = np.sum([len(g) * (g.mean() - overall_mean)**2 for g in group_data])
    ss_within = ss_total - ss_between
    eta_squared = ss_between / ss_total
    
    df_between = len(tier_names) - 1
    df_within = len(df) - len(tier_names)
    
    # Tukey HSD Post-Hoc Test
    tukey = pairwise_tukeyhsd(endog=df["retention_score"], groups=df["promotion_tier"], alpha=0.05)
    tukey_df = tukey.summary_frame()
    
    tukey_list = []
    for _, row in tukey_df.iterrows():
        tukey_list.append({
            "group1": str(row["group_c"]),
            "group2": str(row["group_t"]),
            "meandiff": float(row["meandiff"]),
            "p_adj": float(row["p-adj"]),
            "lower": float(row["lower"]),
            "upper": float(row["upper"]),
            "reject": bool(row["reject"])
        })
        
    tier_summary = {}
    for tier in tier_names:
        sub = df[df["promotion_tier"] == tier]["retention_score"]
        tier_summary[tier] = {
            "mean": float(sub.mean()),
            "std": float(sub.std()),
            "count": len(sub)
        }
        
    results["hypothesis_2"] = {
        "title": "One-Way ANOVA & Tukey HSD: Promotional Tiers vs. Retention Score",
        "f_stat": float(anova_res.statistic),
        "p_value": float(anova_res.pvalue),
        "df_between": df_between,
        "df_within": df_within,
        "ss_between": float(ss_between),
        "ss_within": float(ss_within),
        "ss_total": float(ss_total),
        "eta_squared": float(eta_squared),
        "tier_summary": tier_summary,
        "tukey_hsd": tukey_list,
        "decision": "Reject Null Hypothesis (H0)" if anova_res.pvalue < 0.05 else "Fail to Reject H0"
    }

    # ---------------------------------------------------------
    # 3. HYPOTHESIS 3: Chi-Square Test of Independence (Device vs Conversion)
    # ---------------------------------------------------------
    contingency_tab = pd.crosstab(df["device_type"], df["conversion_status"])
    chi2_stat, chi2_p, dof, expected_matrix = stats.chi2_contingency(contingency_tab)
    
    # Cramér's V
    n_obs = len(df)
    min_dim = min(contingency_tab.shape) - 1
    cramers_v = np.sqrt(chi2_stat / (n_obs * min_dim))
    
    # Standardized Pearson Residuals: (O - E) / sqrt(E)
    residuals = (contingency_tab.values - expected_matrix) / np.sqrt(expected_matrix)
    
    res_dict = {}
    for i, dev in enumerate(contingency_tab.index):
        res_dict[dev] = {}
        for j, status in enumerate(contingency_tab.columns):
            res_dict[dev][status] = {
                "observed": int(contingency_tab.iloc[i, j]),
                "expected": float(expected_matrix[i, j]),
                "std_residual": float(residuals[i, j])
            }
            
    # Calculate conversion rates per device
    conv_rates = {}
    for dev in contingency_tab.index:
        total = contingency_tab.loc[dev].sum()
        conv = contingency_tab.loc[dev, "Converted"]
        conv_rates[dev] = float(conv / total)
        
    results["hypothesis_3"] = {
        "title": "Chi-Square Test of Independence: Device Type vs. Conversion Status",
        "chi2_stat": float(chi2_stat),
        "p_value": float(chi2_p),
        "degrees_of_freedom": int(dof),
        "sample_size": n_obs,
        "cramers_v": float(cramers_v),
        "conversion_rates": conv_rates,
        "contingency_detail": res_dict,
        "decision": "Reject Null Hypothesis (H0)" if chi2_p < 0.05 else "Fail to Reject H0"
    }

    # ---------------------------------------------------------
    # 4. HYPOTHESIS 4: Mann-Whitney U Test (Session Duration)
    # ---------------------------------------------------------
    std_dur_vals = std_dur.values
    ai_dur_vals = ai_dur.values
    
    mwu_res = stats.mannwhitneyu(ai_dur_vals, std_dur_vals, alternative="two-sided")
    u_stat = float(mwu_res.statistic)
    p_val_mwu = float(mwu_res.pvalue)
    
    # Z-score approximation for Mann-Whitney U
    n_a = len(ai_dur_vals)
    n_b = len(std_dur_vals)
    m_u = (n_a * n_b) / 2.0
    sigma_u = np.sqrt((n_a * n_b * (n_a + n_b + 1)) / 12.0)
    z_score = (u_stat - m_u) / sigma_u
    
    # Rank-biserial correlation
    rank_biserial = 1.0 - (2.0 * u_stat) / (n_a * n_b)
    
    med_std = float(np.median(std_dur_vals))
    med_ai = float(np.median(ai_dur_vals))
    med_diff = med_ai - med_std
    
    # Bootstrapped 95% CI for Median Difference
    np.random.seed(42)
    boot_diffs = []
    for _ in range(1000):
        boot_ai = np.random.choice(ai_dur_vals, size=n_a, replace=True)
        boot_std = np.random.choice(std_dur_vals, size=n_b, replace=True)
        boot_diffs.append(np.median(boot_ai) - np.median(boot_std))
        
    ci_boot_lower = float(np.percentile(boot_diffs, 2.5))
    ci_boot_upper = float(np.percentile(boot_diffs, 97.5))
    
    results["hypothesis_4"] = {
        "title": "Mann-Whitney U Test: Recommendation Engine vs. Session Duration",
        "sample_size_std_rec": n_b,
        "sample_size_ai_rec": n_a,
        "median_std_rec": med_std,
        "median_ai_rec": med_ai,
        "median_difference": med_diff,
        "bootstrapped_ci_95_lower": ci_boot_lower,
        "bootstrapped_ci_95_upper": ci_boot_upper,
        "u_stat": u_stat,
        "z_score": float(z_score),
        "p_value": p_val_mwu,
        "rank_biserial_correlation": float(rank_biserial),
        "decision": "Reject Null Hypothesis (H0)" if p_val_mwu < 0.05 else "Fail to Reject H0"
    }

    return results

def save_results(results: dict, filepath: str = "output/statistical_results.json"):
    """Saves analytical dictionary to JSON."""
    os.makedirs(os.path.dirname(filepath), exist_ok=True)
    with open(filepath, "w") as f:
        json.dump(results, f, indent=4)
    print(f"Statistical testing complete. Results exported to '{filepath}'.")

if __name__ == "__main__":
    res = run_all_statistical_tests()
    save_results(res)
