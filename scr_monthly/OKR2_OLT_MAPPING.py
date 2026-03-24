# 1. Import Required Libraries
from numba import jit, cuda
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
from shapely.geometry import Point
from datetime import datetime
import argparse
import warnings
import calendar
import gzip
import shutil

warnings.filterwarnings("ignore")

parser = argparse.ArgumentParser(description='Process OKR2 data.')
parser.add_argument('--month', type=str, default=f"{datetime.today().month - 1 or 12:02}", help='Month in MM format')
parser.add_argument('--year', type=str, default=f"{datetime.today().year - 1 if datetime.today().month == 1 else datetime.today().year}", help='Year in YYYY format')
args = parser.parse_args()

year = args.year
month = args.month

print(f"Processing data for month: {month} of year: {year}")

# 2. Reading Geospatial Data

print("Reading Shapefile")
# ph_brgy_map_gdf = gpd.read_file("/apps/DASHBOARD/FIXED_OKR2/INPUT/SHAPEFILE/Philippine Barangay Map 2019 V4_region.shp")
ph_brgy_map_gdf = gpd.read_file("/apps/DASHBOARD/FIXED_OKR2/INPUT/SHAPEFILE/Philippine Barangay Map 2019 V4_region_updated3.shp")
ph_brgy_map_gdf = ph_brgy_map_gdf.to_crs('EPSG:3123')
print("Done")
print("Reading Barangay Town Tagging")

v18_cols = ['Barangay PSGC', 'Town (City/Municipality) PSGC)','Town (City/Municipality) Name','Province', 'Globe-Defined Region', 'Territory']
brgy_tag = pd.read_excel("/apps/DASHBOARD/FIXED_OKR2/INPUT/NTG_DATABASE_COMMON_FIELD.xlsx", sheet_name='Barangay Tagging V2', usecols = v18_cols, engine="openpyxl")


# 3. Reading NAP Map Data:

nap_maps_df = pd.read_csv("/apps/DASHBOARD/FIXED_OKR2/INPUT/GPON_MAPS.csv")
nap_maps_df['geometry'] = nap_maps_df['geometry'].apply(wkt.loads)
nap_maps_gdf = gpd.GeoDataFrame(nap_maps_df, geometry = 'geometry', crs='EPSG:4326')
nap_maps_gdf = nap_maps_gdf.to_crs('EPSG:3123')
del nap_maps_df

nap_maps_gdf.rename(columns = {'OLT Name': 'Cabinet'}, inplace = True)

print("NAP Map Columns: " + nap_maps_gdf.columns + "\n")

# 4. Processing Parquet Files (Loop)

#year = f"{datetime.today().year - 1 if datetime.today().month == 1 else datetime.today().year}"
#month = f"{datetime.today().month - 1 or 12:02}"

parquet_folder = f'/apps/DASHBOARD/FIXED_OKR2/INPUT/OOKLA/{year}/{month}' 
parquet_files = [f for f in os.listdir(parquet_folder) if f.endswith('.parquet')]

year_int = int(year)
month_int = int(month)
num_days_in_month = calendar.monthrange(year_int, month_int)[1]
num_parquet_files = len(parquet_files)

if num_days_in_month == num_parquet_files:
    print("The number of parquet files matches the number of days in the month.\n")
else:
    print("WARNING: The number of parquet files does NOT match the number of days in the month.\n")
    sys.exit()

#parquet_files = parquet_files[0:2]

all_parquet_gdfs = []

# 5. Processing Each Parquet File:
gdf_folder = "/apps/DASHBOARD/FIXED_OKR2/OUTPUT/GDF/"
final_gdf = gdf_folder + month + "_" + year + ".csv"

# Ensure the directory exists
os.makedirs(gdf_folder, exist_ok=True)

# Now open the file
with open(final_gdf, 'w') as f:
    pass

