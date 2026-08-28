"""
Data Generation Engine for Week 3 Statistical Analysis & Hypothesis Testing.
Generates a synthetic e-commerce telemetry dataset (N=3,500) with realistic 
parametric and non-parametric distributions, embedded ground-truth effect sizes,
and exact seed control for complete scientific reproducibility.
"""

import os
import numpy as np
import pandas as pd

def generate_ecommerce_dataset(n_samples: int = 3500, seed: int = 42) -> pd.DataFrame:
    """
    Generates synthetic e-commerce behavioral data for hypothesis testing.
    
    Parameters:
        n_samples (int): Total number of customer session records (default 3,500).
        seed (int): Random seed for reproducibility (default 42).
        
    Returns:
        pd.DataFrame: Formatted DataFrame ready for statistical analysis.
    """
    np.random.seed(seed)
    
    # 1. Customer Identifiers
    customer_ids = [f"CUST-{10000 + i}" for i in range(n_samples)]
    
    # 2. Hypothesis 1 Variable: Checkout Method & Order Value (Parametric t-test)
    # 50% Standard, 50% 1-Click
    checkout_method = np.random.choice(["Standard Checkout", "1-Click Checkout"], size=n_samples, p=[0.5, 0.5])
    
    # Order values ($): Standard N(85, 22^2), 1-Click N(95.5, 24^2) -> Cohen's d ~ 0.456
    order_value = np.zeros(n_samples)
    mask_1click = (checkout_method == "1-Click Checkout")
    mask_standard = ~mask_1click
    
    order_value[mask_standard] = np.random.normal(loc=85.0, scale=22.0, size=mask_standard.sum())
    order_value[mask_1click] = np.random.normal(loc=95.5, scale=24.0, size=mask_1click.sum())
    order_value = np.clip(order_value, a_min=12.50, a_max=None) # Ensure positive values
    
    # 3. Hypothesis 2 Variable: Promotional Tier & Retention Score (One-Way ANOVA)
    tiers = ["Control (No Discount)", "10% Coupon", "Free Shipping", "VIP Loyalty Bundle"]
    promotion_tier = np.random.choice(tiers, size=n_samples, p=[0.25, 0.25, 0.25, 0.25])
    
    retention_score = np.zeros(n_samples)
    tier_means = {
        "Control (No Discount)": 52.0,
        "10% Coupon": 58.5,
        "Free Shipping": 64.2,
        "VIP Loyalty Bundle": 71.8
    }
    tier_stds = {
        "Control (No Discount)": 10.1,
        "10% Coupon": 10.4,
        "Free Shipping": 9.8,
        "VIP Loyalty Bundle": 10.3
    }
    
    for t in tiers:
        mask_t = (promotion_tier == t)
        retention_score[mask_t] = np.random.normal(loc=tier_means[t], scale=tier_stds[t], size=mask_t.sum())
    
    retention_score = np.clip(retention_score, a_min=0.0, a_max=100.0)
    
    # 4. Hypothesis 3 Variable: Device Type & Conversion Status (Chi-Square Independence)
    devices = ["Mobile", "Desktop", "Tablet"]
    device_type = np.random.choice(devices, size=n_samples, p=[0.45, 0.40, 0.15])
    
    # Conversion probability conditional on device type
    conv_probs = {
        "Desktop": 0.185,
        "Mobile": 0.112,
        "Tablet": 0.140
    }
    
    conversion_status = np.zeros(n_samples, dtype=object)
    for dev in devices:
        mask_d = (device_type == dev)
        n_dev = mask_d.sum()
        converted = np.random.binomial(n=1, p=conv_probs[dev], size=n_dev)
        conversion_status[mask_d] = np.where(converted == 1, "Converted", "Abandoned")
        
    # 5. Hypothesis 4 Variable: Recommendation Engine & Session Duration (Mann-Whitney U)
    rec_engine = np.random.choice(["Standard Recs", "AI-Personalized Recs"], size=n_samples, p=[0.5, 0.5])
    
    session_duration = np.zeros(n_samples)
    mask_ai = (rec_engine == "AI-Personalized Recs")
    mask_std_rec = ~mask_ai
    
    # Skewed Log-Normal distribution
    # Standard: log-mean 1.80 (median ~6.05 min)
    # AI: log-mean 2.15 (median ~8.58 min)
    session_duration[mask_std_rec] = np.random.lognormal(mean=1.80, sigma=0.60, size=mask_std_rec.sum())
    session_duration[mask_ai] = np.random.lognormal(mean=2.15, sigma=0.62, size=mask_ai.sum())
    session_duration = np.round(session_duration, 2)
    
    # Create DataFrame
    df = pd.DataFrame({
        "customer_id": customer_ids,
        "checkout_method": checkout_method,
        "order_value": np.round(order_value, 2),
        "promotion_tier": promotion_tier,
        "retention_score": np.round(retention_score, 2),
        "device_type": device_type,
        "conversion_status": conversion_status,
        "rec_engine": rec_engine,
        "session_duration_min": session_duration
    })
    
    return df

def save_dataset(df: pd.DataFrame, filepath: str = "data/e_commerce_hypothesis_dataset.csv"):
    """Saves the DataFrame to a CSV file."""
    os.makedirs(os.path.dirname(filepath), exist_ok=True)
    df.to_csv(filepath, index=False)
    print(f"Dataset successfully created and saved to '{filepath}' with {len(df)} records.")

if __name__ == "__main__":
    df = generate_ecommerce_dataset()
    save_dataset(df)
