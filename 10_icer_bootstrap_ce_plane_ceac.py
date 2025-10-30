import pandas as pd
import numpy as np
from sklearn.utils import resample
import matplotlib.pyplot as plt
from scipy.stats import t

# Read Excel
file_path = "/Users/erinndhulster/Desktop/ANALYSES PAASWEEKEND/ICER_EASTER.xlsx"
df = pd.read_excel(file_path)
df.columns = df.columns.str.strip()  # remove trailing spaces in column names

# Compute QALY gain from QALY loss (relative to control mean loss)
mean_loss_control = df[df['randomization'] == 2]['QALY_loss'].mean()
df['QALY_gain'] = mean_loss_control - df['QALY_loss']

# Define subgroups
intervention = df[df['randomization'] == 1]
control = df[df['randomization'] == 2]

# --- 1) ICER & 95% CI (unadjusted) ---

def calculate_ICER(cost_int, cost_ctrl, effect_int, effect_ctrl):
    """Compute ICER = ΔCost / ΔEffect (effect framed as benefit)."""
    delta_cost = np.mean(cost_int) - np.mean(cost_ctrl)
    delta_effect = np.mean(effect_ctrl) - np.mean(effect_int)
    return delta_cost / delta_effect if delta_effect != 0 else np.nan

def bootstrap_ICER(df, outcome_column, n_iterations=1000, seed=42):
    """Bootstrap ICER distribution and return point estimate + percentile CI + draws."""
    np.random.seed(seed)
    icers = []
    for _ in range(n_iterations):
        boot = resample(df, replace=True)
        int_boot = boot[boot['randomization'] == 1]
        ctrl_boot = boot[boot['randomization'] == 2]
        try:
            ic = calculate_ICER(
                int_boot['total_costs'], ctrl_boot['total_costs'],
                int_boot[outcome_column], ctrl_boot[outcome_column]
            )
            icers.append(ic)
        except:
            continue
    icers = np.array(icers)
    icers = icers[~np.isnan(icers)]
    lower = np.percentile(icers, 2.5)
    upper = np.percentile(icers, 97.5)
    return calculate_ICER(
        intervention['total_costs'], control['total_costs'],
        intervention[outcome_column], control[outcome_column]
    ), (lower, upper), icers

def bootstrap_deltas(df, outcome_column, n_iterations=1000, seed=42):
    """Bootstrap incremental costs and effects (scaled per 1,000 patients)."""
    np.random.seed(seed)
    deltas = []
    for _ in range(n_iterations):
        boot = resample(df, replace=True)
        int_boot = boot[boot['randomization'] == 1]
        ctrl_boot = boot[boot['randomization'] == 2]
        d_cost = (np.mean(int_boot['total_costs']) - np.mean(ctrl_boot['total_costs'])) * 1000
        d_effect = (np.mean(ctrl_boot[outcome_column]) - np.mean(int_boot[outcome_column])) * 1000
        deltas.append((d_cost, d_effect))
    deltas = np.array(deltas)
    d_cost = (np.mean(intervention['total_costs']) - np.mean(control['total_costs'])) * 1000
    d_effect = (np.mean(control[outcome_column]) - np.mean(intervention[outcome_column])) * 1000
    return d_cost, d_effect, deltas

def plot_CE_plane(d_cost, d_eff, deltas, title, x_label):
    """Plot cost-effectiveness plane with bootstrap replicates and point estimate."""
    plt.figure(figsize=(6, 6))
    plt.axhline(0, color='gray', linestyle='--')
    plt.axvline(0, color='gray', linestyle='--')
    plt.scatter(deltas[:,1], deltas[:,0], color='blue', alpha=0.3, label='Bootstrap replicates')
    plt.scatter(d_eff, d_cost, color='red', label='Point estimate')
    plt.xlabel(f"{x_label} per 1000 patients")
    plt.ylabel("Difference in costs per 1000 patients (€)")
    plt.title("Cost-effectiveness plane\n" + title)
    plt.legend()
    plt.grid(True)
    plt.tight_layout()
    plt.show()
    # Quadrant counts (NE/SE/SW/NW)
    q1 = np.sum((deltas[:, 0] > 0) & (deltas[:, 1] > 0))
    q2 = np.sum((deltas[:, 0] < 0) & (deltas[:, 1] > 0))
    q3 = np.sum((deltas[:, 0] < 0) & (deltas[:, 1] < 0))
    q4 = np.sum((deltas[:, 0] > 0) & (deltas[:, 1] < 0))
    print(f"\nQuadrant counts for: {title}")
    print(f"➤ North-East (more costly & better): {q1} ({q1/len(deltas)*100:.1f}%)")
    print(f"➤ South-East (less costly & better): {q2} ({q2/len(deltas)*100:.1f}%) ✅")
    print(f"➤ South-West (less costly & worse): {q3} ({q3/len(deltas)*100:.1f}%)")
    print(f"➤ North-West (more costly & worse): {q4} ({q4/len(deltas)*100:.1f}%) ❌")

