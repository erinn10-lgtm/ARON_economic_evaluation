import pandas as pd
import numpy as np
from scipy import stats

# Load the Excel file from your desktop
bestandspad = '/Users/erinndhulster/Desktop/Productivity.xlsx'
df = pd.read_excel(bestandspad)

# Check column names
print(df.columns)

# Split data into intervention and control groups
group_intervention = df[df['C_I'] == 'intervention']['Productivity loss']
group_control = df[df['C_I'] == 'control']['Productivity loss']

# Sample sizes
n_intervention = group_intervention.count()
n_control = group_control.count()

# Means and standard errors
mean_intervention = group_intervention.mean()
se_intervention = group_intervention.std(ddof=1) / np.sqrt(n_intervention)

mean_control = group_control.mean()
se_control = group_control.std(ddof=1) / np.sqrt(n_control)

# Difference in means
mean_diff = mean_intervention - mean_control

# Standard error of the difference
se_diff = np.sqrt(
    (group_intervention.var(ddof=1) / n_intervention) +
    (group_control.var(ddof=1) / n_control)
)

# 95% confidence interval
ci_low = mean_diff - 1.96 * se_diff
ci_high = mean_diff + 1.96 * se_diff

# Print results
print(f"Intervention group (n = {n_intervention}): Mean = {mean_intervention:.2f}, SE = {se_intervention:.2f}")
print(f"Control group (n = {n_control}): Mean = {mean_control:.2f}, SE = {se_control:.2f}")
print(f"Adjusted Δ Costs† = {mean_diff:.2f} (95% CI: {ci_low:.2f} to {ci_high:.2f})")
