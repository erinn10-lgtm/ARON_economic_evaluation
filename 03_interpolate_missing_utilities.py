import pandas as pd
from openpyxl import load_workbook
from openpyxl.styles import PatternFill

# Load dataset
file_path = '/Users/erinndhulster/Desktop/aanvullen.xlsx'  # Update path if needed
df = pd.read_excel(file_path)

# Ensure correct column names
df.columns = ['patient_id', 'Day', 'UTILITY']

# Convert UTILITY column to numeric (in case text values are present)
df['UTILITY'] = pd.to_numeric(df['UTILITY'], errors='coerce')

# Keep a copy of the original data to later mark interpolated values
original_df = df.copy()

# Linear interpolation per patient using transform (keeps index alignment)
df['UTILITY'] = df.groupby('patient_id')['UTILITY'].transform(lambda group: group.interpolate())

# Save to a new Excel file
output_file_path = '/Users/erinndhulster/Desktop/aanvullen_opgevuld2.xlsx'
df.to_excel(output_file_path, index=False, engine='openpyxl')

# Open the original and new Excel files
wb_original = load_workbook(file_path)
ws_original = wb_original.active
wb_new = load_workbook(output_file_path)
ws_new = wb_new.active

# Orange color for interpolated values
orange_fill = PatternFill(start_color='FFA500', end_color='FFA500', fill_type='solid')

# Highlight interpolated cells while preserving original formatting
for row in range(2, len(df) + 2):  # Start at row 2 because of header
    if pd.isna(original_df.loc[row-2, 'UTILITY']):  # Check if original value was missing
        ws_new[f'C{row}'].fill = orange_fill  # Mark interpolated values only

# Save the workbook without overwriting other cell styles
wb_new.save(output_file_path)

print("Interpolation complete! File saved as 'aanvullen_opgevuld.xlsx' on your desktop, with interpolated values highlighted in orange.")
