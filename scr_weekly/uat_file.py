import pandas as pd
import glob
import os

output_dir = "/apps/DASHBOARD/FIXED_OKR2/OUTPUT/weekly"
file_pattern = os.path.join(output_dir, "ookla_fixed_cs_wk*.csv")

files = sorted(glob.glob(file_pattern))

if not files:
    print("No files found.")
else:
    combined_df = pd.DataFrame()  # empty to start

    for file in files:
        df = pd.read_csv(file)
        combined_df = pd.concat([combined_df, df], ignore_index=True)

    print("Combined shape:", combined_df.shape)
    print(combined_df.head())

    # Save to new file
    output_file = os.path.join(output_dir, "ookla_fixed_cs_combined.csv")
    combined_df.to_csv(output_file, index=False)
    print(f"Combined file saved to {output_file}")
