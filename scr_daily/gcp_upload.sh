#!/bin/bash

upload_to_gcs() {
  local LOCAL_PATH=$1
  local BUCKET_PATH=$2

  echo "$(date +'%Y-%m-%d %H:%M:%S') - Uploading file: $LOCAL_PATH to $BUCKET_PATH"

  if [ ! -f "$LOCAL_PATH" ]; then
    echo "$(date +'%Y-%m-%d %H:%M:%S') - ERROR: Local file does not exist: $LOCAL_PATH"
    return 1
  fi

  gsutil cp "$LOCAL_PATH" "$BUCKET_PATH"

  if [ $? -eq 0 ]; then
    echo "$(date +'%Y-%m-%d %H:%M:%S') - SUCCESS: File $(basename "$LOCAL_PATH") uploaded to $BUCKET_PATH"
  else
    echo "$(date +'%Y-%m-%d %H:%M:%S') - ERROR: Upload failed for $LOCAL_PATH to $BUCKET_PATH"
    return 1
  fi
}

upload_gcp() {
  local LOCAL_PATH=$1
  local FOLDER_NAME=$2
  local FILE_NAME=$3

  local CT31_STG="gs://glo-ntg-nai-st-gcs-storage-ct31/${FOLDER_NAME}/staging/${FILE_NAME}"
  local CT31_STR="gs://glo-ntg-nai-st-gcs-storage-ct31/${FOLDER_NAME}/storing/"
  local CT32_STG="gs://glo-ntg-nai-pd-gcs-storage-ct32/${FOLDER_NAME}/staging/${FILE_NAME}"
  local CT32_STR="gs://glo-ntg-nai-pd-gcs-storage-ct32/${FOLDER_NAME}/storing/"

  echo "$(date +'%Y-%m-%d %H:%M:%S') - Uploading $LOCAL_PATH to multiple buckets under folder: ${FOLDER_NAME}"

  upload_to_gcs "$LOCAL_PATH" "$CT31_STG" || return 1
  upload_to_gcs "$LOCAL_PATH" "$CT31_STR" || return 1
  upload_to_gcs "$LOCAL_PATH" "$CT32_STG" || return 1
  upload_to_gcs "$LOCAL_PATH" "$CT32_STR" || return 1

  echo "$(date +'%Y-%m-%d %H:%M:%S') - All uploads completed for $LOCAL_PATH under ${FOLDER_NAME}"
}
