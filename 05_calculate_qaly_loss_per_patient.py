import pandas as pd

# 1. Path to the Excel file on your desktop
file_path = '/Users/erinndhulster/Desktop/app data.xlsx'

# 2. Read Excel file
df = pd.read_excel(file_path)

# 3. Check and clean column names
df.columns = [col.strip() for col in df.columns]  # remove spaces
assert set(['patient_id', 'Day', 'UTILITY']).issubset(df.columns), "Column names are incorrect"

# 4. Function to calculate QALY loss per patient
def calculate_qaly_loss(group):
    total_days = group.shape[0]
    total_utility = group['UTILITY'].sum()
    qaly = total_utility / 365
    max_qaly = total_days / 365
    qaly_loss = max_qaly - qaly
    perfect_days_lost = qaly_loss * 365
    return pd.Series({
        'QALY_loss': round(qaly_loss, 5),
        'perfect_days_lost': round(perfect_days_lost, 2)
    })

# 5. Apply function to each patient
result = df.groupby('patient_id').apply(calculate_qaly_loss).reset_index()

# 6. Save results to a new Excel file
output_path = '/Users/erinndhulster/Desktop/qaly_loss_per_patient.xlsx'
result.to_excel(output_path, index=False)

print("✅ Done! Results saved to:", output_path)
