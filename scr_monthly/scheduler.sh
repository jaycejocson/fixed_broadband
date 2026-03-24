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
echo "PERIOD: ${month} ${year}" 

# /apps/DASHBOARD/jes_env/bin/python3 main.py "$day"
# source /apps/DASHBOARD/jes_env/bin/activate

source /apps/DASHBOARD/FIXED_OKR2/scr_weekly/fixed_ookla/bin/activate

cd /apps/DASHBOARD/FIXED_OKR2/scr_monthly

# echo "Fetching data from 70"
# python3 getdata_nw.py

# echo "Fetching data from 209"
# python3 getdata.py

# Run your Python script with the configured month and year
# echo "OKR2_OLT_MAPPING.py" 
# python3 OKR2_OLT_MAPPING.py 
# echo "OKR2_TOWN_PERFORMANCE.py" 
# python3 OKR2_TOWN_PERFORMANCE.py
# echo "OKR2_OOKLA.py" 
# python3 OKR2_OOKLA.py 
 
gcloud config set project globe-ntg-ntgfs-pd
echo "Transferring output files" 
python3 putdata.py

echo "Deleting files" 
# python3 deletedata.py