def plot_CEAC(deltas, title, x_label, max_wtp):
    """Plot CEAC from bootstrap net benefit across a WTP range."""
    wtp_values = np.linspace(0, max_wtp, 500)
    ceac_values = []
    for wtp in wtp_values:
        net_benefits = wtp * deltas[:,1] - deltas[:,0]
        ceac = np.mean(net_benefits > 0)
        ceac_values.append(ceac)
    plt.figure(figsize=(7, 5))
    plt.plot(wtp_values, ceac_values, label='CEAC', color='blue')
    plt.ylim(0, 1.05)
    plt.axhline(0.5, color='gray', linestyle='--')
    plt.xlabel(f"Willingness-to-pay per {x_label}, € (ceiling ratio)")
    plt.ylabel("Probability intervention is cost-effective")
    plt.title(f"Cost-Effectiveness Acceptability Curve\n{title}")
    plt.grid(True)
    plt.tight_layout()
    plt.show()

# --- 2) Fieller's confidence interval for the ICER ---

def fieller_ci(costs_int, costs_ctrl, effects_int, effects_ctrl, alpha=0.05):
    """
    Compute Fieller-based CI for the cost-effectiveness ratio (unadjusted).
    Assumes independent samples per arm; covariance is set to 0.
    """
    delta_c = np.mean(costs_int) - np.mean(costs_ctrl)
    delta_e = np.mean(effects_ctrl) - np.mean(effects_int)
    se_costs_int = np.std(costs_int, ddof=1) / np.sqrt(len(costs_int))
    se_costs_ctrl = np.std(costs_ctrl, ddof=1) / np.sqrt(len(costs_ctrl))
    se_effects_int = np.std(effects_int, ddof=1) / np.sqrt(len(effects_int))
    se_effects_ctrl = np.std(effects_ctrl, ddof=1) / np.sqrt(len(effects_ctrl))
    var_cost = se_costs_int**2 + se_costs_ctrl**2
    var_eff = se_effects_int**2 + se_effects_ctrl**2
    cov_ce = 0
    n_total = len(costs_int) + len(costs_ctrl)
    t_val = t.ppf(1 - alpha/2, df=n_total - 2)
    g = t_val**2 * var_eff
    numerator = delta_c * delta_e - g * cov_ce
    discriminant = numerator**2 - (delta_e**2 - g * var_eff) * (delta_c**2 - g * var_cost)
    if discriminant < 0:
        return np.nan, np.nan
    sqrt_disc = np.sqrt(discriminant)
    denom = delta_e**2 - g * var_eff
    lower = (numerator - sqrt_disc) / denom
    upper = (numerator + sqrt_disc) / denom
    return lower, upper

# --- 3) Results ---

# Antibiotic prescriptions avoided
icer_ab, ci_ab, dist_ab = bootstrap_ICER(df, 'antibiotics_prescribed')
fieller_ab = fieller_ci(intervention['total_costs'], control['total_costs'],
                        intervention['antibiotics_prescribed'], control['antibiotics_prescribed'])

# Hospital admissions avoided
icer_hosp, ci_hosp, dist_hosp = bootstrap_ICER(df, 'hospitalisations')
fieller_hosp = fieller_ci(intervention['total_costs'], control['total_costs'],
                          intervention['hospitalisations'], control['hospitalisations'])

# QALYs gained
icer_qaly, ci_qaly, dist_qaly = bootstrap_ICER(df, 'QALY_gain')
fieller_qaly = fieller_ci(intervention['total_costs'], control['total_costs'],
                          intervention['QALY_gain'], control['QALY_gain'])

# Print ICERs with bootstrap and Fieller CIs
print(f"ICER antibiotic avoidance: {icer_ab:.2f} EUR per avoided AB prescription")
print(f" 95% CI bootstrap: ({ci_ab[0]:.2f} - {ci_ab[1]:.2f}) | 95% CI Fieller: ({fieller_ab[0]:.2f} - {fieller_ab[1]:.2f})\n")
print(f"ICER hospital admission avoidance: {icer_hosp:.2f} EUR per avoided hospital admission")
print(f" 95% CI bootstrap: ({ci_hosp[0]:.2f} - {ci_hosp[1]:.2f}) | 95% CI Fieller: ({fieller_hosp[0]:.2f} - {fieller_hosp[1]:.2f})\n")
print(f"ICER QALY gain: {icer_qaly:.2f} EUR per QALY gained")
print(f" 95% CI bootstrap: ({ci_qaly[0]:.2f} - {ci_qaly[1]:.2f}) | 95% CI Fieller: ({fieller_qaly[0]:.2f} - {fieller_qaly[1]:.2f})\n")

