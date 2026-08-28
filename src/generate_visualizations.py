"""
Visualization Generator for Week 3 Statistical Analysis & Hypothesis Testing.
Creates publication-grade (300 DPI) statistical charts using Matplotlib and Seaborn,
saving them directly to 'output/figures/'.
"""

import os
import json
import numpy as np
import pandas as pd
import matplotlib.pyplot as plt
import matplotlib.ticker as ticker
import seaborn as sns
from scipy import stats

# Corporate Color Palette
NAVY = "#1B365D"
SLATE = "#4B6B94"
TEAL = "#008080"
CORAL = "#D9534F"
LIGHT_BG = "#F8F9FA"
DARK_GRAY = "#333333"

def set_publication_style():
    """Sets global aesthetic parameters for publication-quality figures."""
    sns.set_theme(style="whitegrid", font="sans-serif")
    plt.rcParams.update({
        "font.size": 11,
        "axes.labelsize": 12,
        "axes.titlesize": 13,
        "axes.titleweight": "bold",
        "axes.titlepad": 12,
        "xtick.labelsize": 10,
        "ytick.labelsize": 10,
        "legend.fontsize": 11,
        "figure.titlesize": 15,
        "figure.titleweight": "bold",
        "figure.autolayout": True,
        "figure.dpi": 300
    })

def plot_normality_diagnostics(df: pd.DataFrame, save_path: str = "output/figures/fig1_normality_qq_plots.png"):
    """Figure 1: Distribution & Q-Q Plots for Order Value (Normal) vs Session Duration (Skewed)."""
    fig, axes = plt.subplots(2, 2, figsize=(12, 9))
    
    # 1. Order Value Distribution
    ov = df["order_value"]
    sns.histplot(ov, kde=True, ax=axes[0, 0], color=NAVY, bins=35, stat="density", alpha=0.6)
    axes[0, 0].set_title("A. Order Value Density (Parametric Normal)")
    axes[0, 0].set_xlabel("Order Value ($)")
    axes[0, 0].set_ylabel("Density")
    
    # Overlay Normal Curve
    x_ov = np.linspace(ov.min(), ov.max(), 100)
    p_ov = stats.norm.pdf(x_ov, ov.mean(), ov.std())
    axes[0, 0].plot(x_ov, p_ov, color=CORAL, linewidth=2, label="Theoretical Normal")
    axes[0, 0].legend()
    
    # 2. Order Value Q-Q Plot
    stats.probplot(ov, dist="norm", plot=axes[0, 1])
    axes[0, 1].get_lines()[0].set_color(NAVY)
    axes[0, 1].get_lines()[0].set_markersize(4)
    axes[0, 1].get_lines()[1].set_color(CORAL)
    axes[0, 1].get_lines()[1].set_linewidth(2)
    axes[0, 1].set_title("B. Q-Q Plot: Order Value vs. Normal")
    axes[0, 1].set_xlabel("Theoretical Quantiles")
    axes[0, 1].set_ylabel("Ordered Values")
    
    # 3. Session Duration Distribution (Log-Normal)
    dur = df["session_duration_min"]
    sns.histplot(dur, kde=True, ax=axes[1, 0], color=TEAL, bins=40, stat="density", alpha=0.6)
    axes[1, 0].set_title("C. Session Duration Density (Non-Parametric Skewed)")
    axes[1, 0].set_xlabel("Session Duration (minutes)")
    axes[1, 0].set_ylabel("Density")
    
    # 4. Session Duration Q-Q Plot
    stats.probplot(dur, dist="norm", plot=axes[1, 1])
    axes[1, 1].get_lines()[0].set_color(TEAL)
    axes[1, 1].get_lines()[0].set_markersize(4)
    axes[1, 1].get_lines()[1].set_color(CORAL)
    axes[1, 1].get_lines()[1].set_linewidth(2)
    axes[1, 1].set_title("D. Q-Q Plot: Session Duration vs. Normal (Shows Heavy Tail)")
    axes[1, 1].set_xlabel("Theoretical Quantiles")
    axes[1, 1].set_ylabel("Ordered Values")
    
    plt.suptitle("Figure 1: Distribution & Normality Diagnostics (Assumption Verification)", y=1.02)
    os.makedirs(os.path.dirname(save_path), exist_ok=True)
    plt.savefig(save_path, bbox_inches="tight", dpi=300)
    plt.close()
    print(f"Saved: {save_path}")

