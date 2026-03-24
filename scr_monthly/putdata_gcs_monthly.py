from datetime import datetime, timedelta
import subprocess

import sys, os
sys.path.append('/apps/DASHBOARD')

from lib_jes.connections.gcs_conn import *
from lib_jes.connections.global_logger import *

logger = setup_logger('/apps/DASHBOARD/FIXED_OKR2/LOGS/upload_data_to_gcs_t2.log')

# filename = 'ookla_fixed_daily_2025-07-02.csv'
# output_file = '/apps/DASHBOARD/FIXED_OKR2/OUTPUT/daily/ookla_fixed_daily_2025-07-02.csv'

def upload_gcs_t2(output_file, file_name):
    # bucket_path_staging = "gs://glo-ntg-nai-st-gcs-storage-ct31/ookla_fixed_monthly/staging/"
    # bucket_path_storing = "gs://glo-ntg-nai-st-gcs-storage-ct31/ookla_fixed_monthly/storing/"
    gsutil_path = "/snap/bin/gsutil"
    try:
        staging_output_filename = file_name.rsplit("_", 1)[0] + ".csv"
        staging_dest_path = f'gs://glo-ntg-nai-st-gcs-storage-ct31/ookla_fixed_monthly/staging/{staging_output_filename}'
        subprocess.run([gsutil_path, "cp", output_file, staging_dest_path], check=True)
        print(f"File {file_name} successfully uploaded to {staging_dest_path}.")
    except subprocess.CalledProcessError as e:
        print(f"Error uploading file to GCS: {e}")

    try:
        storing_dest_path = f'gs://glo-ntg-nai-st-gcs-storage-ct31/ookla_fixed_monthly/storing/{file_name}'
        subprocess.run([gsutil_path, "cp", output_file, storing_dest_path], check=True)
        print(f"File {file_name} successfully uploaded to {storing_dest_path}.")
    except subprocess.CalledProcessError as e:
        print(f"Error uploading file to GCS: {e}")

    # # Set Environment
    # env = select_project_env(logger, 'stg')  ##### Choose sbx, stg, prod
    # connect_gcs_client = connect_gcs(logger, env)
    # gcs_client = connect_gcs_client['gcs_client']
    # gcs_bucket = connect_gcs_client['bucket_name']

    # # Upload to Staging
    # staging_output_filename = file_name.rsplit("_", 1)[0] + ".csv"
    # staging_dest_path = f'ookla_fixed_monthly/staging/{staging_output_filename}'
    # upload_file_to_gcs(logger, gcs_client, gcs_bucket, output_file, staging_dest_path)

    # # Upload to Storing
    # storing_dest_path = f'ookla_fixed_monthly/storing/{file_name}'
    # upload_file_to_gcs(logger, gcs_client, gcs_bucket, output_file, storing_dest_path)