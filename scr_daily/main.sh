#!/bin/bash

# Use PH timezone to avoid server timezone surprises
export TZ="Asia/Manila"

echo "Server time: $(date)"
echo "Timezone: $TZ"

for i in {3..23}; do
  day=$(date -d "$i days ago" '+%Y-%m-%d')
  echo "Processing for $day"
  /usr/bin/python3 main.py "$day"
done

# day=$(date -d "2 days ago" '+%Y-%m-%d')
# echo "Processing for $day"
# /apps/DASHBOARD/jes_env/bin/python3 main.py "$day"
