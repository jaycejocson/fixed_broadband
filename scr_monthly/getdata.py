import pysftp
import logging
from datetime import datetime, timedelta
import os

# Set up logging
logging.basicConfig(level=logging.DEBUG, format='%(asctime)s - %(levelname)s - %(message)s')

# SFTP parameters
sftp_hostname = '10.68.88.209'
sftp_port = 22
sftp_username = 'elixir-os-prod-admin'
input_path = '/G:/Shared drives/NAI DES OKR/OKR2 Ookla Consistency Score (All Fixed)/INPUT/'
#ookla_path = '/G:/Shared drives/NTG_APE_DATA_STORE/data/raw/ookla/ookla_intelligence_folder/fixed/daily/'
ookla_path = '/G:/Shared drives/NAI_DATA_STORE/data/raw/ookla_fixed_network_performance'
local_directory = '/apps/DASHBOARD/FIXED_OKR2/INPUT/'

# Function to generate the folder path and file name based on the previous month and year
def generate_folderpath():
    today = datetime.now()
    if today.month == 1:  # January
        previous_month = 12  # December
        year = today.year - 1  # Previous year
    else:
        previous_month = today.month - 1
        year = today.year  # Current year
    # previous_month = 7
    formatted_month = str(previous_month).zfill(2)
    remote_path = f"{ookla_path}/"
    local_path = f"{local_directory}OOKLA/{year}/{formatted_month}/"
    filename_format = f"FixedNetworkPerformance_{year}-{formatted_month}"
    return remote_path, local_path, filename_format


def sftp_download_file():
    """Test SFTP connection and download specified files."""
    try:
        files_to_download = ["NTG_DATABASE_COMMON_FIELD.xlsx", "GPON_MAPS.csv"]

        # Connect without password for public key authentication
        with pysftp.Connection(host=sftp_hostname, port=sftp_port, username=sftp_username) as sftp:
            logging.info("Connection successfully established.")

            # Change to the desired remote directory
            sftp.cwd(input_path)
            logging.info(f"Changed to remote directory: {input_path}")

            for file in files_to_download:
                remote_file = input_path + file
                local_file = local_directory + file

                sftp.get(remote_file, local_file)
                logging.info(f"File {remote_file} successfully downloaded to {local_file}.")
    except Exception as e:
        logging.error(f"Error during SFTP operation: {e}")

def sftp_download_shp():
    """Download a folder from SFTP server."""
    remote_path = input_path + "PH_BRGY_SHAPEFILE/"
    local_path = local_directory + "SHAPEFILE/"

    try:
        # Connect to the SFTP server
        with pysftp.Connection(host=sftp_hostname, port=sftp_port, username=sftp_username) as sftp:
            logging.info("Connection successfully established.")

            # Change to the desired remote directory
            sftp.cwd(remote_path)
            logging.info(f"Changed to remote directory: {remote_path}")

            # List the files in the directory
            remote_files = sftp.listdir()

            # Download each file
            for file_name in remote_files:

                remote_file_path = remote_path + file_name
                local_file_path = local_path + file_name
                os.makedirs(local_path, exist_ok=True)

                sftp.get(remote_file_path, local_file_path)
                logging.info(f"File {file_name} successfully")

    except Exception as e:
        logging.error(f"Error during SFTP operation: {e}")

def sftp_download_ookla():
    """Download a folder from SFTP server."""
    remote_path, local_path, filename_format = generate_folderpath() 
    try:
        # Connect to the SFTP server
        with pysftp.Connection(host=sftp_hostname, port=sftp_port, username=sftp_username) as sftp:
            logging.info("Connection successfully established.")
            # Change to the desired remote directory
            sftp.cwd(remote_path)
            logging.info(f"Changed to remote directory: {remote_path}")
            # List the files in the directory
            remote_files = sftp.listdir()
            # Download each file
            for file_name in remote_files:
                if file_name.startswith(filename_format):
                    remote_file_path = remote_path + file_name
                    local_file_path = local_path + file_name
                    os.makedirs(local_path, exist_ok=True)
                    sftp.get(remote_file_path, local_file_path)
                    logging.info(f"File {file_name} successfully downloaded to {local_file_path}.")
                else:
                    pass
    except Exception as e:
        logging.error(f"Error during SFTP operation: {e}")



if __name__ == '__main__':
    # Will comment out since these files are not updated regularly. Requires one time download only unless deleted.
    # sftp_download_file()
    # sftp_download_shp()
    sftp_download_ookla()