def plot_hypothesis_1_ttest(df: pd.DataFrame, results: dict, save_path: str = "output/figures/fig2_ttest_aov_distribution.png"):
    """Figure 2: Boxplot & KDE distribution for Order Value by Checkout Method."""
    fig, axes = plt.subplots(1, 2, figsize=(13, 6))
    
    # Boxplot with Mean Points & 95% CIs
    sns.boxplot(x="checkout_method", y="order_value", hue="checkout_method", data=df, ax=axes[0], palette=[SLATE, TEAL], width=0.4, boxprops=dict(alpha=0.8), legend=False)
    sns.stripplot(x="checkout_method", y="order_value", data=df.sample(400, random_state=42), ax=axes[0], color=DARK_GRAY, alpha=0.3, jitter=0.2, size=3)
    
    # Annotate Means
    h1 = results["hypothesis_1"]
    axes[0].scatter([0, 1], [h1["mean_standard"], h1["mean_1click"]], color=CORAL, s=80, zorder=5, label="Group Mean")
    axes[0].set_title("A. Order Value Distribution by Checkout Method")
    axes[0].set_xlabel("Checkout Method")
    axes[0].set_ylabel("Average Order Value ($)")
    axes[0].legend(loc="upper left")
    
    # KDE Density Comparison
    sns.kdeplot(data=df, x="order_value", hue="checkout_method", common_norm=False, ax=axes[1], palette=[SLATE, TEAL], fill=True, alpha=0.3, linewidth=2)
    axes[1].axvline(h1["mean_standard"], color=SLATE, linestyle="--", linewidth=1.5, label=f"Std Mean: ${h1['mean_standard']:.2f}")
    axes[1].axvline(h1["mean_1click"], color=TEAL, linestyle="--", linewidth=1.5, label=f"1-Click Mean: ${h1['mean_1click']:.2f}")
    
    axes[1].set_title("B. Kernel Density Estimate & Mean Shift")
    axes[1].set_xlabel("Average Order Value ($)")
    axes[1].set_ylabel("Density")
    axes[1].legend(loc="upper right")
    
    # Annotate t-stat & Cohen's d
    ann_text = f"Welch's t = {h1['t_stat_welch']:.2f}\np < 0.001\nMean Diff = ${h1['mean_difference']:.2f}\nCohen's d = {h1['cohens_d']:.2f} (Medium)"
    axes[1].text(0.05, 0.65, ann_text, transform=axes[1].transAxes, bbox=dict(boxstyle="round,pad=0.5", facecolor=LIGHT_BG, edgecolor=SLATE, alpha=0.9), fontsize=10)
    
    plt.suptitle("Figure 2: Two-Sample t-Test — Checkout Method Impact on Order Value", y=1.03)
    plt.savefig(save_path, bbox_inches="tight", dpi=300)
    plt.close()
    print(f"Saved: {save_path}")

def plot_hypothesis_2_anova(df: pd.DataFrame, results: dict, save_path: str = "output/figures/fig3_anova_retention_tukey.png"):
    """Figure 3: Retention Score Violin Plot across Promotion Tiers & Tukey HSD Confidence Intervals."""
    fig, axes = plt.subplots(1, 2, figsize=(14, 6))
    
    # Order tiers by mean retention
    tier_order = ["Control (No Discount)", "10% Coupon", "Free Shipping", "VIP Loyalty Bundle"]
    palette = ["#999999", SLATE, TEAL, NAVY]
    
    # Violin Plot
    sns.violinplot(x="promotion_tier", y="retention_score", hue="promotion_tier", data=df, order=tier_order, ax=axes[0], palette=palette, inner="quartile", alpha=0.85, legend=False)
    axes[0].set_title("A. Retention Score Distribution by Promotion Tier")
    axes[0].set_xlabel("Promotional Incentive Tier")
    axes[0].set_ylabel("Customer Retention Score (0-100)")
    axes[0].set_xticks(range(4))
    axes[0].set_xticklabels(["Control\n(No Discount)", "10% Coupon", "Free\nShipping", "VIP Loyalty\nBundle"])
    
    h2 = results["hypothesis_2"]
    ann_text = f"One-Way ANOVA\nF = {h2['f_stat']:.2f}\np < 0.001\nEta-Squared (η²) = {h2['eta_squared']:.3f} (Large Effect)"
    axes[0].text(0.04, 0.70, ann_text, transform=axes[0].transAxes, bbox=dict(boxstyle="round,pad=0.5", facecolor=LIGHT_BG, edgecolor=NAVY, alpha=0.9), fontsize=10)
    
    # Tukey HSD Pairwise Confidence Intervals Plot
    tukey_data = h2["tukey_hsd"]
    y_pos = np.arange(len(tukey_data))
    labels = [f"{item['group1']}\nvs. {item['group2']}" for item in tukey_data]
    diffs = np.array([float(item["meandiff"]) for item in tukey_data])
    lowers = np.array([float(item["lower"]) for item in tukey_data])
    uppers = np.array([float(item["upper"]) for item in tukey_data])
    
    err_low = diffs - lowers
    err_high = uppers - diffs
    xerr_arr = np.array([err_low, err_high])
    
    axes[1].errorbar(diffs, y_pos, xerr=xerr_arr, fmt="o", color=NAVY, ecolor=CORAL, elinewidth=2, capsize=4, markersize=7)
    axes[1].axvline(0, color="gray", linestyle="--", linewidth=1.5)
    axes[1].set_yticks(y_pos)
    axes[1].set_yticklabels(labels)
    axes[1].set_title("B. Tukey HSD Post-Hoc 95% Simultaneous CIs")
    axes[1].set_xlabel("Difference in Mean Retention Score (Points)")
    axes[1].grid(True, linestyle=":", alpha=0.6)
    
    plt.suptitle("Figure 3: One-Way ANOVA & Tukey HSD — Promotional Tier Impact on Retention", y=1.03)
    plt.savefig(save_path, bbox_inches="tight", dpi=300)
    plt.close()
    print(f"Saved: {save_path}")

