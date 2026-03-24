import pysftp
from datetime import datetime, timedelta
import os
import logging

# Custom functions
from date_util import *
from logger import *
setup_logger('daily_fixed_cs.log')

def sftp_download_ookla(sftp, remote_path, local_path, target_date):
    filename = f"FixedNetworkPerformance_{target_date}.parquet"
    sftp.cwd(remote_path)
    logging.info(f"Changed to remote OOKLA dir: {remote_path}")
    os.makedirs(local_path, exist_ok=True)
    remote_files = sftp.listdir()
    files_downloaded = 0
    for file_name in remote_files:
        if file_name == filename:
            sftp.get(
                os.path.join(remote_path, file_name),
                os.path.join(local_path, file_name)
            )
            logging.info(f"Downloaded: {file_name} -> {local_path}")
            files_downloaded += 1
    if files_downloaded == 0:
        logging.warning(f"No matching file found for date {target_date}")
    logging.info(f"Total OOKLA files downloaded: {files_downloaded}")


def sftp_download_file(sftp, remote_path, local_path):
    """Download specific fixed files into the same daily folder."""
    files_to_download = ["NTG_DATABASE_COMMON_FIELD.xlsx", "GPON_MAPS.csv"]

    sftp.cwd(remote_path)
    logging.info(f"Changed to remote input dir: {remote_path}")

    os.makedirs(local_path, exist_ok=True)

    for file in files_to_download:
        sftp.get(os.path.join(remote_path, file), os.path.join(local_path, file))
        logging.info(f"Downloaded: {file} -> {local_path}")


def sftp_download_shp(sftp, remote_path, local_path):
    """Download all SHAPEFILE folder contents into the same daily folder."""
    logging.info(f"Listing remote shapefile dir: {remote_path}")
    os.makedirs(local_path, exist_ok=True)
    remote_files = sftp.listdir(remote_path) 
    for file_name in remote_files:
        remote_file = os.path.join(remote_path, file_name)
        local_file = os.path.join(local_path, file_name)
        sftp.get(remote_file, local_file)
        logging.info(f"Downloaded: {file_name} -> {local_file}")

if __name__ == '__main__':
    # ✅ Configurable paths
    sftp_hostname = '10.68.88.209'
    sftp_port = 22
    sftp_username = 'elixir-os-prod-admin'

    # Remote paths
    ookla_path = '/G:/Shared drives/NAI_DATA_STORE/data/raw/ookla_fixed_network_performance'
    input_path = '/G:/Shared drives/NAI DES OKR/OKR2 Ookla Consistency Score (All Fixed)/INPUT/'
    shp_remote_dir = os.path.join(input_path, "PH_BRGY_SHAPEFILE/")

    # Local base
    local_base_dir = '/apps/DASHBOARD/FIXED_OKR2/INPUT/'
    local_daily_dir = os.path.join(local_base_dir, "daily")
    shapefile_dir = os.path.join(local_base_dir, "daily", "shp")

    try:
        with pysftp.Connection(host=sftp_hostname, port=sftp_port, username=sftp_username) as sftp:
            logging.info("✅ SFTP connection established.")

            # Get date range for the week
            date = get_day_offset()

            # 1️⃣ Download daily OOKLA
            sftp_download_ookla(sftp, ookla_path, local_daily_dir, date)

            # Below are one-time downloads only. Will comment out.
            # 2️⃣ Download fixed files to same daily folder
            # sftp_download_file(sftp, input_path, local_daily_dir)

            # 3️⃣ Download shapefiles to same daily folder
            # sftp_download_shp(sftp, shp_remote_dir, shapefile_dir)

            logging.info("✅ All downloads finished into: " + local_daily_dir)

    except Exception as e:
        logging.error(f"SFTP operation failed: {e}")
