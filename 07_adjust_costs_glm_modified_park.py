import pandas as pd
import numpy as np
import statsmodels.api as sm
from statsmodels.formula.api import glm
from statsmodels.genmod.families import Gaussian, Poisson, Gamma, Tweedie
import os

# Load Excel file
bestandspad = os.path.expanduser("~/Desktop/Adjusted_1april.xlsx")
df = pd.read_excel(bestandspad)

# Drop rows with missing values required for modelling
df = df.dropna(subset=['Costs', 'age', 'gender', 'severity', 'symptom_duration', 'randomization_group', 'practice', 'patient_id'])

# Step 1: Aggregate to patient level (mean cost over 30 days)
df_patient = df.groupby('patient_id').agg({
    'Costs': 'mean',
    'age': 'first',
    'gender': 'first',
    'severity': 'first',
    'symptom_duration': 'first',
    'randomization_group': 'first',
    'practice': 'first'
}).reset_index()

# Modified Park test – step 1: OLS prediction
ols_model = sm.OLS(df_patient['Costs'], sm.add_constant(df_patient[['age', 'gender', 'severity', 'symptom_duration', 'randomization_group']])).fit()
df_patient['predicted'] = ols_model.predict()

# Compute logs of residuals and predictions – with basic NA/inf handling
residuals = df_patient['Costs'] - df_patient['predicted']
df_patient['log_resid_sq'] = np.log(residuals**2)
df_patient['log_pred'] = np.log(df_patient['predicted'])

# Improvement: remove inf and NaN before Park test
df_park = df_patient[['log_resid_sq', 'log_pred']].replace([np.inf, -np.inf], np.nan).dropna()

# Modified Park regression
park_model = sm.OLS(df_park['log_resid_sq'], sm.add_constant(df_park['log_pred'])).fit()
theta = park_model.params['log_pred']
print(f"Modified Park test theta: {theta:.2f}")

# Choose GLM family based on theta
if theta < 1:
    family = Gaussian()
elif 1 <= theta < 2:
    family = Poisson()
elif 2 <= theta < 3:
    family = Gamma()
else:
    family = Tweedie(var_power=theta)

# Initial GLM model
formula = 'Costs ~ age + gender + severity + symptom_duration + randomization_group'
glm_model = glm(formula=formula, data=df_patient, family=family).fit()

# Wald-based variable selection
wald_pvalues = glm_model.pvalues.drop('Intercept')
significant_vars = wald_pvalues[wald_pvalues < 0.05].index.tolist()

# Final model formula
final_formula = 'Costs ~ ' + ' + '.join(significant_vars)
final_model = glm(formula=final_formula, data=df_patient, family=family).fit(
    cov_type='cluster', cov_kwds={'groups': df_patient['practice']}
)

print(final_model.summary())

# Compute adjusted marginal mean costs per randomisation group (with SE)
group_means = []
for group in df_patient['randomization_group'].unique():
    temp = df_patient.copy()
    temp['randomization_group'] = group
    pred = final_model.get_prediction(temp)
    mean = pred.predicted_mean.mean()
    se = pred.se_mean.mean()
    group_means.append((group, mean, se))

print("\nAdjusted mean cost per patient by randomisation group:")
for group, mean, se in group_means:
    print(f"Group {group}: €{mean:.2f} (SE: {se:.2f})")
