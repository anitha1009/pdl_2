
from clinical_preprocessing import load_clinical_data, prepare_clinical_data
from disease_analysis import analyze_diseases
from clinical_risk_scoring import calculate_clinical_risk
from multi_disease_analysis import analyze_multiple_diseases
from disease_comparison import compare_diseases
from clinical_visualizations import generate_visualizations


def main():
    print("\n========== CLINICAL ANALYSIS STARTED ==========\n")

    print("Step 1: Clinical preprocessing")
    data = load_clinical_data()
    prepare_clinical_data(data)

    print("\nStep 2: Disease analysis")
    analyze_diseases()

    print("\nStep 3: Clinical risk scoring")
    calculate_clinical_risk()

    print("\nStep 4: Multiple disease burden analysis")
    analyze_multiple_diseases()

    print("\nStep 5: Disease comparison")
    compare_diseases()

    print("\nStep 6: Clinical visualizations")
    generate_visualizations()

    print("\n========== ALL ANALYSIS COMPLETED ==========")


if __name__ == "__main__":
    main()
