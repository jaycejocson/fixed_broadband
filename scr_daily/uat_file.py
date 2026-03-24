import pandas as pd
import glob
import os

output_dir = "/apps/DASHBOARD/FIXED_OKR2/OUTPUT/daily"
file_pattern = os.path.join(output_dir, "ookla_fixed_daily_*.csv")

files = sorted(glob.glob(file_pattern))

if not files:
    print("No files found.")
else:
    combined_df = pd.DataFrame()  # empty to start

    for file in files:
        df = pd.read_csv(file)
        combined_df = pd.concat([combined_df, df], ignore_index=True)

    combined_df['DATE'] = combined_df['ID'].str.extract(r'(\d{4}-\d{2}-\d{2})')
    combined_df['TERRITORY'] = combined_df['ID'].str.extract(r'(T\d+)$')
    combined_df = combined_df[['DATE', 'TERRITORY', 'KPI']]

    print("Combined shape:", combined_df.shape)
    print(combined_df)

    # Save to new file
    output_file = os.path.join(output_dir, "ookla_fixed_daily_uat.csv")
    combined_df.to_csv(output_file, index=False)
    print(f"Combined file saved to {output_file}")