i = 0
for parquet_file in parquet_files:
    i += 1
    print(f'Processing parquet file num: {i}')
    print(f'Loading data for {parquet_file} dataset')
    parquet_df = pd.read_parquet(os.path.join(parquet_folder, parquet_file))
    ookla_cols = ['ts_result', 'ts_result_received', 'attr_location_timezone',
       'id_result', 'guid_result', 'id_device', 'attr_provider_name',
       'attr_provider_name_common', 'id_platform', 'id_connection_type',
       'attr_location_latitude', 'attr_location_longitude',
       'attr_location_altitude', 'attr_location_accuracy_m',
       'attr_location_age_ms', 'id_location_type', 'attr_place_name',
       'attr_place_country', 'attr_place_country_code', 'attr_place_region',
       'attr_place_subregion', 'attr_place_subsubregion',
       'attr_place_postal_code', 'attr_browser_agent', 'attr_test_method',
       'attr_test_ip_version', 'attr_result_test_source',
       'id_connection_net_speed', 'attr_network_ipv4_address',
       'attr_network_ipv6_address', 'attr_network_asn',
       'attr_wifi_mac_manufacturer', 'attr_wifi_frequency_mhz',
       'attr_wifi_channel_width_mhz', 'is_wifi_5ghz',
       'is_wifi_24ghz_band_supported', 'is_wifi_5ghz_supported',
       'is_wifi_6ghz_band_supported', 'is_wifi_60ghz_band_supported',
       'attr_wifi_base_station_id', 'attr_wifi_rssi_dbm',
       'attr_wifi_rx_link_speed_mbps', 'attr_wifi_tx_link_speed_mbps',
       'attr_wifi_max_supported_rx_link_speed_mbps',
       'attr_wifi_max_supported_tx_link_speed_mbps', 'attr_wifi_standard',
       'id_wifi_standard', 'val_download_mbps', 'val_upload_mbps',
       'val_latency_min_ms', 'val_latency_iqm_ms', 'val_latency_max_ms',
       'val_multiserver_latency_ms', 'val_download_latency_min_ms',
       'val_download_latency_iqm_ms', 'val_download_latency_max_ms',
       'val_upload_latency_min_ms', 'val_upload_latency_iqm_ms',
       'val_upload_latency_max_ms', 'num_packet_loss_sent',
       'num_packet_loss_received', 'metric_packet_loss_percent',
       'num_traceroute_hops', 'attr_traceroute0_ip_address',
       'val_traceroute0_latency_ms', 'attr_traceroute1_ip_address',
       'val_jitter_ms', 'val_multiserver_jitter_ms', 'attr_device_model',
       'attr_device_manufacturer', 'attr_device_chipset',
       'attr_device_chipset_manufacturer', 'attr_device_radio',
       'attr_device_ram_mb', 'attr_device_storage_mb',
       'attr_device_system_memory_mb', 'attr_device_processor_count',
       'attr_device_processor_type', 'attr_device_processor_frequency',
       'attr_app_version', 'attr_device_os_version', 'attr_server_name',
       'attr_server_country_code', 'attr_server_sponsor_name',
       'attr_server_latitude', 'attr_server_longitude',
       'attr_server_distance_km', 'is_server_auto_selected',
       'is_server_on_network', 'num_server_download', 'is_network_vpn',
       'is_portal_included', 'attr_portal_categories',
       'attr_sim_operator_common_name', 'attr_sim_operator_name_raw',
       'attr_connection_type_string', 'attr_connection_link_speed',
       'num_test_download_threads', 'num_test_upload_threads']
    parquet_df = parquet_df[ookla_cols]

    cols = parquet_df.columns.tolist()

    print(f'Transforming {parquet_file} data to geodf')
    geometry = [Point(lon, lat) for lon, lat in zip(parquet_df['attr_location_longitude'], parquet_df['attr_location_latitude'])]
    parquet_gdf = gpd.GeoDataFrame(parquet_df, geometry=geometry, crs='EPSG:4326')
    parquet_gdf = parquet_gdf.to_crs('EPSG:3123')
    print(f'Done Converting {parquet_file} to geodf')

    print(f'Performing Spatial Join for {parquet_file} to Brgy Map')
    print(ph_brgy_map_gdf.columns)
    ph_brgy_map_cols = ['Brgy_psgc', 'geometry'] # Brgy_psgc, Brgy_PSGC
    joined_gdf = gpd.sjoin(parquet_gdf, ph_brgy_map_gdf[ph_brgy_map_cols], how='left', op='within') #within BRGY
    joined_gdf = joined_gdf.merge(brgy_tag, how='left', left_on='Brgy_psgc', right_on='Barangay PSGC')
    joined_gdf = joined_gdf.drop(columns=['index_right', 'Brgy_psgc'])

    print(f'Performing Spatial Join for {parquet_file} to OLT')
    joined_gdf = gpd.sjoin_nearest(joined_gdf, nap_maps_gdf, how='left', distance_col="distance", max_distance=500)
    joined_gdf.sort_values(by=['distance', 'Cabinet'], ascending=[True, True], inplace=True)
    joined_gdf.drop_duplicates(subset=['id_result'], keep='first', inplace=True)
    joined_gdf = joined_gdf.drop(columns=['index_right', 'distance'])
    print(f'Done performing Spatial Join for {parquet_file} to OLT')

    file_empty = not os.path.exists(final_gdf) or os.stat(final_gdf).st_size == 0
    
    joined_gdf = joined_gdf.drop(columns='geometry')

    fcols = joined_gdf.select_dtypes('float').columns
    icols = joined_gdf.select_dtypes('integer').columns
    joined_gdf[fcols] = joined_gdf[fcols].apply(pd.to_numeric, downcast='float')
    joined_gdf[icols] = joined_gdf[icols].apply(pd.to_numeric, downcast='integer')

    with open(final_gdf, 'a') as f:
        joined_gdf.to_csv(f, mode='a', header=file_empty, index=False)
        print(f'GDF for {parquet_file} appended to CSV\n')

print(f'Done processing parquet files')
print(f'Compressing the CSV file')



input_file = f'/apps/DASHBOARD/FIXED_OKR2/OUTPUT/GDF/{month}_{year}.csv'
output_file = f'/apps/DASHBOARD/FIXED_OKR2/OUTPUT/Tagged_Fixed_Network_Performance_for_{month}_{year}.csv.gz'

with open(input_file, 'rb') as f_in:
    with gzip.open(output_file, 'wb') as f_out:
        shutil.copyfileobj(f_in, f_out)

print("File compressed and saved to", output_file)


