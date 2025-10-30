# ARON_economic_evaluation
Python scripts supporting the economic evaluation of the ARON trial, a primary-care antibiotic stewardship intervention for acutely ill children. Includes data cleaning, costing, QALY preparation, GLM analyses, and cost-effectiveness modelling.

01_data_cleaning.py

Recodes administrative procedure and hospital-medication fields into standardized costing indicators based on predefined, expert-validated rules. Input: All_DB_merged_ARON_sourcedata.csv. Output: all_DB_merged_ARON_adjusted.csv. Run before imputation and GLM analyses to ensure consistent cost subcategories. Rules implement deterministic mappings (e.g., setting SS00050_tech_prov to 1 for specific procedure IDs; rescaling or categorizing SS00050_hosp_medfor selected hospital medication codes).

02_preprocess_qaly_utilities_dayminus1.py

Prepares daily EQ-5D-Y utility data for QALY calculation. Adds a day −1 observation per patient by extrapolating from the first two utility values and removes trailing days with perfect health (UTILITY = 1.0).

03_interpolate_missing_utilities.py

Performs linear interpolation of missing EQ-5D-Y utility values for each patient and highlights the imputed cells in orange within the output Excel file. 

04_multiple_imputation_qaly_loss.py

Performs multiple imputation (MICE) for missing QALY loss values using baseline and outcome covariates (age, gender, severity, antibiotic use, hospitalization, etc.). Generates 20 imputed datasets saved separately for later pooling of results in cost-effectiveness analysis.

05_calculate_qaly_loss_per_patient.py

Computes individual QALY loss for each patient using daily EQ-5D-Y utility scores. Sums utilities over observed days, converts to QALYs, and calculates the equivalent number of perfect health days lost.


06_productivity_loss_estimation.py

Calculates mean productivity losses (parental absenteeism) for intervention and control groups. Estimates group means, standard errors, mean difference, and 95% confidence interval. Input: Productivity.xlsx with columns for group allocation (C_I) and productivity loss (hours or euros).

07_adjust_costs_glm_modified_park.py

Aggregates 30-day costs to patient level, selects the appropriate GLM family via the Modified Park test, fits a cost model with covariates, performs Wald-based variable selection, uses cluster-robust SEs at practice level, and computes adjusted marginal mean costs by randomisation arm.

08_adjust_proportional_effects_glm_logit.py

Fits a logistic GLM to estimate adjusted probabilities of antibiotic prescribing (AB_prescribed) and hospitalizations (Hosp). Starts with a full model, performs Wald-based term selection (age, gender, baseline severity/illness, randomisation group), refits the final model, and exports per-patient adjusted probabilities.

09_adjust_qaly_loss_glm_gamma.py

Models 30-day QALY loss using a GLM with Gamma family and log link. Runs a Modified Park test to justify the variance function, performs Wald-based term selection (age, gender, baseline severity/illness, randomisation group), refits the final model, and exports per-patient adjusted QALY loss.

10_icer_bootstrap_ce_plane_ceac.py

Computes ICERs with bootstrap CIs, then generates cost-effectiveness planes and CEACs for three outcomes (antibiotic prescriptions avoided, hospital admissions avoided, QALYs gained). Also reports incremental costs/effects with 95% CIs (per 1,000 patients). 
