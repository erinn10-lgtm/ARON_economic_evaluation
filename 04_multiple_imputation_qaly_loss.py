import pandas as pd
from statsmodels.imputation import mice
import os

# File and folder paths
file_path = "/Users/erinndhulster/Desktop/Te imputeren.xlsx"
output_folder = "/Users/erinndhulster/Desktop/Geïmputeerde bestanden"

# Ensure output folder exists
os.makedirs(output_folder, exist_ok=True)

# Read dataset
df = pd.read_excel(file_path)

# Columns included for imputation: only qaly_loss is imputed
cols_for_imputation = ['qaly_loss', 'randomization_group', 'age', 'gender',
                       'decision_tree', 'severity', 'antibiotic', 'hospitalized', 'Days_FCR']

# Create subset with relevant columns
df_for_imputation = df[cols_for_imputation].copy()

# Handle missing categories
df_for_imputation['decision_tree'] = df_for_imputation['decision_tree'].fillna(0).astype(int)

# Convert categorical variables to numeric codes
df_for_imputation['randomization_group'] = df_for_imputation['randomization_group'].astype('category').cat.codes
df_for_imputation['gender'] = df_for_imputation['gender'].astype('category').cat.codes
df_for_imputation['severity'] = df_for_imputation['severity'].astype('category').cat.codes
df_for_imputation['antibiotic'] = df_for_imputation['antibiotic'].astype('category').cat.codes
df_for_imputation['hospitalized'] = df_for_imputation['hospitalized'].astype('category').cat.codes

# Perform 20 imputations
for i in range(20):
    mice_imputer = mice.MICEData(df_for_imputation)
    mice_imputer.update_all(5)  # number of iterations per imputation

    imputed_data = mice_imputer.data

    # Replace imputed qaly_loss values back into the original dataframe
    df['qaly_loss'] = imputed_data['qaly_loss']

    # Save each imputed dataset as a separate Excel file
    df.to_excel(f"{output_folder}/imputed_data_{i + 1}.xlsx", index=False)

print("20 imputed datasets have been saved in the folder 'Geïmputeerde bestanden' on your desktop.")
