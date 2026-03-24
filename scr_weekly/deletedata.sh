#!/bin/bash

INPUT_FOLDER="/apps/DASHBOARD/FIXED_OKR2/INPUT/weekly"

echo "Trying to delete files matching: ${INPUT_FOLDER}/FixedNetworkPerformance*"

shopt -s nullglob  # So unmatched globs expand to nothing instead of literal pattern

files=(${INPUT_FOLDER}/FixedNetworkPerformance*)

if [ ${#files[@]} -eq 0 ]; then
  echo "No files found to delete."
else
  rm -v "${files[@]}"
fi


# Define output folder
OUTPUT_FOLDER="/apps/DASHBOARD/FIXED_OKR2/OUTPUT/weekly"

# Get today's week number
CURRENT_WEEK=$(date +%V)

# Compute WEEK -1 (handle week 1 edge case too)
LAST_WEEK=$((10#$CURRENT_WEEK - 1))
if [ "$LAST_WEEK" -eq 0 ]; then
  LAST_WEEK=52  # Or 53 depending on your ISO week system
fi

echo "Current week: ${CURRENT_WEEK}, Deleting files older than week: ${LAST_WEEK}"

# Loop over files, extract week number pattern, and remove if older
for file in "${OUTPUT_FOLDER}"/*; do
  if [[ -f "$file" ]]; then
    # Extract wkXX from filename
    if [[ "$file" =~ wk([0-9]+) ]]; then
      FILE_WEEK="${BASH_REMATCH[1]}"
      # Remove leading zeros
      FILE_WEEK=$((10#$FILE_WEEK))

      if [ "$FILE_WEEK" -lt "$LAST_WEEK" ]; then
        echo "Deleting $file (week $FILE_WEEK < $LAST_WEEK)"
        rm -v "$file"
      fi
    fi
  fi
done