# Clinical Risk Analysis and Disease Intelligence

## Project Overview

This module performs community-level clinical disease analysis using integrated US healthcare and Social Determinants of Health (SDOH) data.

The analysis focuses on four major diseases:

- Diabetes
- Hypertension
- Cardiovascular Disease
- COPD

## Objectives

- Analyze disease prevalence across US communities.
- Compare disease distribution using age-adjusted prevalence.
- Calculate relative community-level clinical risk scores.
- Identify communities with multiple high-prevalence diseases.
- Generate visualizations to support healthcare intervention prioritization.

## Methodology

### 1. Clinical Data Preprocessing
Loads the integrated government dataset and prepares disease prevalence indicators.

### 2. Disease Analysis
Calculates mean, minimum and maximum prevalence for each disease.

### 3. Clinical Risk Scoring
Each disease receives an equal weight of 25%.

Disease-specific percentile scores are averaged to calculate a combined score from 0–100.

Communities are categorized as Low, Medium or High based on relative score thirds.

### 4. Multiple Disease Burden Analysis
Identifies communities where multiple diseases have prevalence at or above their respective 75th percentile.

### 5. Disease Comparison
Compares prevalence statistics across the four diseases.

### 6. Visualization
Generates charts showing disease prevalence and community risk distributions.

## Technologies Used

- Python
- Pandas
- NumPy
- Matplotlib

## Project Structure

```text
haritha-clinical/
├── clinical_preprocessing.py
├── disease_analysis.py
├── clinical_risk_scoring.py
├── multi_disease_analysis.py
├── disease_comparison.py
├── clinical_visualizations.py
├── main.py
├── README.md
└── outputs/
```

## Output Files

- cleaned_clinical_data.csv
- disease_summary.csv
- clinical_risk_output.csv
- multi_disease_analysis.csv
- disease_comparison.csv
- disease_comparison.png
- risk_category_distribution.png
- clinical_risk_distribution.png
- disease_prevalence_comparison.png

## Important Limitation

This project performs community-level analysis using population prevalence estimates. It does not diagnose individuals or predict individual patient outcomes.

The risk scores represent relative community rankings and should not be interpreted as medical diagnoses.

## Conclusion

The module provides a structured approach to understanding disease burden across US communities and identifying areas that may benefit from targeted healthcare interventions.