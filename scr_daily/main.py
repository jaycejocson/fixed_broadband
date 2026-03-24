import pandas as pd
import sys
import os

# Custom functions
from date_util import *
from getdata import *
from olt_mapping import *
from town_performance import *
from daily_format import *
from uploaddata import *
from upload_data_to_gcs_t2 import *

from logger import *
setup_logger('main.log')


### --- DATE --- ###
# Get date to be processed
if len(sys.argv) > 1:
    date = sys.argv[1]  # use passed date
else:
    date = get_day_offset()  # fallback

### --- GET DATA --- ###
sftp_hostname = '10.68.88.209'
sftp_port = 22
sftp_username = 'elixir-os-prod-admin'

# Remote paths
ookla_path = '/G:/Shared drives/NAI_DATA_STORE/data/raw/ookla_fixed_network_performance'
input_path = '/G:/Shared drives/NAI DES OKR/OKR2 Ookla Consistency Score (All Fixed)/INPUT/'
shp_remote_dir = os.path.join(input_path, "PH_BRGY_SHAPEFILE/")

# NEW SHAPE FILE PATH - V4
shp_hostname = '10.68.88.230'
shp_port = 22
shp_username = 'dash'
shp_path = "/apps/DASHBOARD/barangay_shape_file/input"

# Local base
base_dir = '/apps/DASHBOARD/FIXED_OKR2/'
input_dir = os.path.join(base_dir, "INPUT", "daily")
shp_dir = os.path.join(input_dir, "shp")
output_dir = os.path.join(base_dir, "OUTPUT", "daily")
   
try:
    with pysftp.Connection(host=sftp_hostname, port=sftp_port, username=sftp_username) as sftp:
        logging.info("SFTP connection established.")
        # Download daily OOKLA
        sftp_download_ookla(sftp, ookla_path, input_dir, date)
        # Below are one-time downloads only. Will comment out.
        # Download fixed files to same daily folder
        # sftp_download_file(sftp, input_path, input_dir)
        # Download shapefiles to same daily folder
        # sftp_download_shp(sftp, shp_remote_dir, shp_dir)
        logging.info("All downloads finished into: " + input_dir)
except Exception as e:
    logging.error("SFTP operation failed: {}".format(e))

# One-time download of V4 SHP
# try:
#     with pysftp.Connection(host=shp_hostname, port=shp_port, username=shp_username) as sftp_shp:
#         logging.info("SFTP connection established.")
#         # Defensive check: does remote path exist?
#         if sftp_shp.exists(shp_path):
#             logging.info(f"Remote shapefile path exists: {shp_path}")
#             try:
#                 # Safe version: do not chdir inside sftp_download_shp
#                 sftp_download_shp(sftp_shp, shp_path, shp_dir)
#                 logging.info(f"All downloads finished into: {input_dir}")
#             except Exception as inner_e:
#                 logging.error(f"SFTP download failed: {inner_e}")
#         else:
#             logging.warning(f"Remote shapefile path does NOT exist: {shp_path}. Skipping download.")
# except Exception as e:
#     logging.error(f"SFTP connection failed or closed unexpectedly: {e}")


### --- OLT MAPPING --- ###
# shapefile_path = os.path.join(shp_dir, "Philippine Barangay Map 2019 V3_region.shp")
shapefile_path = os.path.join(shp_dir, "Philippine Barangay Map 2019 V4_region.shp")
ph_brgy_map_gdf = gpd.read_file(shapefile_path).to_crs('EPSG:3123')

v18_cols = ['Barangay PSGC', 'Town (City/Municipality) PSGC)',
            'Town (City/Municipality) Name', 'Province',
            'Globe-Defined Region', 'Territory']
brgy_tag = pd.read_excel(
    os.path.join(input_dir, "NTG_DATABASE_COMMON_FIELD.xlsx"),
    sheet_name='Barangay Tagging V2',
    usecols=v18_cols,
    engine='openpyxl'
)

nap_maps_df = pd.read_csv(os.path.join(input_dir, "GPON_MAPS.csv"))
nap_maps_df['geometry'] = nap_maps_df['geometry'].apply(wkt.loads)
nap_maps_gdf = gpd.GeoDataFrame(nap_maps_df, geometry='geometry', crs='EPSG:4326').to_crs('EPSG:3123')
nap_maps_gdf.rename(columns={'OLT Name': 'Cabinet'}, inplace=True)

ookla_parquet = f"FixedNetworkPerformance_{date}.parquet"
ookla_path = os.path.join(input_dir, ookla_parquet)
gdf_path = os.path.join(output_dir, f"OLT_MAPPING_{date}.csv")

df = generate_gdf(ookla_path, ph_brgy_map_gdf, brgy_tag, nap_maps_gdf, gdf_path)


### --- TOWN PERFORMANCE --- ###
town_df = process_town_performance(df, date)


### --- WEEKLY FORMATTING --- ###
final_df = OKR2_OOkla_DB(town_df, date)

file_name = f"ookla_fixed_daily_{date}.csv"
output_file = os.path.join(output_dir, file_name)
final_df.to_csv(output_file, index=False, header=False)
logger.info(f"Saved output to {output_file}")

### --- UPLOAD DATA TO MYSQL --- ###
# upload_mysql(output_file, file_name, table_name='okrstaging_daily')
# logger.info(f"File uploaded to MySQL okrstaging_daily")

### --- UPLOAD DATA TO GCS T2 --- ###
upload_gcs_t2(output_file, file_name)
logger.info(f"File uploaded to GCS T2")