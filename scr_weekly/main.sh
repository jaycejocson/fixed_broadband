#!/bin/bash

DIR="/apps/DASHBOARD/FIXED_OKR2"
LOGS_DIR="${DIR}/LOGS"
OUTPUT_DIR="${DIR}/OUTPUT/weekly"
NOW=$(date '+%Y-%m-%d_%H-%M-%S')
OUTLOG="$LOGS_DIR/scheduler.log"

echo "Running scheduler.sh at $(date)" | tee -a "$OUTLOG"

# Activate venv
source /apps/DASHBOARD/FIXED_OKR2/scr_weekly/fixed_ookla/bin/activate

# Compute WEEK_NUM = ISO week number - 1 (Monday-Sunday)
CURRENT_WEEK=$(date +%V)
WEEK_PROCESSED=$((10#$CURRENT_WEEK - 2))

# Handle edge case: if week number is 0, roll back to last ISO week (52 or 53)
if [ "$WEEK_PROCESSED" -eq 0 ]; then
  WEEK_PROCESSED=52
fi

echo "WEEK_NUM computed as $WEEK_PROCESSED" | tee -a "$OUTLOG"
export WEEK_NUM=$WEEK_PROCESSED

# Now your Python scripts can read $WEEK_NUM as an env var:
python3 /apps/DASHBOARD/FIXED_OKR2/scr_weekly/getdata.py | tee -a "$OUTLOG"
python3 /apps/DASHBOARD/FIXED_OKR2/scr_weekly/olt_mapping.py | tee -a "$OUTLOG"
python3 /apps/DASHBOARD/FIXED_OKR2/scr_weekly/town_performance.py | tee -a "$OUTLOG"
python3 /apps/DASHBOARD/FIXED_OKR2/scr_weekly/weekly_format.py | tee -a "$OUTLOG"

OUTPUT_FILE="${OUTPUT_DIR}/ookla_fixed_cs_wk${WEEK_PROCESSED}.csv"
echo $OUTPUT_FILE