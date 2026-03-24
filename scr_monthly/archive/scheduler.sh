#!/bin/bash

echo "Running scheduler.sh at $(date)" 

# Determine the current month and year
current_month=$(date +"%m")
current_year=$(date +"%Y")

# Adjust year if running in January
if [ "$current_month" -eq "01" ]; then
    year=${YEAR:-$(($current_year - 1))}
else
    year=${YEAR:-$current_year}
fi

month=${MONTH:-$(date -d "1 month ago" +"%m")}

cd /apps/DASHBOARD/FIXED_OKR2

echo "Fetching data from 70"
python3 getdata_nw.py

echo "Fetching data from 209"
python3 getdata_new.py

# Run your Python script with the configured month and year
echo "Running main.py" 
echo "PERIOD: ${month} ${year}" 
# python3 main.py --month "$month" --year "$year"
python3 OKR2_OLT_MAPPING.py --month "$month" --year "$year"
python3 OKR2_TOWN_PERFORMANCE.py --month "$month" --year "$year"
python3 OKR2_OOKLA.py --month "$month" --year "$year"

echo "Transferring output files" 
echo "PERIOD: ${month} ${year}"
python3 putdata.py

echo "Deleting files" 
python3 deletedata.py
         