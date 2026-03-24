import pysftp
import logging
from datetime import datetime, timedelta
import os
import subprocess
from putdata_gcs_monthly import *

# ---------- UPLOAD TO GDRIVE ---------- #

# Set up logging
logging.basicConfig(level=logging.DEBUG, format='%(asctime)s - %(levelname)s - %(message)s')

# SFTP parameters
sftp_hostname = '10.68.88.209'
sftp_port = 22
sftp_username = 'elixir-os-prod-admin'
gdrive_dir = "/G:/Shared drives/NAI DES OKR/OKR2 Ookla Consistency Score (All Fixed)/OUTPUT/"
local_dir = "/apps/DASHBOARD/FIXED_OKR2/OUTPUT/"

# Function to generate the file name based on the previous month and year
def generate_filename():
    today = datetime.now()
    
    if today.month == 1:  # January
        previous_month = 12  # December
        year = today.year - 1  # Previous year
    else:
        previous_month = today.month - 1
        year = today.year  # Current year

    formatted_month = str(previous_month).zfill(2)

    fixed_network = f"Tagged_Fixed_Network_Performance_for_{formatted_month}_{year}.csv.gz"
    town_level = f"ookla_fixed_overall_town_level_{year}_{formatted_month}.csv"
    ookla_file = f"OKR2_OOKLA_{year}{formatted_month}.csv"
    return fixed_network, town_level, ookla_file


def sftp_upload_file():
    """Test SFTP connection and download specified files."""
    try:
        files_to_download = [generate_filename()[0], generate_filename()[1]]

        # Connect without password for public key authentication
        with pysftp.Connection(host=sftp_hostname, port=sftp_port, username=sftp_username) as sftp:
            logging.info("Connection successfully established.")

            # Change to the desired remote directory
            sftp.cwd(gdrive_dir)
            logging.info(f"Changed to remote directory: {gdrive_dir}")

            for file in files_to_download:
                local_file = local_dir + file
                remote_file = gdrive_dir + file

                sftp.put(local_file, remote_file)
                logging.info(f"File {local_file} successfully uploaded to {remote_file}.")
    except Exception as e:
        logging.error(f"Error during SFTP operation: {e}")


if __name__ == '__main__':
    sftp_upload_file()



# ----------- UPLOAD TO GCS ---------- #

local_path = "/apps/DASHBOARD/FIXED_OKR2/OUTPUT/"

fixed_network_file_name = generate_filename()[0]
final_output_path_fixed_network = local_path + fixed_network_file_name

town_level_filename = generate_filename()[1]
final_output_path_town_level = local_path + town_level_filename

final_output_path = generate_filename()[2]
file_name = local_path + final_output_path

# Uploading to Google Cloud Storage
bucket_path = "gs://nai_gsc/okr/"
gsutil_path = "/snap/bin/gsutil"
try:
    subprocess.run([gsutil_path, "cp", final_output_path, bucket_path], check=True)
    print(f"File {file_name} successfully uploaded to {bucket_path}.")
except subprocess.CalledProcessError as e:
    print(f"Error uploading file to GCS: {e}")

    # Insert to staging Define the command as a list
command = [
#    "/snap/bin/gcloud", "sql", "import", "csv", "naidb",
    "/snap/bin/gcloud", "sql", "import", "csv", "naidar-database",
    f"gs://nai_gsc/okr/{file_name}",
    "--database=NTG_OKR",
    "--table=OKRstagingv2",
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

# uploading to stg gcs
upload_gcs_t2(final_output_path_fixed_network, fixed_network_file_name)
upload_gcs_t2(final_output_path_town_level, town_level_filename)