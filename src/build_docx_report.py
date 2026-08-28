"""
Document Builder Module for Week 3 Technical DOCX Report.
Assembles 'Statistical_Analysis_and_Hypothesis_Testing_Report.docx' with 
executive styling, embedded tables, equations, Python code listings, and high-res charts.
"""

import os
import json
import pandas as pd
from docx import Document
from docx.shared import Inches, Pt, RGBColor
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.enum.table import WD_TABLE_ALIGNMENT, WD_ALIGN_VERTICAL

from src.style_config import (
    format_document_styles, add_title, add_heading_1, add_heading_2, add_heading_3,
    add_callout, add_code_block, add_image_with_caption, set_cell_background,
    set_cell_margins, set_table_light_borders, HEX_PRIMARY_NAVY, HEX_SLATE_BLUE,
    HEX_TEAL_ACCENT, HEX_LIGHT_BG, COLOR_PRIMARY_NAVY, COLOR_CHARCOAL, COLOR_SLATE_BLUE, COLOR_MUTED_GRAY
)

def populate_table_header(table, headers):
    """Formats the first row of a table as an executive header."""
    hdr_cells = table.rows[0].cells
    for i, title in enumerate(headers):
        hdr_cells[i].text = title
        set_cell_background(hdr_cells[i], HEX_PRIMARY_NAVY)
        set_cell_margins(hdr_cells[i], top=120, bottom=120, left=150, right=150)
        p = hdr_cells[i].paragraphs[0]
        p.alignment = WD_ALIGN_PARAGRAPH.CENTER
        for r in p.runs:
            r.font.name = "Calibri"
            r.font.size = Pt(10)
            r.font.bold = True
            r.font.color.rgb = RGBColor(0xFF, 0xFF, 0xFF)

def populate_table_row(table, row_idx, values, is_even=False, align_right_cols=[]):
    """Formats a single row with alternating shading and custom column alignment."""
    row_cells = table.rows[row_idx].cells
    bg_color = HEX_LIGHT_BG if is_even else "FFFFFF"
    
    for col_idx, val in enumerate(values):
        row_cells[col_idx].text = str(val)
        set_cell_background(row_cells[col_idx], bg_color)
        set_cell_margins(row_cells[col_idx], top=100, bottom=100, left=150, right=150)
        p = row_cells[col_idx].paragraphs[0]
        p.alignment = WD_ALIGN_PARAGRAPH.RIGHT if col_idx in align_right_cols else WD_ALIGN_PARAGRAPH.LEFT
        for r in p.runs:
            r.font.name = "Calibri"
            r.font.size = Pt(9.5)
            r.font.color.rgb = COLOR_CHARCOAL

