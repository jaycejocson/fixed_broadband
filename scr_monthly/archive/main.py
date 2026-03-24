import subprocess
import time
from datetime import datetime
import argparse

# Set up argument parsing
parser = argparse.ArgumentParser(description="Process some dates.")
parser.add_argument("--year", type=int, help="The year to process")
parser.add_argument("--month", type=int, help="The month to process (1-12)")

args = parser.parse_args()

# Calculate the current year and month if not set
today = datetime.today()
current_year = today.year
current_month = today.month

# Use the provided arguments or default to previous month and year
year = args.year if args.year is not None else (current_year - 1 if current_month == 1 else current_year)
month = args.month if args.month is not None else (12 if current_month == 1 else current_month - 1)

# Ensure the month is formatted as two digits
month = f"{month:02}"

# Print header indicating which month and year is being processed
print(f"Processing data for month: {month} of year: {year}")

# Function to run a script and measure its runtime
def run_script(script_name):
    print(f"Running {script_name}...")
    
    start_time = time.time()  # Record start time
    subprocess.run(["python3", script_name, "--month", month, "--year", str(year)], check=True)
    end_time = time.time()  # Record end time
    
    elapsed_time = end_time - start_time  # Calculate elapsed time

    # Print start time, end time, and elapsed time
    print(f"{script_name} start time: {time.strftime('%Y-%m-%d %H:%M:%S', time.localtime(start_time))}")
    print(f"{script_name} end time: {time.strftime('%Y-%m-%d %H:%M:%S', time.localtime(end_time))}")
    print(f"{script_name} completed in {elapsed_time:.2f} seconds.")
    print()

run_script("OKR2_OLT_MAPPING.py")
time.sleep(60)
run_script("OKR2_TOWN_PERFORMANCE.py")
time.sleep(60)
run_script("OKR2_OOKLA.py")
