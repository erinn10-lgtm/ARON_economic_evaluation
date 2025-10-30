import pandas as pd

# Read input file
bestandspad = "/Users/erinndhulster/Desktop/Source/All_DB_merged_ARON_sourcedata.csv"
df = pd.read_csv(bestandspad)

# Value adjustments based on expert advice

# Based on advice from Thomas Struyf and Jan Verbakel
df.loc[df['SS00020_tech_prov'] == 201250, 'SS00050_tech_prov'] = 1
df.loc[df['SS00020_tech_prov'] == 373811, 'SS00050_tech_prov'] = 1
df.loc[df['SS00020_tech_prov'] == 373833, 'SS00050_tech_prov'] = 1
df.loc[df['SS00020_tech_prov'] == 374474, 'SS00050_tech_prov'] = 1

# Based on advice from David Bos and Jan Verbakel
df.loc[df['SS00020_tech_prov'] == 567136, 'SS00050_tech_prov'] = 1
df.loc[df['SS00020_tech_prov'] == 701013, 'SS00050_tech_prov'] = 1
df.loc[df['SS00020_tech_prov'] == 713311, 'SS00050_tech_prov'] = 1

# Based on advice from Jan Verbakel and Johan
hosp_med_ids = [
    743963, 3734886, 428474, 2565950, 7108921, 42150, 42887,
    3007960, 613935, 2107423, 2410447, 2883031, 3913027, 1112598,
    50435, 50369, 1690809, 713438, 787564, 1563295, 737775,
    735001, 727594, 785469, 2721694
]
df.loc[df['SS00135_hosp_med'].isin(hosp_med_ids), 'SS00050_hosp_med'] = 1  # advice Jan Verbakel & Johan

# Hospital medication adjustments (based on advice from Jan Verbakel & Johan)

# SS00135_hosp_med = 1571314 with categorical thresholds by value
mask = df['SS00135_hosp_med'] == 1571314
df.loc[mask & (df['SS00050_hosp_med'] <= 90), 'SS00050_hosp_med'] = 1
df.loc[mask & (df['SS00050_hosp_med'] > 90) & (df['SS00050_hosp_med'] <= 180), 'SS00050_hosp_med'] = 2
df.loc[mask & (df['SS00050_hosp_med'] > 180) & (df['SS00050_hosp_med'] <= 300), 'SS00050_hosp_med'] = 3

# SS00135_hosp_med = 706838 → set value to 4
df.loc[df['SS00135_hosp_med'] == 706838, 'SS00050_hosp_med'] = 4

# SS00135_hosp_med = 2107423 → set value to 0.2
df.loc[df['SS00135_hosp_med'] == 2107423, 'SS00050_hosp_med'] = 0.2  # overrides earlier rule, per advice

# SS00135_hosp_med = 2335008 and SS00050_hosp_med = 20 → set to 0.2
df.loc[(df['SS00135_hosp_med'] == 2335008) & (df['SS00050_hosp_med'] == 20), 'SS00050_hosp_med'] = 0.2

# SS00135_hosp_med = 746792 → divide value by 100
mask = df['SS00135_hosp_med'] == 746792
df.loc[mask, 'SS00050_hosp_med'] = df.loc[mask, 'SS00050_hosp_med'] / 100

# SS00135_hosp_med = 2547925 with specific recodes
df.loc[(df['SS00135_hosp_med'] == 2547925) & (df['SS00050_hosp_med'] == 6), 'SS00050_hosp_med'] = 1
df.loc[(df['SS00135_hosp_med'] == 2547925) & (df['SS00050_hosp_med'] == 40), 'SS00050_hosp_med'] = 40 / 200
df.loc[(df['SS00135_hosp_med'] == 2547925) & (df['SS00050_hosp_med'] == 80), 'SS00050_hosp_med'] = 80 / 200

# SS00135_hosp_med = 2556264 with specific recodes
df.loc[(df['SS00135_hosp_med'] == 2556264) & (df['SS00050_hosp_med'] == 40), 'SS00050_hosp_med'] = 40 / 200
df.loc[(df['SS00135_hosp_med'] == 2556264) & (df['SS00050_hosp_med'] == 80), 'SS00050_hosp_med'] = 80 / 200

# Save adjusted file
outputpad = "/Users/erinndhulster/Desktop/Source/all_DB_merged_ARON_adjusted.csv"
df.to_csv(outputpad, index=False)
