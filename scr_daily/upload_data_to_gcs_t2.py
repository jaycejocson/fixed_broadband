import pysftp
from datetime import datetime, timedelta
import os
import subprocess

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
    staging_dest_path = f'ookla_fixed_daily/staging/{staging_output_filename}'
    upload_file_to_gcs(logger, gcs_client, gcs_bucket, output_file, staging_dest_path)

    # Upload to Storing
    storing_dest_path = f'ookla_fixed_daily/storing/{file_name}'
    upload_file_to_gcs(logger, gcs_client, gcs_bucket, output_file, storing_dest_path)

def bq_z1():
    print("yes")

def bq_z2():
    print("yes")

# def upload_mysql(output_path, file_name, table_name='okrstaging_daily'):
#     # Uploading to Google Cloud Storage
#     bucket_path = "gs://nai_gsc/okr/"
#     gsutil_path = "/snap/bin/gsutil"
#     try:
#         subprocess.run([gsutil_path, "cp", output_path, bucket_path], check=True)
#         print(f"File {file_name} successfully uploaded to {bucket_path}.")
#     except subprocess.CalledProcessError as e:
#         print(f"Error uploading file to GCS: {e}")

#         # Insert to staging Define the command as a list
#     command = [
#     #    "/snap/bin/gcloud", "sql", "import", "csv", "naidb",
#         "/snap/bin/gcloud", "sql", "import", "csv", "naidar-database",
#         f"gs://nai_gsc/okr/{file_name}",
#         "--database=NTG_OKR",
#         f"--table={table_name}",
#         "--quote=22",
#         "--escape=5C",
#         "--fields-terminated-by=2C",
#         "--lines-terminated-by=0A",
#         "-q"]

#     # Execute the command
#     try:
#         result = subprocess.run(command, check=True, text=True, capture_output=True)
#         print("Command executed successfully.")
#     except subprocess.CalledProcessError as e:
#         print("An error occurred while executing the command.")
#         print("Error:", e.stderr)