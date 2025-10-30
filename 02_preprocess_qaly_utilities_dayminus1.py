import pandas as pd
from datetime import timedelta

# Path to the Excel file
pad = '/Users/erinndhulster/Desktop/ANALYSES PAASWEEKEND/QALY loss completed.xlsx'

# Read the data
df = pd.read_excel(pad)
df.columns = df.columns.str.strip()
df['app_date'] = pd.to_datetime(df['app_date'])

# Add day −1 rows
new_rows = []

for record_id, group in df.groupby('record_id'):
    group = group.sort_values('app_date')
    first = group.iloc[0]

    # Estimate utility on the day before the first entry
    if len(group) >= 2:
        second = group.iloc[1]
        diff = second['UTILITY'] - first['UTILITY']
        est_util = first['UTILITY'] - diff
    else:
        est_util = first['UTILITY']

    new_rows.append({
        'record_id': record_id,
        'app_date': first['app_date'] - timedelta(days=1),
        'UTILITY': max(0, est_util)
    })

df_new = pd.concat([df, pd.DataFrame(new_rows)], ignore_index=True)
df_new = df_new.sort_values(['record_id', 'app_date'])

# 🔻 Remove consecutive trailing 1.0 values per patient
filtered_rows = []

for record_id, group in df_new.groupby('record_id'):
    group = group.sort_values('app_date', ascending=True).reset_index(drop=True)

    # Find the index of the last non-1 value (from the end)
    last_index_keep = len(group)
    for i in range(len(group) - 1, -1, -1):
        if group.loc[i, 'UTILITY'] < 1:
            last_index_keep = i + 1
            break

    # Keep all rows up to the last non-1, or all if no trailing 1s
    filtered_rows.append(group.iloc[:last_index_keep])

# Combine all groups
df_filtered = pd.concat(filtered_rows, ignore_index=True)

# Save to Excel
output_path = '/Users/erinndhulster/Desktop/ANALYSES PAASWEEKEND/QALYs_zonder_1.xlsx'
df_filtered.to_excel(output_path, index=False)

print(f"✅ Done! Trailing 1.0 values removed. File saved as:\n{output_path}")