# Visualisations: CE planes and CEACs
d_cost_ab, d_eff_ab, deltas_ab = bootstrap_deltas(df, 'antibiotics_prescribed')
plot_CE_plane(d_cost_ab, d_eff_ab, deltas_ab, "Antibiotic prescriptions avoided", "avoided antibiotic prescriptions")
plot_CEAC(deltas_ab, "Antibiotic prescriptions avoided", "avoided antibiotic prescription", max_wtp=1000)

d_cost_hosp, d_eff_hosp, deltas_hosp = bootstrap_deltas(df, 'hospitalisations')
plot_CE_plane(d_cost_hosp, d_eff_hosp, deltas_hosp, "Hospital admissions avoided", "avoided hospital admissions")
plot_CEAC(deltas_hosp, "Hospital admissions avoided", "avoided hospital admission", max_wtp=10000)

d_cost_qaly, d_eff_qaly, deltas_qaly = bootstrap_deltas(df, 'QALY_gain')
plot_CE_plane(d_cost_qaly, d_eff_qaly, deltas_qaly, "QALYs gained", "QALY gained")
plot_CEAC(deltas_qaly, "QALYs gained", "QALY gained", max_wtp=500000)

def calculate_incremental_results(df, outcome_column, n_iterations=1000, seed=42):
    """Compute incremental costs and effects with 95% bootstrap CIs (per 1,000 patients)."""
    np.random.seed(seed)

    # Point estimates
    delta_cost = (np.mean(intervention['total_costs']) - np.mean(control['total_costs'])) * 1000
    delta_effect = (np.mean(control[outcome_column]) - np.mean(intervention[outcome_column])) * 1000

    # Bootstrap draws
    boot_delta_costs = []
    boot_delta_effects = []

    for _ in range(n_iterations):
        boot = resample(df, replace=True)
        int_boot = boot[boot['randomization'] == 1]
        ctrl_boot = boot[boot['randomization'] == 2]

        d_cost = (np.mean(int_boot['total_costs']) - np.mean(ctrl_boot['total_costs'])) * 1000
        d_effect = (np.mean(ctrl_boot[outcome_column]) - np.mean(int_boot[outcome_column])) * 1000

        boot_delta_costs.append(d_cost)
        boot_delta_effects.append(d_effect)

    # Percentile CIs
    cost_ci = np.percentile(boot_delta_costs, [2.5, 97.5])
    effect_ci = np.percentile(boot_delta_effects, [2.5, 97.5])

    return {
        'Incremental cost': delta_cost,
        'Incremental cost CI': cost_ci,
        'Incremental effect': delta_effect,
        'Incremental effect CI': effect_ci
    }

# Apply to all outcomes
print("\n=== Incremental results with 95% confidence intervals ===")

# Antibiotic avoidance
ab_results = calculate_incremental_results(df, 'antibiotics_prescribed')
print(f"\nAntibiotic prescriptions avoided:")
print(
    f"Incremental cost (95% CI): {ab_results['Incremental cost']:.2f} € ({ab_results['Incremental cost CI'][0]:.2f} - {ab_results['Incremental cost CI'][1]:.2f})")
print(
    f"Incremental effect (95% CI): {ab_results['Incremental effect']:.2f} prescriptions avoided ({ab_results['Incremental effect CI'][0]:.2f} - {ab_results['Incremental effect CI'][1]:.2f})")

# Hospital admission avoidance
hosp_results = calculate_incremental_results(df, 'hospitalisations')
print(f"\nHospital admissions avoided:")
print(
    f"Incremental cost (95% CI): {hosp_results['Incremental cost']:.2f} € ({hosp_results['Incremental cost CI'][0]:.2f} - {hosp_results['Incremental cost CI'][1]:.2f})")
print(
    f"Incremental effect (95% CI): {hosp_results['Incremental effect']:.2f} admissions avoided ({hosp_results['Incremental effect CI'][0]:.2f} - {hosp_results['Incremental effect CI'][1]:.2f})")

# QALY gained
qaly_results = calculate_incremental_results(df, 'QALY_gain')
print(f"\nQALYs gained:")
print(
    f"Incremental cost (95% CI): {qaly_results['Incremental cost']:.2f} € ({qaly_results['Incremental cost CI'][0]:.2f} - {qaly_results['Incremental cost CI'][1]:.2f})")
print(
    f"Incremental effect (95% CI): {qaly_results['Incremental effect']:.4f} QALYs gained ({qaly_results['Incremental effect CI'][0]:.4f} - {qaly_results['Incremental effect CI'][1]:.4f})")
