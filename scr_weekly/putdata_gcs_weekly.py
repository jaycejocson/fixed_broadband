from datetime import datetime, timedelta

import sys, os
sys.path.append('/apps/DASHBOARD')

from lib_jes.connections.gcs_conn import *
from lib_jes.connections.global_logger import *

logger = setup_logger('/apps/DASHBOARD/FIXED_OKR2/LOGS/upload_data_to_gcs_t2.log')

def upload_gcs_t2(output_file, file_name):
    # Set Environment
    env = select_project_env(logger, 'stg')  ##### Choose sbx, stg, prod
    connect_gcs_client = connect_gcs(logger, env)
    gcs_client = connect_gcs_client['gcs_client']
    gcs_bucket = connect_gcs_client['bucket_name']

    # Upload to Staging
    staging_output_filename = file_name.rsplit("_", 1)[0] + ".csv"
    staging_dest_path = f'ookla_fixed_weekly/staging/{staging_output_filename}'
    upload_file_to_gcs(logger, gcs_client, gcs_bucket, output_file, staging_dest_path)

    # Upload to Storing
    storing_dest_path = f'ookla_fixed_weekly/storing/{file_name}'
    upload_file_to_gcs(logger, gcs_client, gcs_bucket, output_file, storing_dest_path)