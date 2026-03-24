# 1. Import Required Libraries
import pandas as pd
import numpy as np
import os
import pyarrow.parquet as pq
import gc
import geopandas as gpd
from shapely import wkt
import pytz
from datetime import datetime
from pytz import timezone
import warnings
import argparse

warnings.filterwarnings("ignore")

format = "%Y-%m-%d %H:%M:%S"

parser = argparse.ArgumentParser(description='Process OKR2 OLT Mapping data.')
parser.add_argument('--month', type=str, default=f"{datetime.today().month - 1 or 12:02}", help='Month in MM format')
parser.add_argument('--year', type=str, default=f"{datetime.today().year - 1 if datetime.today().month == 1 else datetime.today().year}", help='Year in YYYY format')
args = parser.parse_args()

year = args.year
month = args.month

print(f"Processing data for month: {month} of year: {year}")

# 2. Reading Geospatial Data 
print("Reading Input")

date = year + '-' + month + '-01'
file_path = f"/apps/DASHBOARD/FIXED_OKR2/OUTPUT/Tagged_Fixed_Network_Performance_for_{month}_{year}.csv.gz"
output_file = "/apps/DASHBOARD/FIXED_OKR2/OUTPUT/ookla_fixed_overall_town_level_" + year + "_" + month + ".csv"

# 3. Load and Filter Ookla Raw Data
print("Filtering DataFrame")
needed_columns = [
    "id_location_type",
    "attr_provider_name_common",
    "attr_portal_categories",
    "attr_wifi_frequency_mhz",
    "val_download_mbps",
    "val_upload_mbps",
    "val_multiserver_latency_ms",
    "id_device",
    "id_result",
    "Territory",
    "Province",
    "Town (City/Municipality) PSGC)",
    "Town (City/Municipality) Name",
    "Globe-Defined Region"
    #"Month of Ts Result Received"
]

ookla_df = pd.read_csv(
    file_path,
    usecols=needed_columns,
    low_memory=False
)

top_provider_gps_ookla_df = ookla_df[
    (ookla_df['id_location_type'] == 1) & 
    (ookla_df['attr_provider_name_common'].isin(['Globe', 'PLDT', 'PLDT Home Fiber', 'Converge'])) &
    (~ookla_df['attr_portal_categories'].isin([np.nan, 'Mobile Broadband']))
]

# 4. Add WiFi Frequency Band and 5GHz Users Columns
print("Adding New Columns")
top_provider_gps_ookla_df['Wifi Frequency Band'] = top_provider_gps_ookla_df['attr_wifi_frequency_mhz'].apply(lambda x: 
    '2.4GHz' if (x >= 2000 and x < 3000) else 
    '5GHz' if (x >= 5000 and x < 6000) else 
    'invalid'
)

top_provider_gps_ookla_df['5GHz_Users'] = top_provider_gps_ookla_df['Wifi Frequency Band'].apply(lambda x: 
    1 if x == '5GHz' else 
    0 if x == '2.4GHz' else 
    None
)


# 5. Calculate Test Value and Additional Metrics
print("Calculating Metrics")
top_provider_gps_ookla_df['test_value'] = np.where((top_provider_gps_ookla_df['val_download_mbps'] >= 25) & (top_provider_gps_ookla_df['val_upload_mbps'] >= 3), 1, 0)

top_provider_gps_ookla_df['portal_categories'] = np.where(top_provider_gps_ookla_df['attr_portal_categories'].isnull() | (top_provider_gps_ookla_df['attr_portal_categories'] == 'Mobile Broadband'),0,1)

fixed_columns = ['id_device', 'portal_categories', 'attr_provider_name_common', 'id_location_type', 
                 'Territory', 'Province', 'Town (City/Municipality) PSGC)']

grouped = top_provider_gps_ookla_df.groupby(fixed_columns)
sum_values = grouped['test_value'].sum()
count_values = grouped['test_value'].count()

consistency_score = (sum_values / count_values >= 0.5).astype(int).reset_index(name='consistency_score')
download_speed_mbps = grouped['val_download_mbps'].mean().reset_index(name='download_speed_mbps')
upload_speed_mbps = grouped['val_upload_mbps'].mean().reset_index(name='upload_speed_mbps')
multiserver_latency_ms = grouped['val_multiserver_latency_ms'].mean().reset_index(name='multiserver_latency_ms')

# 6. Aggregate by Town
print("Aggregating by Town")
group_by_columns = ['attr_provider_name_common', 'Town (City/Municipality) PSGC)', 'Town (City/Municipality) Name', 'Province', 'Territory', 'Globe-Defined Region']

aggregation_functions = {
    'id_result': pd.Series.nunique,  
    'id_device': pd.Series.nunique,  
    '5GHz_Users': 'mean'
}

result_df = top_provider_gps_ookla_df.groupby(group_by_columns, as_index=False).agg(aggregation_functions)

# 7. Calculate Aggregated Metrics
print("Merging Dataframes")
group_by_columns = ['attr_provider_name_common', 'Town (City/Municipality) PSGC)', 'Territory']
agg_consistency_df = consistency_score.groupby(group_by_columns, as_index=False).agg({'consistency_score': 'mean'})
agg_download_df = download_speed_mbps.groupby(group_by_columns, as_index=False).agg({'download_speed_mbps': 'median'})
agg_upload_df = upload_speed_mbps.groupby(group_by_columns, as_index=False).agg({'upload_speed_mbps': 'median'})
agg_latency_df = multiserver_latency_ms.groupby(group_by_columns, as_index=False).agg({'multiserver_latency_ms': 'median'})

result_df = pd.merge(result_df, agg_consistency_df, on=group_by_columns, how='left')
result_df = pd.merge(result_df, agg_download_df, on=group_by_columns, how='left')
result_df = pd.merge(result_df, agg_upload_df, on=group_by_columns, how='left')
result_df = pd.merge(result_df, agg_latency_df, on=group_by_columns, how='left')

# 8. Rename and Reorder Columns
result_df = result_df.rename(columns=
                                     {'attr_provider_name_common': 'ISP', 
                                      'Town (City/Municipality) PSGC)': 'Town_PSGC',
                                      'Town (City/Municipality) Name': 'Town',
                                      'Territory': 'Territory',
                                      'Province': 'Province',
                                      'Globe-Defined Region': 'Region',
                                      #'Month of Ts Result Received': 'Date',
                                      'consistency_score': 'Consistency Score',
                                      'id_device': 'User Count',
                                      'id_result': 'Test Count',
                                      'download_speed_mbps': 'Download Speed Mbps',
                                      'multiserver_latency_ms': 'Multiserver Latency ms',
                                      'upload_speed_mbps': 'Upload Speed Mbps',
                                      '5GHz_Users': 'Avg 5GHz Users'
                                     })

result_df['Connection Net Type'] = 'Overall'
result_df['Date'] = date

desired_columns = ['Date', 'ISP', 'Town_PSGC', 'Town', 'Province', 'Territory', 'Region', 'Connection Net Type',
                   'User Count', 'Test Count', 'Consistency Score', 'Download Speed Mbps',
                   'Upload Speed Mbps', 'Multiserver Latency ms', 'Avg 5GHz Users']

result_df = result_df[desired_columns]
result_df['Date'] = pd.to_datetime(result_df['Date'])

# 9. Save the Final DataFrame to a CSV File
result_df.to_csv(output_file, index=False)
print("CSV Output Saved")
print(result_df.head())










