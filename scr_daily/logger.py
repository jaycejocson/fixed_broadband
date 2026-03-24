import logging
import os
import sys

def setup_logger(log_filename='fixed_okr2.log'):
    # Set up log directory
    log_dir = '/apps/DASHBOARD/FIXED_OKR2/LOGS'
    os.makedirs(log_dir, exist_ok=True)
    # Create the full path for the log file
    log_file = os.path.join(log_dir, log_filename)
    logging.basicConfig(
        level=logging.INFO,
        format='%(asctime)s - %(levelname)s - %(message)s',
        handlers=[
            logging.FileHandler(log_file),
            logging.StreamHandler(sys.stdout)  # Also log to console
        ]
    )
    return logging