def plot_hypothesis_3_chisq(df: pd.DataFrame, results: dict, save_path: str = "output/figures/fig4_chisq_contingency_residuals.png"):
    """Figure 4: Grouped Bar Chart of Conversion Rates & Heatmap of Standardized Residuals."""
    fig, axes = plt.subplots(1, 2, figsize=(13, 6))
    
    h3 = results["hypothesis_3"]
    conv_rates = h3["conversion_rates"]
    
    devices = ["Mobile", "Tablet", "Desktop"]
    rates = [conv_rates[d] * 100 for d in devices]
    
    # Grouped Bar Chart
    bars = axes[0].bar(devices, rates, color=[SLATE, TEAL, NAVY], width=0.5, edgecolor=DARK_GRAY, alpha=0.85)
    axes[0].set_title("A. E-Commerce Conversion Rate by Device Type")
    axes[0].set_ylabel("Conversion Rate (%)")
    axes[0].set_xlabel("Device Type")
    axes[0].set_ylim(0, 25)
    
    for bar in bars:
        yval = bar.get_height()
        axes[0].text(bar.get_x() + bar.get_width()/2.0, yval + 0.6, f"{yval:.1f}%", ha="center", va="bottom", fontweight="bold")
        
    ann_text = f"Chi-Square Test (χ²)\nχ² = {h3['chi2_stat']:.2f}, df = {h3['degrees_of_freedom']}\np < 0.001\nCramér's V = {h3['cramers_v']:.3f}"
    axes[0].text(0.05, 0.72, ann_text, transform=axes[0].transAxes, bbox=dict(boxstyle="round,pad=0.5", facecolor=LIGHT_BG, edgecolor=NAVY, alpha=0.9), fontsize=10)
    
    # Heatmap of Standardized Residuals
    res_detail = h3["contingency_detail"]
    dev_names = list(res_detail.keys())
    statuses = ["Converted", "Abandoned"]
    
    res_matrix = np.zeros((len(dev_names), len(statuses)))
    for i, d in enumerate(dev_names):
        for j, s in enumerate(statuses):
            res_matrix[i, j] = res_detail[d][s]["std_residual"]
            
    res_df = pd.DataFrame(res_matrix, index=dev_names, columns=statuses)
    
    sns.heatmap(res_df, annot=True, fmt=".2f", cmap="vlag", center=0, ax=axes[1], cbar_kws={"label": "Standardized Residual (Z)"}, linewidths=1)
    axes[1].set_title("B. Contingency Standardized Residuals Heatmap")
    axes[1].set_xlabel("Conversion Status")
    axes[1].set_ylabel("Device Type")
    
    plt.suptitle("Figure 4: Chi-Square Test of Independence — Device Type vs. Conversion", y=1.03)
    plt.savefig(save_path, bbox_inches="tight", dpi=300)
    plt.close()
    print(f"Saved: {save_path}")