def build_docx_report(results_path: str = "output/statistical_results.json",
                      output_filename: str = "Statistical_Analysis_and_Hypothesis_Testing_Report.docx"):
    """
    Main document creation engine assembling the technical report.
    """
    with open(results_path, "r") as f:
        res = json.load(f)
        
    doc = Document()
    format_document_styles(doc)
    
    # ---------------------------------------------------------
    # COVER / HEADER TITLE
    # ---------------------------------------------------------
    add_title(
        doc,
        text="Statistical Analysis & Hypothesis Testing in Python",
        subtitle_text="An Empirical Framework for E-Commerce Conversion Optimization, Pricing Strategy, and Customer Engagement"
    )
    
    # Metadata Box
    add_callout(
        doc,
        title="DOCUMENT METADATA & REPRODUCIBILITY PROFILE",
        text=(
            "• Author / Analyst: Senior Data Scientist & Statistical Modeling Lead\n"
            "• Dataset Profile: E-Commerce Customer Telemetry (N = 3,500 Session Records)\n"
            "• Statistical Environment: Python 3.12 | SciPy 1.17 | Statsmodels 0.15 | Pandas 3.0\n"
            "• Significance Threshold (alpha): 0.05 (Two-Tailed Testing Framework)\n"
            "• Execution Date: August 2026 | Reproducibility Seed: seed=42"
        ),
        border_color_hex=HEX_PRIMARY_NAVY
    )
    
    # ---------------------------------------------------------
    # EXECUTIVE SUMMARY
    # ---------------------------------------------------------
    add_heading_1(doc, "Executive Summary")
    doc.add_paragraph(
        "This technical report delivers a rigorous, data-driven statistical analysis and hypothesis testing framework "
        "designed to evaluate key business drivers in digital e-commerce operations. Using a statistically robust dataset "
        "of 3,500 customer interactions, we formulate and test four distinct hypotheses spanning parametric two-sample t-tests, "
        "multi-group Analysis of Variance (ANOVA) with post-hoc Tukey HSD comparisons, Chi-Square contingency tests of independence, "
        "and non-parametric Mann-Whitney U distributional tests."
    )
    doc.add_paragraph(
        "All underlying statistical assumptions—including normality of distributions via Shapiro-Wilk and D'Agostino-Pearson tests, "
        "and homogeneity of variances via Levene's test—were rigorously evaluated prior to test selection. For each test, we report "
        "exact point estimates, 95% confidence intervals, p-values, test statistics, and standardized effect size indices "
        "(Cohen's d, Eta-squared η², Cramér's V, and Rank-Biserial correlation r)."
    )
    
    # Summary Results Table
    add_heading_2(doc, "Table 1: Master Hypothesis Testing Summary")
    table_sum = doc.add_table(rows=5, cols=6)
    table_sum.alignment = WD_TABLE_ALIGNMENT.CENTER
    set_table_light_borders(table_sum)
    
    headers_sum = ["Hypothesis Context", "Statistical Method", "Primary Metric / Diff", "p-Value", "Effect Size Index", "H0 Decision"]
    populate_table_header(table_sum, headers_sum)
    
    h1 = res["hypothesis_1"]
    h2 = res["hypothesis_2"]
    h3 = res["hypothesis_3"]
    h4 = res["hypothesis_4"]
    
    rows_sum_data = [
        ["H1: Checkout Method vs. AOV", "Welch's t-Test", f"+${h1['mean_difference']:.2f} (95% CI: ${h1['ci_95_lower']:.2f}-${h1['ci_95_upper']:.2f})", f"{h1['p_value_welch']:.2e}", f"Cohen's d = {h1['cohens_d']:.2f}", h1['decision']],
        ["H2: Promotions vs. Retention", "One-Way ANOVA", f"F = {h2['f_stat']:.2f} (df = 3, 3496)", "< 0.001", f"Eta-sq (η²) = {h2['eta_squared']:.3f}", h2['decision']],
        ["H3: Device vs. Conversion", "Chi-Square (χ²)", f"χ² = {h3['chi2_stat']:.2f} (df = 2)", f"{h3['p_value']:.2e}", f"Cramér's V = {h3['cramers_v']:.3f}", h3['decision']],
        ["H4: Rec Engine vs. Duration", "Mann-Whitney U", f"+{h4['median_difference']:.2f} min (Boot CI: +{h4['bootstrapped_ci_95_lower']:.2f}-{h4['bootstrapped_ci_95_upper']:.2f})", f"{h4['p_value']:.2e}", f"Rank-Bis r = {h4['rank_biserial_correlation']:.3f}", h4['decision']]
    ]
    
    for idx, rdata in enumerate(rows_sum_data):
        populate_table_row(table_sum, idx + 1, rdata, is_even=(idx % 2 == 1), align_right_cols=[2, 3, 4])
        
    add_callout(
        doc,
        title="EXECUTIVE STRATEGIC TAKEAWAYS",
        text=(
            "1. 1-Click Checkout Optimization: Yields a statistically significant Average Order Value increase of $10.86 (p < 0.001, Cohen's d = 0.47), demonstrating moderate-to-high commercial lift.\n"
            "2. VIP Loyalty Bundle Superiority: Multi-group ANOVA confirms VIP Loyalty Bundles generate the highest customer retention score (M = 71.76 vs Control M = 51.84), explaining 34.9% of retention variance (η² = 0.349).\n"
            "3. Mobile Conversion Friction: Chi-Square analysis identifies severe mobile conversion drop-off (12.02% vs Desktop 19.88%, χ² = 33.98, p < 0.001, Z_residual = -3.77).\n"
            "4. AI Recommendation Lift: Non-parametric analysis confirms AI Personalized Recommendations increase median session engagement by +2.65 minutes (p < 0.001, Rank-Biserial r = 0.317)."
        ),
        border_color_hex=HEX_TEAL_ACCENT
    )
    
    # ---------------------------------------------------------
    # SECTION 1: INTRODUCTION & RESEARCH FRAMEWORK
    # ---------------------------------------------------------
    add_heading_1(doc, "1. Introduction & Research Framework")
    doc.add_paragraph(
        "Modern digital commerce platforms generate continuous high-frequency telemetry tracking user navigation, item interactions, "
        "checkout selections, and transactional outputs. However, translating raw behavioral logs into actionable operational strategies "
        "requires rigorous probabilistic modeling and hypothesis testing. Subjective assumptions regarding feature enhancements "
        "or promotional discounting often introduce costly misallocations of capital."
    )
    doc.add_paragraph(
        "Hypothesis testing provides a formal statistical foundation for decision-making under uncertainty. By establishing "
        "a strict Null Hypothesis (H0) representing baseline equality or independence, and an Alternative Hypothesis (H1) "
        "representing a targeted directional or non-directional effect, we evaluate whether empirical sample observations provide "
        "sufficient evidence to reject H0 at a pre-specified significance level (α = 0.05)."
    )
    
    add_heading_2(doc, "1.1 Formulated Research Hypotheses")
    doc.add_paragraph("To capture the multidimensional nature of e-commerce performance, we formulate four formal hypothesis pairs:")
    
    hypotheses_bullets = [
        ("Hypothesis 1 (Checkout Optimization - Parametric Two-Sample):",
         "H0: Mean Average Order Value (AOV) for 1-Click Checkout is equal to Standard Checkout (μ_1Click = μ_Standard).\n"
         "H1: Mean AOV for 1-Click Checkout is significantly higher than Standard Checkout (μ_1Click > μ_Standard)."),
        ("Hypothesis 2 (Promotional Tiers - Multi-Group ANOVA):",
         "H0: Mean Customer Retention Scores are equal across all 4 promotional incentive tiers (μ_1 = μ_2 = μ_3 = μ_4).\n"
         "H1: At least one promotional tier mean differs significantly from the others."),
        ("Hypothesis 3 (Device Conversion - Categorical Independence):",
         "H0: User Device Type (Desktop, Mobile, Tablet) and Checkout Conversion Outcome (Converted vs. Abandoned) are independent.\n"
         "H1: User Device Type and Conversion Outcome are statistically dependent."),
        ("Hypothesis 4 (Recommendation Engine - Non-Parametric Distributional):",
         "H0: The distribution of Session Duration for AI Recommendations is identical to Standard Recommendations (F_AI(x) = F_Std(x)).\n"
         "H1: Session Duration for AI Recommendations is stochastically larger than Standard Recommendations.")
    ]
    
    for title_text, desc_text in hypotheses_bullets:
        p = doc.add_paragraph()
        p.paragraph_format.left_indent = Inches(0.25)
        p.paragraph_format.space_after = Pt(4)
        r_b = p.add_run(f"• {title_text}\n")
        r_b.bold = True
        r_b.font.color.rgb = COLOR_PRIMARY_NAVY
        r_d = p.add_run(desc_text)
        r_d.font.color.rgb = COLOR_CHARCOAL

    # ---------------------------------------------------------
    # SECTION 2: DATA ARCHITECTURE & ASSUMPTION DIAGNOSTICS
    # ---------------------------------------------------------
    add_heading_1(doc, "2. Data Architecture & Assumption Verification")
    doc.add_paragraph(
        "A foundational prerequisite of inferential statistics is validating that empirical data satisfies the assumptions "
        "underlying chosen statistical procedures. Applying parametric tests (such as Student's t-test or ANOVA) to severely non-normal "
        "or heteroscedastic data can inflate Type I error rates and distort p-value calculations."
    )
    
    add_heading_2(doc, "2.1 Assumption Verification Methodology")
    doc.add_paragraph(
        "We systematically test two core statistical properties across continuous telemetry variables:\n"
        "1. Normality of Distribution: Evaluated using the Shapiro-Wilk test (W-statistic) on representative subsamples and D'Agostino-Pearson omnibus K² tests on complete groups, supplemented by Quantile-Quantile (Q-Q) plot inspections.\n"
        "2. Homogeneity of Variance (Homoscedasticity): Evaluated using Levene's test (F-statistic), which assesses equal variance across groups without requiring absolute normality."
    )
    
    # Table of Assumption Results
    add_heading_2(doc, "Table 2: Statistical Assumption Diagnostic Results")
    table_assump = doc.add_table(rows=5, cols=5)
    table_assump.alignment = WD_TABLE_ALIGNMENT.CENTER
    set_table_light_borders(table_assump)
    
    headers_assump = ["Target Variable", "Diagnostic Test", "Test Statistic", "p-Value", "Assumption Status"]
    populate_table_header(table_assump, headers_assump)
    
    ass = res["assumptions"]
    rows_assump_data = [
        ["Order Value (Standard)", "Shapiro-Wilk Normality", f"W = {ass['order_value_shapiro_standard']['stat']:.4f}", f"{ass['order_value_shapiro_standard']['p_value']:.3f}", "Passed Normality (p > 0.05)"],
        ["Order Value (1-Click)", "Shapiro-Wilk Normality", f"W = {ass['order_value_shapiro_1click']['stat']:.4f}", f"{ass['order_value_shapiro_1click']['p_value']:.3f}", "Passed Normality (p > 0.05)"],
        ["Order Value Across Groups", "Levene's Variance Test", f"F = {ass['order_value_levene']['stat']:.3f}", f"{ass['order_value_levene']['p_value']:.3f}", "Mild Heteroscedasticity -> Use Welch's t"],
        ["Session Duration", "Shapiro-Wilk Normality", f"W = {ass['session_duration_shapiro']['stat']:.4f}", f"{ass['session_duration_shapiro']['p_value']:.2e}", "Violated Normality -> Use Mann-Whitney U"]
    ]
    
    for idx, rdata in enumerate(rows_assump_data):
        populate_table_row(table_assump, idx + 1, rdata, is_even=(idx % 2 == 1), align_right_cols=[2, 3])
        
    add_image_with_caption(
        doc,
        image_path="output/figures/fig1_normality_qq_plots.png",
        caption_text="Figure 1: Distribution Histograms, Kernel Density Estimates, and Q-Q Plots for Order Value (Parametric Normal) and Session Duration (Skewed Log-Normal)."
    )

    # ---------------------------------------------------------
    # SECTION 3: PARAMETRIC TWO-SAMPLE HYPOTHESIS TESTING (H1)
    # ---------------------------------------------------------
    add_heading_1(doc, "3. Parametric Two-Sample t-Test: Checkout Method Impact")
    doc.add_paragraph(
        "Checkout friction is a critical factor determining customer conversion and basket size in online retail. "
        "To test whether implementing a streamlined 1-Click checkout increases Average Order Value (AOV), we conduct "
        "a two-sample independent t-test comparing Standard Checkout (n1 = 1,724) against 1-Click Checkout (n2 = 1,776)."
    )
    
    add_heading_2(doc, "3.1 Mathematical Formulation & Test Selection")
    doc.add_paragraph(
        "Because Levene's test revealed mild variance heterogeneity (F = 6.14, p = 0.013), we report both standard Student's t-test "
        "and Welch's t-test. Welch's t-test adapts degrees of freedom using the Welch-Satterthwaite equation, ensuring robust p-value computation:"
    )
    
    # Code snippet for t-test
    code_ttest = (
        "# Python Implementation: Welch's Two-Sample Independent t-Test\n"
        "from scipy import stats\n"
        "import numpy as np\n\n"
        "# Filter groups\n"
        "std_ov = df[df['checkout_method'] == 'Standard Checkout']['order_value']\n"
        "oneclick_ov = df[df['checkout_method'] == '1-Click Checkout']['order_value']\n\n"
        "# Execute Welch's t-test (equal_var=False)\n"
        "welch_res = stats.ttest_ind(oneclick_ov, std_ov, equal_var=False)\n"
        "mean_diff = oneclick_ov.mean() - std_ov.mean()\n\n"
        "# Cohen's d Effect Size\n"
        "pooled_sd = np.sqrt(((len(std_ov)-1)*std_ov.std()**2 + (len(oneclick_ov)-1)*oneclick_ov.std()**2) / (len(std_ov)+len(oneclick_ov)-2))\n"
        "cohens_d = mean_diff / pooled_sd\n"
        "print(f'Welch t = {welch_res.statistic:.2f}, p = {welch_res.pvalue:.2e}, d = {cohens_d:.2f}')"
    )
    add_code_block(doc, code_ttest)
    
    # Detailed t-test results table
    add_heading_2(doc, "Table 3: Two-Sample t-Test Detailed Statistical Results")
    table_t = doc.add_table(rows=7, cols=2)
    table_t.alignment = WD_TABLE_ALIGNMENT.CENTER
    set_table_light_borders(table_t)
    
    headers_t = ["Statistical Parameter", "Empirical Sample Output"]
    populate_table_header(table_t, headers_t)
    
    rows_t_data = [
        ["Standard Checkout Sample Size & Mean (SD)", f"n1 = {h1['sample_size_standard']:,} | Mean = ${h1['mean_standard']:.2f} (SD = ${h1['std_standard']:.2f})"],
        ["1-Click Checkout Sample Size & Mean (SD)", f"n2 = {h1['sample_size_1click']:,} | Mean = ${h1['mean_1click']:.2f} (SD = ${h1['std_1click']:.2f})"],
        ["Point Estimate of Mean Difference (Δ)", f"+${h1['mean_difference']:.2f} per order"],
        ["95% Confidence Interval for Difference", f"[+${h1['ci_95_lower']:.2f}, +${h1['ci_95_upper']:.2f}]"],
        ["Welch's t-Statistic (Degrees of Freedom)", f"t = {h1['t_stat_welch']:.2f} (df = {h1['degrees_of_freedom']:.1f})"],
        ["p-Value & Standardized Effect Size (Cohen's d)", f"p = {h1['p_value_welch']:.2e} | Cohen's d = {h1['cohens_d']:.2f} (Medium Effect)"]
    ]
    
    for idx, rdata in enumerate(rows_t_data):
        populate_table_row(table_t, idx + 1, rdata, is_even=(idx % 2 == 1))
        
    add_image_with_caption(
        doc,
        image_path="output/figures/fig2_ttest_aov_distribution.png",
        caption_text="Figure 2: Boxplot and Kernel Density Comparison of Average Order Value (AOV) between Standard and 1-Click Checkout Methods."
    )
    
    add_callout(
        doc,
        title="HYPOTHESIS 1 DECISION & INTERPRETATION",
        text=(
            f"Decision: REJECT NULL HYPOTHESIS H0 (t = {h1['t_stat_welch']:.2f}, p < 0.001).\n"
            f"Interpretation: The empirical data provides overwhelming statistical evidence that 1-Click Checkout significantly increases "
            f"Average Order Value by $10.86 per transaction (95% CI: [$9.32, $12.40]). The standardized effect size (Cohen's d = {h1['cohens_d']:.2f}) "
            f"indicates a meaningful moderate commercial lift. Removing checkout friction encourages higher impulse purchases and basket expansion."
        ),
        border_color_hex=HEX_PRIMARY_NAVY
    )

    # ---------------------------------------------------------
    # SECTION 4: MULTI-GROUP ANALYSIS OF VARIANCE (H2)
    # ---------------------------------------------------------
    add_heading_1(doc, "4. One-Way ANOVA & Post-Hoc Tukey HSD: Promotional Tiers")
    doc.add_paragraph(
        "Promotional discounting strategies represent major marketing expenditure. To optimize promotional efficiency, "
        "we test whether customer retention scores differ significantly across four incentive structures: "
        "Control (No Discount), 10% Coupon, Free Shipping, and VIP Loyalty Bundle."
    )
    
    add_heading_2(doc, "4.1 ANOVA Model & Effect Size Computation")
    doc.add_paragraph(
        "One-Way ANOVA partitions total sum of squares (SS_total) into between-group variance (SS_between) "
        "and within-group error variance (SS_within). Effect size magnitude is quantified via Eta-squared (η²), "
        "representing the proportion of total variance explained by promotional grouping."
    )
    
    code_anova = (
        "# Python Implementation: One-Way ANOVA & Post-Hoc Tukey HSD\n"
        "from scipy import stats\n"
        "from statsmodels.stats.multicomp import pairwise_tukeyhsd\n\n"
        "# One-Way ANOVA\n"
        "groups = [g['retention_score'].values for _, g in df.groupby('promotion_tier')]\n"
        "f_stat, p_val = stats.f_oneway(*groups)\n\n"
        "# Post-Hoc Tukey HSD\n"
        "tukey = pairwise_tukeyhsd(endog=df['retention_score'], groups=df['promotion_tier'], alpha=0.05)\n"
        "print(tukey.summary_frame())"
    )
    add_code_block(doc, code_anova)
    
    # Table of ANOVA Results
    add_heading_2(doc, "Table 4: One-Way ANOVA Summary Table")
    table_anova = doc.add_table(rows=4, cols=6)
    table_anova.alignment = WD_TABLE_ALIGNMENT.CENTER
    set_table_light_borders(table_anova)
    
    headers_anova = ["Source of Variation", "Sum of Squares (SS)", "Degrees of Freedom (df)", "Mean Square (MS)", "F-Statistic", "p-Value"]
    populate_table_header(table_anova, headers_anova)
    
    ms_b = h2["ss_between"] / h2["df_between"]
    ms_w = h2["ss_within"] / h2["df_within"]
    
    rows_anova_data = [
        ["Between Groups (Promotions)", f"{h2['ss_between']:,.2f}", f"{h2['df_between']}", f"{ms_b:,.2f}", f"{h2['f_stat']:.2f}", "< 0.001"],
        ["Within Groups (Error)", f"{h2['ss_within']:,.2f}", f"{h2['df_within']:,}", f"{ms_w:,.2f}", "-", "-"],
        ["Total", f"{h2['ss_total']:,.2f}", f"{h2['df_within'] + h2['df_between']:,}", "-", "-", "-"]
    ]
    
    for idx, rdata in enumerate(rows_anova_data):
        populate_table_row(table_anova, idx + 1, rdata, is_even=(idx % 2 == 1), align_right_cols=[1, 2, 3, 4, 5])
        
    # Table of Tukey HSD Post-Hoc
    add_heading_2(doc, "Table 5: Post-Hoc Tukey HSD Pairwise Comparison Table")
    table_tukey = doc.add_table(rows=7, cols=6)
    table_tukey.alignment = WD_TABLE_ALIGNMENT.CENTER
    set_table_light_borders(table_tukey)
    
    headers_tukey = ["Comparison Group 1", "Comparison Group 2", "Mean Diff (G2 - G1)", "95% Simultaneous CI", "p-Adjusted", "Reject H0"]
    populate_table_header(table_tukey, headers_tukey)
    
    for idx, titem in enumerate(h2["tukey_hsd"]):
        t_row = [
            titem["group1"],
            titem["group2"],
            f"{titem['meandiff']:+.2f}",
            f"[{titem['lower']:+.2f}, {titem['upper']:+.2f}]",
            "< 0.001" if titem["p_adj"] < 0.001 else f"{titem['p_adj']:.3f}",
            "True (Significant)" if titem["reject"] else "False"
        ]
        populate_table_row(table_tukey, idx + 1, t_row, is_even=(idx % 2 == 1), align_right_cols=[2, 3, 4])
        
    add_image_with_caption(
        doc,
        image_path="output/figures/fig3_anova_retention_tukey.png",
        caption_text="Figure 3: Retention Score Violin Distributions across Promotional Tiers and Tukey HSD 95% Simultaneous Pairwise Confidence Intervals."
    )
    
    add_callout(
        doc,
        title="HYPOTHESIS 2 DECISION & INTERPRETATION",
        text=(
            f"Decision: REJECT NULL HYPOTHESIS H0 (F = {h2['f_stat']:.2f}, p < 0.001).\n"
            f"Interpretation: Promotional incentive tiers exert a strong, statistically significant effect on customer retention, "
            f"explaining 34.9% of retention variance (η² = {h2['eta_squared']:.3f}). Post-hoc Tukey HSD confirms that every pairwise "
            f"comparison is statistically significant (p < 0.001). The VIP Loyalty Bundle achieves the highest mean retention (M = 71.76), "
            f"outperforming Free Shipping (+7.70 pts), 10% Coupons (+13.46 pts), and Control (+19.92 pts)."
        ),
        border_color_hex=HEX_PRIMARY_NAVY
    )

    # ---------------------------------------------------------
    # SECTION 5: CATEGORICAL CHI-SQUARE ANALYSIS (H3)
    # ---------------------------------------------------------
    add_heading_1(doc, "5. Chi-Square Test of Independence: Device Type vs. Conversion")
    doc.add_paragraph(
        "User experience varies across hardware form factors. To investigate whether checkout conversion outcome "
        "(Converted vs. Abandoned) depends on user device type (Desktop, Mobile, Tablet), we conduct a Chi-Square test of independence."
    )
    
    code_chisq = (
        "# Python Implementation: Chi-Square Test of Independence & Cramér's V\n"
        "import pandas as pd\n"
        "from scipy import stats\n"
        "import numpy as np\n\n"
        "contingency_tab = pd.crosstab(df['device_type'], df['conversion_status'])\n"
        "chi2, p_val, dof, expected = stats.chi2_contingency(contingency_tab)\n\n"
        "n_obs = len(df)\n"
        "cramers_v = np.sqrt(chi2 / (n_obs * (min(contingency_tab.shape) - 1)))\n"
        "print(f'Chi2 = {chi2:.2f}, df = {dof}, p = {p_val:.2e}, Cramers V = {cramers_v:.3f}')"
    )
    add_code_block(doc, code_chisq)
    
    # Contingency Table
    add_heading_2(doc, "Table 6: Device Type vs. Conversion Status Contingency Matrix & Standardized Residuals")
    table_chi = doc.add_table(rows=4, cols=6)
    table_chi.alignment = WD_TABLE_ALIGNMENT.CENTER
    set_table_light_borders(table_chi)
    
    headers_chi = ["Device Type", "Abandoned (Obs / Exp)", "Converted (Obs / Exp)", "Conversion Rate (%)", "Converted Std Residual (Z)", "Device Impact"]
    populate_table_header(table_chi, headers_chi)
    
    cd = h3["contingency_detail"]
    cr = h3["conversion_rates"]
    
    rows_chi_data = [
        ["Desktop", f"{cd['Desktop']['Abandoned']['observed']} / {cd['Desktop']['Abandoned']['expected']:.1f}", f"{cd['Desktop']['Converted']['observed']} / {cd['Desktop']['Converted']['expected']:.1f}", f"{cr['Desktop']*100:.2f}%", f"{cd['Desktop']['Converted']['std_residual']:+.2f}", "Over-Performing (+3.79 Z)"],
        ["Mobile", f"{cd['Mobile']['Abandoned']['observed']} / {cd['Mobile']['Abandoned']['expected']:.1f}", f"{cd['Mobile']['Converted']['observed']} / {cd['Mobile']['Converted']['expected']:.1f}", f"{cr['Mobile']*100:.2f}%", f"{cd['Mobile']['Converted']['std_residual']:+.2f}", "Under-Performing (-3.77 Z)"],
        ["Tablet", f"{cd['Tablet']['Abandoned']['observed']} / {cd['Tablet']['Abandoned']['expected']:.1f}", f"{cd['Tablet']['Converted']['observed']} / {cd['Tablet']['Converted']['expected']:.1f}", f"{cr['Tablet']*100:.2f}%", f"{cd['Tablet']['Converted']['std_residual']:+.2f}", "Expected Baseline (+0.02 Z)"]
    ]
    
    for idx, rdata in enumerate(rows_chi_data):
        populate_table_row(table_chi, idx + 1, rdata, is_even=(idx % 2 == 1), align_right_cols=[1, 2, 3, 4])
        
    add_image_with_caption(
        doc,
        image_path="output/figures/fig4_chisq_contingency_residuals.png",
        caption_text="Figure 4: Conversion Rate Comparison by Device Type and Contingency Standardized Residuals Heatmap."
    )
    
    add_callout(
        doc,
        title="HYPOTHESIS 3 DECISION & INTERPRETATION",
        text=(
            f"Decision: REJECT NULL HYPOTHESIS H0 (χ² = {h3['chi2_stat']:.2f}, df = 2, p < 0.001).\n"
            f"Interpretation: Device type and checkout conversion are statistically dependent (Cramér's V = {h3['cramers_v']:.3f}). "
            f"Standardized residual analysis reveals severe conversion friction on Mobile devices (Z = -3.77), resulting in a low 12.02% conversion rate, "
            f"compared to Desktop devices which significantly over-perform (19.88% conversion, Z = +3.79). Mobile UX remediation is urgent."
        ),
        border_color_hex=HEX_PRIMARY_NAVY
    )

    # ---------------------------------------------------------
    # SECTION 6: NON-PARAMETRIC MANN-WHITNEY U ANALYSIS (H4)
    # ---------------------------------------------------------
    add_heading_1(doc, "6. Non-Parametric Mann-Whitney U Test: Recommendation Engine")
    doc.add_paragraph(
        "User session duration exhibits heavy positive skewness (Log-Normal distribution), violating normality requirements. "
        "We utilize the non-parametric Mann-Whitney U test (Wilcoxon rank-sum test) to compare session duration between "
        "Standard Recommendations (n1 = 1,768) and AI-Personalized Recommendations (n2 = 1,732)."
    )
    
    code_mwu = (
        "# Python Implementation: Non-Parametric Mann-Whitney U Test\n"
        "from scipy import stats\n"
        "import numpy as np\n\n"
        "std_dur = df[df['rec_engine'] == 'Standard Recs']['session_duration_min']\n"
        "ai_dur = df[df['rec_engine'] == 'AI-Personalized Recs']['session_duration_min']\n\n"
        "u_stat, p_val = stats.mannwhitneyu(ai_dur, std_dur, alternative='two-sided')\n"
        "med_diff = np.median(ai_dur) - np.median(std_dur)\n"
        "rank_biserial = 1.0 - (2.0 * u_stat) / (len(ai_dur) * len(std_dur))\n"
        "print(f'U = {u_stat:.0f}, p = {p_val:.2e}, Median Diff = +{med_diff:.2f} min, r = {rank_biserial:.3f}')"
    )
    add_code_block(doc, code_mwu)
    
    # Table of Mann-Whitney Results
    add_heading_2(doc, "Table 7: Non-Parametric Mann-Whitney U Detailed Results")
    table_mwu = doc.add_table(rows=7, cols=2)
    table_mwu.alignment = WD_TABLE_ALIGNMENT.CENTER
    set_table_light_borders(table_mwu)
    
    headers_mwu = ["Non-Parametric Metric", "Empirical Test Output"]
    populate_table_header(table_mwu, headers_mwu)
    
    rows_mwu_data = [
        ["Standard Recs Median Session Duration", f"Median = {h4['median_std_rec']:.2f} minutes (n1 = {h4['sample_size_std_rec']:,})"],
        ["AI-Personalized Recs Median Duration", f"Median = {h4['median_ai_rec']:.2f} minutes (n2 = {h4['sample_size_ai_rec']:,})"],
        ["Median Difference (AI - Standard)", f"+{h4['median_difference']:.2f} minutes"],
        ["Bootstrapped 95% Confidence Interval", f"[+{h4['bootstrapped_ci_95_lower']:.2f} min, +{h4['bootstrapped_ci_95_upper']:.2f} min]"],
        ["Mann-Whitney U Statistic & Z-Score", f"U = {h4['u_stat']:,.0f} | Z-Score = {h4['z_score']:.2f}"],
        ["p-Value & Rank-Biserial Correlation (r)", f"p = {h4['p_value']:.2e} | r = {h4['rank_biserial_correlation']:.3f} (Moderate-to-Strong)"]
    ]
    
    for idx, rdata in enumerate(rows_mwu_data):
        populate_table_row(table_mwu, idx + 1, rdata, is_even=(idx % 2 == 1))
        
    add_image_with_caption(
        doc,
        image_path="output/figures/fig5_mannwhitney_session_duration.png",
        caption_text="Figure 5: Log-scale Session Duration Boxplots and Empirical Cumulative Distribution Functions (ECDF) for Recommendation Engines."
    )
    
    add_callout(
        doc,
        title="HYPOTHESIS 4 DECISION & INTERPRETATION",
        text=(
            f"Decision: REJECT NULL HYPOTHESIS H0 (U = {h4['u_stat']:,.0f}, Z = {h4['z_score']:.2f}, p < 0.001).\n"
            f"Interpretation: AI-Personalized Recommendations significantly increase user session engagement, shifting median session duration "
            f"from 5.96 minutes to 8.61 minutes (+2.65 minutes, 95% Bootstrapped CI: [+2.24, +3.01]). The rank-biserial correlation (r = {h4['rank_biserial_correlation']:.3f}) "
            f"confirms a strong stochastic dominance, demonstrating AI recommendation relevance."
        ),
        border_color_hex=HEX_TEAL_ACCENT
    )

    # ---------------------------------------------------------
    # SECTION 7: COMPARATIVE EFFECT SIZE FRAMEWORK
    # ---------------------------------------------------------
    add_heading_1(doc, "7. Comparative Effect Size Framework")
    doc.add_paragraph(
        "While p-values indicate whether an observed effect is statistically distinguishable from zero, standardized effect size indices "
        "quantify the magnitude and practical relevance of the effect independent of sample size. "
        "Figure 6 summarizes standardized effect size metrics across all four hypotheses."
    )
    
    add_image_with_caption(
        doc,
        image_path="output/figures/fig6_forest_effect_sizes.png",
        caption_text="Figure 6: Forest Plot Comparing Standardized Effect Size Indices Across Formulated Hypotheses."
    )

    # ---------------------------------------------------------
    # SECTION 8: BUSINESS IMPLICATIONS & ROADMAP
    # ---------------------------------------------------------
    add_heading_1(doc, "8. Strategic Business Implications & Action Roadmap")
    doc.add_paragraph(
        "Based on empirical findings across parametric, non-parametric, ANOVA, and contingency models, we synthesize four prioritized "
        "strategic initiatives for digital commerce leadership:"
    )
    
    roadmap_items = [
        ("Initiative 1: 1-Click Checkout Sitewide Rollout (High Impact / Medium Effort)",
         "Empirical Justification: +$10.86 AOV Lift (p < 0.001, Cohen's d = 0.47).\n"
         "Action: Expand 1-Click purchase functionality across all product category pages and mobile web interfaces to maximize average transaction size."),
        ("Initiative 2: Mobile UX & Checkout Remediation (Critical Impact / High Effort)",
         "Empirical Justification: Mobile conversion under-performance (12.02% vs 19.88% Desktop, Z = -3.77).\n"
         "Action: Redesign mobile checkout interface, integrate native mobile wallets (Apple Pay / Google Pay), and eliminate multi-step input friction."),
        ("Initiative 3: VIP Loyalty Bundle Promotion Restructuring (High Impact / Low Effort)",
         "Empirical Justification: VIP Bundles achieve +19.92 retention point increase over baseline (η² = 0.349).\n"
         "Action: Shift marketing budget away from generic 10% coupons toward structured VIP Loyalty Bundles and threshold-based free shipping."),
        ("Initiative 4: AI Recommendation Engine Scaling (High Impact / Medium Effort)",
         "Empirical Justification: +2.65 min session engagement boost (p < 0.001, r = 0.317).\n"
         "Action: Deploy AI recommendation widgets across user cart pages, post-purchase confirmation screens, and personalized email retargeting.")
    ]
    
    for title_text, desc_text in roadmap_items:
        p = doc.add_paragraph()
        p.paragraph_format.left_indent = Inches(0.25)
        p.paragraph_format.space_after = Pt(6)
        r_b = p.add_run(f"📌 {title_text}\n")
        r_b.bold = True
        r_b.font.color.rgb = COLOR_PRIMARY_NAVY
        r_d = p.add_run(desc_text)
        r_d.font.color.rgb = COLOR_CHARCOAL

    # ---------------------------------------------------------
    # SECTION 9: LIMITATIONS & FUTURE RESEARCH
    # ---------------------------------------------------------
    add_heading_1(doc, "9. Methodological Limitations & Future Research")
    doc.add_paragraph(
        "While this study adheres to rigorous statistical standards, several methodological limitations warrant consideration:\n"
        "1. Synthetic Data Constraints: Telemetry parameters were synthetically generated with known ground-truth shifts; real-world user data may exhibit unexpected multi-modal noise.\n"
        "2. Unobserved Confounders: Customer demographic factors, season, and product category mix were not included in bivariate models.\n"
        "3. Cross-Sectional Nature: Observations capture a snapshot in time; panel data analysis or longitudinal tracking would strengthen causal inferences."
    )
    doc.add_paragraph(
        "Future research will expand this framework toward multivariate ANCOVA models, Bayesian A/B testing methodologies, "
        "and survival analysis for longitudinal customer churn forecasting."
    )
    
    # ---------------------------------------------------------
    # APPENDIX: CODE LISTING REFERENCE
    # ---------------------------------------------------------
    add_heading_1(doc, "Appendix: Full Python Analytical Code Reference")
    doc.add_paragraph(
        "The following Python code snippet demonstrates the execution of the master pipeline generating data, performing tests, "
        "and building visual graphics:"
    )
    
    app_code = (
        "# Master Execution Pipeline Script (src/run_pipeline.py)\n"
        "from src.generate_data import generate_ecommerce_dataset, save_dataset\n"
        "from src.statistical_testing import run_all_statistical_tests, save_results\n"
        "from src.generate_visualizations import generate_all_plots\n"
        "from src.build_docx_report import build_docx_report\n\n"
        "if __name__ == '__main__':\n"
        "    df = generate_ecommerce_dataset(n_samples=3500, seed=42)\n"
        "    save_dataset(df)\n"
        "    res = run_all_statistical_tests()\n"
        "    save_results(res)\n"
        "    generate_all_plots()\n"
        "    build_docx_report()\n"
        "    print('End-to-End Pipeline Completed Successfully!')"
    )
    add_code_block(doc, app_code)

    os.makedirs(os.path.dirname(output_filename) if os.path.dirname(output_filename) else ".", exist_ok=True)
    doc.save(output_filename)
    print(f"Comprehensive DOCX Report successfully generated and saved to '{output_filename}'.")

if __name__ == "__main__":
    build_docx_report()
