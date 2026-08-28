"""
Master Execution Pipeline Script for Week 3 Assignment.
Orchestrates synthetic data generation, statistical hypothesis testing,
publication figure creation, and technical DOCX report compilation.
"""

import sys
import os

# Ensure project root is in Python path
sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), "..")))

from src.generate_data import generate_ecommerce_dataset, save_dataset
from src.statistical_testing import run_all_statistical_tests, save_results
from src.generate_visualizations import generate_all_plots
from src.build_docx_report import build_docx_report

def main():
    print("=" * 70)
    print("      WEEK 3: STATISTICAL ANALYSIS & HYPOTHESIS TESTING PIPELINE      ")
    print("=" * 70)
    
    # Step 1: Data Generation
    print("\n[Step 1/4] Generating Synthetic Telemetry Dataset (N=3,500)...")
    df = generate_ecommerce_dataset(n_samples=3500, seed=42)
    save_dataset(df, filepath="data/e_commerce_hypothesis_dataset.csv")
    
    # Step 2: Statistical Hypothesis Testing
    print("\n[Step 2/4] Executing Statistical Hypothesis Testing & Diagnostic Suite...")
    results = run_all_statistical_tests(filepath="data/e_commerce_hypothesis_dataset.csv")
    save_results(results, filepath="output/statistical_results.json")
    
    # Step 3: Visualization Generation
    print("\n[Step 3/4] Generating 300 DPI Publication-Grade Statistical Figures...")
    generate_all_plots(results_path="output/statistical_results.json", data_path="data/e_commerce_hypothesis_dataset.csv")
    
    # Step 4: DOCX Technical Report Compilation
    print("\n[Step 4/4] Assembling Technical DOCX Report ('Statistical_Analysis_and_Hypothesis_Testing_Report.docx')...")
    build_docx_report(
        results_path="output/statistical_results.json",
        output_filename="Statistical_Analysis_and_Hypothesis_Testing_Report.docx"
    )
    
    print("\n" + "=" * 70)
    print("   SUCCESS! PIPELINE COMPLETED END-TO-END WITHOUT ERRORS.   ")
    print("   Deliverable Report: Statistical_Analysis_and_Hypothesis_Testing_Report.docx")
    print("=" * 70)

if __name__ == "__main__":
    main()