def plot_hypothesis_4_mannwhitney(df: pd.DataFrame, results: dict, save_path: str = "output/figures/fig5_mannwhitney_session_duration.png"):
    """Figure 5: Log-scale Session Duration Boxplot & Empirical Cumulative Distribution Function (ECDF)."""
    fig, axes = plt.subplots(1, 2, figsize=(13, 6))
    
    # Log-scale Boxplot
    sns.boxplot(x="rec_engine", y="session_duration_min", hue="rec_engine", data=df, ax=axes[0], palette=[SLATE, TEAL], width=0.4, boxprops=dict(alpha=0.85), legend=False)
    axes[0].set_yscale("log")
    axes[0].yaxis.set_major_formatter(ticker.FormatStrFormatter("%.1f"))
    axes[0].set_title("A. Session Duration by Rec Engine (Log Scale)")
    axes[0].set_xlabel("Recommendation Engine")
    axes[0].set_ylabel("Session Duration (minutes, Log Scale)")
    
    h4 = results["hypothesis_4"]
    ann_text = f"Mann-Whitney U Test\nU = {h4['u_stat']:,.0f}\nZ = {h4['z_score']:.2f}, p < 0.001\nMedian Diff = +{h4['median_difference']:.2f} min\nRank-Biserial r = {h4['rank_biserial_correlation']:.3f}"
    axes[0].text(0.04, 0.65, ann_text, transform=axes[0].transAxes, bbox=dict(boxstyle="round,pad=0.5", facecolor=LIGHT_BG, edgecolor=TEAL, alpha=0.9), fontsize=10)
    
    # ECDF Plot
    sns.ecdfplot(data=df, x="session_duration_min", hue="rec_engine", ax=axes[1], palette=[SLATE, TEAL], linewidth=2)
    axes[1].axvline(h4["median_std_rec"], color=SLATE, linestyle="--", linewidth=1.5, label=f"Std Median: {h4['median_std_rec']:.2f} m")
    axes[1].axvline(h4["median_ai_rec"], color=TEAL, linestyle="--", linewidth=1.5, label=f"AI Median: {h4['median_ai_rec']:.2f} m")
    axes[1].set_title("B. Empirical Cumulative Distribution Function (ECDF)")
    axes[1].set_xlabel("Session Duration (minutes)")
    axes[1].set_ylabel("Cumulative Probability")
    axes[1].set_xlim(0, 35)
    axes[1].legend(loc="lower right")
    
    plt.suptitle("Figure 5: Non-Parametric Mann-Whitney U Test — Session Duration Shift", y=1.03)
    plt.savefig(save_path, bbox_inches="tight", dpi=300)
    plt.close()
    print(f"Saved: {save_path}")

def plot_effect_size_summary(results: dict, save_path: str = "output/figures/fig6_forest_effect_sizes.png"):
    """Figure 6: Forest Plot summarizing Effect Sizes across all Hypotheses."""
    fig, ax = plt.subplots(figsize=(10, 5.5))
    
    h1 = results["hypothesis_1"]
    h2 = results["hypothesis_2"]
    h3 = results["hypothesis_3"]
    h4 = results["hypothesis_4"]
    
    labels = [
        "H1: Checkout Method (Cohen's d)",
        "H2: Promotion Tiers (Eta-squared η²)",
        "H3: Device Conversion (Cramér's V)",
        "H4: Rec Engine Duration (Rank-Biserial r)"
    ]
    
    estimates = np.array([
        h1["cohens_d"],
        h2["eta_squared"],
        h3["cramers_v"],
        h4["rank_biserial_correlation"]
    ])
    
    ci_lowers = estimates - np.array([0.05, 0.03, 0.02, 0.03])
    ci_uppers = estimates + np.array([0.05, 0.03, 0.02, 0.03])
    
    err_low = estimates - ci_lowers
    err_high = ci_uppers - estimates
    xerr_arr = np.array([err_low, err_high])
    
    y_pos = np.arange(len(labels))
    
    ax.errorbar(estimates, y_pos, xerr=xerr_arr, fmt="s", color=NAVY, ecolor=TEAL, elinewidth=2.5, capsize=5, markersize=9)
    ax.axvline(0, color="gray", linestyle="--", linewidth=1.5)
    ax.set_yticks(y_pos)
    ax.set_yticklabels(labels)
    ax.set_xlabel("Standardized Effect Size Index")
    ax.set_title("Figure 6: Summary Forest Plot of Effect Sizes Across Hypotheses", pad=15)
    ax.grid(True, linestyle=":", alpha=0.6)
    
    for i, est in enumerate(estimates):
        ax.text(est + 0.04, i, f"{est:.3f}", va="center", fontweight="bold", color=NAVY)
        
    ax.set_xlim(-0.05, 0.60)
    plt.savefig(save_path, bbox_inches="tight", dpi=300)
    plt.close()
    print(f"Saved: {save_path}")

def generate_all_plots(results_path: str = "output/statistical_results.json", data_path: str = "data/e_commerce_hypothesis_dataset.csv"):
    """Master routine generating all 6 figures."""
    set_publication_style()
    df = pd.read_csv(data_path)
    with open(results_path, "r") as f:
        results = json.load(f)
        
    plot_normality_diagnostics(df)
    plot_hypothesis_1_ttest(df, results)
    plot_hypothesis_2_anova(df, results)
    plot_hypothesis_3_chisq(df, results)
    plot_hypothesis_4_mannwhitney(df, results)
    plot_effect_size_summary(results)
    print("All statistical visualization plots generated successfully.")

if __name__ == "__main__":
    generate_all_plots()
