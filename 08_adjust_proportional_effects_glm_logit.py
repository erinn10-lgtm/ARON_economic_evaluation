import pandas as pd
import numpy as np
import statsmodels.api as sm
import statsmodels.formula.api as smf

# === 1. Load data ===
input_path = "/Users/erinndhulster/Desktop/Source adjustment proportions.xlsx"
df = pd.read_excel(input_path)

# Set categorical variables correctly
df['gender'] = df['gender'].astype('category')
df['randomization_group'] = df['randomization_group'].astype('category')
df['bas_sev'] = df['bas_sev'].astype('category')

# Drop rows with missing values in model variables
model_vars = ['AB_prescribed', 'age', 'gender', 'bas_sev', 'bas_ill', 'randomization_group']
df_clean = df.dropna(subset=model_vars).copy()

# === 2. Full logistic regression model ===
formula_full = "AB_prescribed ~ age + C(gender) + C(bas_sev) + bas_ill + C(randomization_group)"
glm_full = smf.glm(formula=formula_full, data=df_clean, family=sm.families.Binomial())
result_full = glm_full.fit()

# === 3. Wald-test-based selection ===
terms_to_check = {
    "age": ["age"],
    "bas_ill": ["bas_ill"],
    "gender": [col for col in result_full.pvalues.index if "C(gender)" in col],
    "bas_sev": [col for col in result_full.pvalues.index if "C(bas_sev)" in col],
    "randomization_group": [col for col in result_full.pvalues.index if "C(randomization_group)" in col],
}

significant_terms = []
for term, cols in terms_to_check.items():
    pvals = result_full.pvalues[cols]
    if (pvals < 0.05).any():
        significant_terms.append(term)

# Build final formula
if not significant_terms:
    print("⚠️ No significant covariates found. Using intercept-only model.")
    formula_selected = "AB_prescribed ~ 1"
else:
    formula_selected = "AB_prescribed ~ " + " + ".join(
        [f"C({t})" if t in ['gender', 'bas_sev', 'randomization_group'] else t for t in significant_terms]
    )
print("Model after Wald-test selection:", formula_selected)

# === 4. Final logistic regression model ===
glm_final = smf.glm(formula=formula_selected, data=df_clean, family=sm.families.Binomial())
result_final = glm_final.fit()

# === 5. Add predicted (adjusted) probability ===
df_clean['adjusted_prob_AB_prescribed'] = result_final.predict()

# === 6. Export to Excel ===
output_path = "/Users/erinndhulster/Desktop/Adjusted_AB_prescribed.xlsx"
df_clean[['patient_id', 'adjusted_prob_AB_prescribed']].to_excel(output_path, index=False)

print("✅ New Excel saved as 'Adjusted_AB_prescribed.xlsx'")
