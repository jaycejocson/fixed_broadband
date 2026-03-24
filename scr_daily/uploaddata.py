import pysftp
from datetime import datetime, timedelta
import os
import subprocess

from logger import *
setup_logger('uploaddata.log')

def upload_mysql(output_path, file_name, table_name='okrstaging_daily'):
    # Uploading to Google Cloud Storage
    bucket_path = "gs://nai_gsc/okr/"
    gsutil_path = "/snap/bin/gsutil"
    try:
        subprocess.run([gsutil_path, "cp", output_path, bucket_path], check=True)
        print(f"File {file_name} successfully uploaded to {bucket_path}.")
    except subprocess.CalledProcessError as e:
        print(f"Error uploading file to GCS: {e}")

        # Insert to staging Define the command as a list
    command = [
    #    "/snap/bin/gcloud", "sql", "import", "csv", "naidb",
        "/snap/bin/gcloud", "sql", "import", "csv", "naidar-database",
        f"gs://nai_gsc/okr/{file_name}",
        "--database=NTG_OKR",
        f"--table={table_name}",
        "--quote=22",
        "--escape=5C",
        "--fields-terminated-by=2C",
        "--lines-terminated-by=0A",
        "-q"]

    # Execute the command
    try:
        result = subprocess.run(command, check=True, text=True, capture_output=True)
        print("Command executed successfully.")
    except subprocess.CalledProcessError as e:
        print("An error occurred while executing the command.")
        print("Error:", e.stderr)