import pysftp
import logging
from datetime import datetime, timedelta
import os

# Set up logging
logging.basicConfig(level=logging.DEBUG, format='%(asctime)s - %(levelname)s - %(message)s')

# SFTP parameters
sftp_hostname = '10.8.73.70'
sftp_port = 22
sftp_username = 'dash'
remote_dir = '/apps/DASHBOARD/ookla_ws2/reports/fixed_consistency_score/'
local_dir = '/apps/DASHBOARD/FIXED_OKR2/INPUT/'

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
    remote_fname = f"Fixed_Globe_Consistency_{year}-{formatted_month}-01.csv"
    return remote_fname


def sftp_download_file():
    """Test SFTP connection and download specified files."""
    try:
        file = generate_filename()

        # Connect without password for public key authentication
        with pysftp.Connection(host=sftp_hostname, port=sftp_port, username=sftp_username) as sftp:
            logging.info("Connection successfully established.")

            # Change to the desired remote directory
            sftp.cwd(remote_dir)
            logging.info(f"Changed to remote directory: {remote_dir}")

            remote_file = remote_dir + file
            local_file = local_dir + file

            sftp.get(remote_file, local_file)
            logging.info(f"File {remote_file} successfully downloaded to {local_file}.")
    except Exception as e:
        logging.error(f"Error during SFTP operation: {e}")


if __name__ == '__main__':
    sftp_download_file()
