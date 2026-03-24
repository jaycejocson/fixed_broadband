#!/bin/bash
export PATH=$PATH:/usr/bin:/snap/bin
# Run the BQ query and migrate to Google Cloud SQL
run_bigquery_to_sql() {
    local BIGQUERY_QUERY=$1
    local TABLE=$2
    local MYSQL_TABLE=$3
    local POSTGRESQL_TABLE=$4
    # bq_path = "/usr/bin/snap run google-cloud-sdk.bq"
    # gsutil_path = "/snap/bin/gsutil"
    # gcloud_path = "/snap/bin/gcloud"

    # Get Previous month and year
    source /apps/DASHBOARD/BQ_GCS_OKR/bin/prev_month_date.sh
    run_prev_month_date

    # Variables
    PROJECT_ID="globe-ntg-ntgfs-pd"
    DATASET_ID="ndm_zone3"
    TEMP_TABLE="temp_${TABLE}_${YEAR}${MONTH}"
    BUCKET_PATH="gs://nai_gsc/okr/"
    GCS_FILE="${TABLE}_${YEAR}${MONTH}.csv"
    GCS_FULL_PATH="${BUCKET_PATH}${GCS_FILE}"

    FULLY_QUALIFIED_TABLE=${PROJECT_ID}.${DATASET_ID}.${TABLE}
    echo " - Using BQ table: $FULLY_QUALIFIED_TABLE"

    echo "Setting GCloud properties"
    gcloud config set account "zrc@globe.com.ph"
    gcloud config set project "globe-ntg-ntgfs-pd" 

    # Truncate MySQL Table
    echo "Truncating MySQL table..."
    /apps/DASHBOARD/BQ_GCS_OKR/bin/eagleeye_mysql_truncate.sh "$MYSQL_TABLE"
    if [ $? -ne 0 ]; then
        echo "Error truncating MySQL table."
        exit 1
    fi

    echo "Waiting 1 minute to ensure MySQL truncate is fully completed..."
    # sleep 180

    # Query and save the results to a temporary table
    echo "Running BigQuery query and saving the result to a temporary table..."
    /usr/bin/snap run google-cloud-sdk.bq query \
    --use_legacy_sql=false \
    --destination_table="${PROJECT_ID}:${DATASET_ID}.${TEMP_TABLE}" \
    --replace \
    "$BIGQUERY_QUERY"

    # Check if BQ query was successful
    if [ $? -eq 0 ]; then
        echo "BigQuery query successful and results saved to $TEMP_TABLE."
    else
        echo "Error in running BigQuery query."
        exit 1
    fi

    # Extract temp table to GCS as CSV
    echo "Exporting BigQuery data from the temporary table to GCS..."
    /usr/bin/snap run google-cloud-sdk.bq extract \
    --destination_format=CSV \
    "${PROJECT_ID}:${DATASET_ID}.${TEMP_TABLE}" \
    "$GCS_FULL_PATH"
    /usr/bin/snap run google-cloud-sdk.bq rm -f "${PROJECT_ID}:${DATASET_ID}.${TEMP_TABLE}"


    # Remove the header from the CSV file
    echo "Removing header from the exported CSV file..."
    /snap/bin/gsutil cat "$GCS_FULL_PATH" | tail -n +2 | /snap/bin/gsutil cp - "$GCS_FULL_PATH.tmp" && \
    /snap/bin/gsutil mv "$GCS_FULL_PATH.tmp" "$GCS_FULL_PATH"

    # Check if the export to GCS was successful
    if [ $? -eq 0 ]; then
        echo "Data successfully exported to GCS at $GCS_FULL_PATH."
    else
        echo "Error in exporting data to GCS."
        exit 1
    fi

    # Import the file to Google Cloud SQL
    echo "Importing CSV into Google Cloud SQL..."
    
    /snap/bin/gcloud config set project globe-ntg-ntgfs-pd
    /snap/bin/gcloud sql import csv naidb "$GCS_FULL_PATH" --database=NTG_OKR --table=$MYSQL_TABLE --quote=22 --escape=5C --fields-terminated-by=2C --lines-terminated-by=0A -q
    # /snap/bin/gcloud sql import csv flowise-data "$GCS_FULL_PATH" --database=sample --table=$POSTGRESQL_TABLE --quote=22 --escape=5C --fields-terminated-by=2C -q

    # Check if the import was successful
    if [ $? -eq 0 ]; then
        echo "File successfully imported into Google Cloud SQL."
        echo "Done processing script."
    else
        echo "Error importing file to Google Cloud SQL."
        exit 1
    fi
}

