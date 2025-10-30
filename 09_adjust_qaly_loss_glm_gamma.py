import pandas as pd
import numpy as np
import statsmodels.api as sm
import statsmodels.formula.api as smf

# === 1. Load data ===
input_path = "/Users/erinndhulster/Desktop/Source adjustment qalys.xlsx"
df = pd.read_excel(input_path)

# Set categorical variables
df['gender'] = df['gender'].astype('category')
df['randomization_group'] = df['randomization_group'].astype('category')
df['bas_sev'] = df['bas_sev'].astype('category')

# Drop rows with missing values in model variables
model_vars = ['qaly_loss_1m', 'age', 'gender', 'bas_sev', 'bas_ill', 'randomization_group']
df_clean = df.dropna(subset=model_vars).copy()

# === 2. Modified Park test ===
formula_full = "qaly_loss_1m ~ age + C(gender) + C(bas_sev) + bas_ill + C(randomization_group)"
glm_temp = smf.glm(formula=formula_full, data=df_clean, family=sm.families.Gaussian(sm.families.links.log()))
result_temp = glm_temp.fit()

mu = result_temp.fittedvalues
resid_sq = (df_clean['qaly_loss_1m'] - mu) ** 2
df_park = pd.DataFrame({
    "log_resid_sq": np.log(resid_sq + 1e-8),
    "log_mu": np.log(mu + 1e-8)
})
park_model = smf.ols("log_resid_sq ~ log_mu", data=df_park).fit()
lambda_estimate = park_model.params["log_mu"]
print(f"Estimated lambda (λ) for Modified Park test: {lambda_estimate:.3f}")

# === 3. Initial GLM fit (for Wald selection) ===
glm_full = smf.glm(formula=formula_full, data=df_clean, family=sm.families.Gamma(sm.families.links.Log()))
result_full = glm_full.fit()

# === 4. Wald-based selection ===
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
    formula_selected = "qaly_loss_1m ~ 1"
else:
    formula_selected = "qaly_loss_1m ~ " + " + ".join(
        [f"C({t})" if t in ['gender', 'bas_sev', 'randomization_group'] else t for t in significant_terms]
    )
print("Model after Wald selection:", formula_selected)

# === 5. Final GLM ===
glm_final = smf.glm(formula=formula_selected, data=df_clean, family=sm.families.Gamma(sm.families.links.Log()))
result_final = glm_final.fit()

# === 6. Add predictions ===
df_clean['adjusted_qaly_loss_1m'] = result_final.predict()

# === 7. Export to Excel ===
output_path = "/Users/erinndhulster/Desktop/Adjusted_qaly_loss_1m.xlsx"
df_clean[['patient_id', 'adjusted_qaly_loss_1m']].to_excel(output_path, index=False)

print("✅ New Excel saved as 'Adjusted_qaly_loss_1m.xlsx'")
