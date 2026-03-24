# 1. Import Required Libraries
#from numba import jit, cuda
import pandas as pd
import numpy as np
import os
#import pyarrow.parquet as pq
import gc
#import geopandas as gpd
# from shapely import wkt
import pytz
from datetime import datetime
from pytz import timezone
# from shapely.geometry import Point
import argparse
import warnings
import calendar
import subprocess

warnings.filterwarnings("ignore")

parser = argparse.ArgumentParser(description='Transform data for OKR Dashboard.')
parser.add_argument('--month', type=str, default=f"{datetime.today().month - 1 or 12:02}", help='Month in MM format')
parser.add_argument('--year', type=str, default=f"{datetime.today().year - 1 if datetime.today().month == 1 else datetime.today().year}", help='Year in YYYY format')
args = parser.parse_args()

year = args.year
month = args.month

print(f"Processing data for month: {month} of year: {year}")

# 2. Read Input 
print("Reading source file.")
file_path = "/apps/DASHBOARD/FIXED_OKR2/OUTPUT/ookla_fixed_overall_town_level_" + year + "_" + month + ".csv"
df = pd.read_csv(file_path)

print("Transforming columns.")
df = df[df['ISP'] == 'Globe'] # ISP is Globe only
df['Territory'] = "TERRITORY " + df['Territory'].astype(str).str.strip(".0")
df['Weighted Consistency'] = df['User Count'] * df['Consistency Score']

# 3. Functions to format month and territory
print("Establishing month mapping.")
def get_quarter(month):
    if 1 <= month <= 3:
        return 'Q1'
    elif 4 <= month <= 6:
        return 'Q2'
    elif 7 <= month <= 9:
        return 'Q3'
    elif 10 <= month <= 12:
        return 'Q4'
    return 'Invalid month'

def map_month(month):
    month_mapping = {
        1: 'JAN', 2: 'FEB', 3: 'MAR', 4: 'APR', 5: 'MAY', 6: 'JUN',
        7: 'JUL', 8: 'AUG', 9: 'SEP', 10: 'OCT', 11: 'NOV', 12: 'DEC'
    }
    return month_mapping.get(month, 'Invalid month')

def map_territory(territory):
    territory_mapping = {
    "Territory 1": "T1",
    "Territory 2": "T2",
    "Territory 3": "T3",
    "Territory 4": "T4",
    "Territory 5": "T5",
    "Territory 6": "T6",
    "Territory 7": "T7",
    "Territory 8": "T8"
    }
    return territory_mapping.get(territory, 'Invalid')


# 4. Process Dataframe
print("Transforming the DF.")
def OKR2_OOkla_DB(df, cut):
    """Process DataFrame and return aggregated results."""
    agg_df = df.pivot_table(values=['User Count', 'Weighted Consistency'], 
                             index=['Date', cut], aggfunc='sum').reset_index()
    agg_df['CS'] = agg_df['Weighted Consistency'] / agg_df['User Count']

    temp_df = pd.DataFrame(columns=columns)
   
    agg_df['Year'] = pd.to_datetime(agg_df['Date']).dt.year
    agg_df['Month'] = pd.to_datetime(agg_df['Date']).dt.month.map(map_month)
    
    agg_df[cut] = agg_df[cut].str.strip().str.title()

    agg_df['Cut_Mapped'] = agg_df[cut].apply(map_territory)

    
    temp_df['ID'] = agg_df.apply(lambda row: f"KPI_2025_{row['Year']}_{row['Month']}_{row['Cut_Mapped']}", axis=1)
    temp_df['KPI'] = round(agg_df['CS'] * 100, 2)
    temp_df['created_time'] = datetime.now().strftime('%Y-%m-%d %H:%M:%S')

    return temp_df


def OKR2_OOKLA_NW(nw_df):
    """Process nw_df to extract Consistency (%) for the Philippines."""
    month_formatted = map_month(int(month))

    # Filter and extract the 'Consistency (%)' value
    nw_value = nw_df.loc[
        (nw_df['Location'] == "Philippines") & 
        (nw_df['Aggregate Date'].str.upper() == f"{month_formatted.upper()} {year}"), 
        'Consistency (%)'
    ]

    # Check if there's a value present before accessing it
    if not nw_value.empty:
        nw_value = nw_value.iloc[0]
    else:
        nw_value = None  # Handle case where no matching data is found

    temp_df = pd.DataFrame(columns=columns)

    temp_df['ID'] = [f"KPI_2025_{year}_{month_formatted}_NW"]
    temp_df['KPI'] = [nw_value]  # Wrap nw_value in a list to match column structure
    temp_df['created_time'] = [datetime.now().strftime('%Y-%m-%d %H:%M:%S')]

    return temp_df

# 5. Transformed Table

columns = [
    'ID', 'KPI', 'created_time'
]
output_df = pd.DataFrame(columns=columns)
output_df = pd.concat([output_df, OKR2_OOkla_DB(df, "Territory")], ignore_index=True)


nw_filepath = f"/apps/DASHBOARD/FIXED_OKR2/INPUT/Fixed_Globe_Consistency_{year}-{month}-01.csv"
nw_df = pd.read_csv(nw_filepath)
nw_df = OKR2_OOKLA_NW(nw_df)
output_df = pd.concat([output_df, nw_df], ignore_index=True)

# Display the output DataFrame
print(output_df)
output_file = f"/apps/DASHBOARD/FIXED_OKR2/OUTPUT/OKR2_OOKLA_{year}{month}.csv"
output_df.to_csv(output_file, index=False, header=False)

print("CSV Output saved.")



