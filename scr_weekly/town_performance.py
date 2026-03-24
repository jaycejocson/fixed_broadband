import os
import logging
import pandas as pd
import numpy as np

from date_util import *
from putdata_gcs_weekly import *
from getdata import generate_date_range

from logger import *
setup_logger('town_performance.log')

def process_town_performance(input_file, output_file, week_num):
    logging.info("Loading Data")
    ookla_df = pd.read_csv(input_file, low_memory=False)
    ookla_df['ts_result'] = pd.to_datetime(ookla_df['ts_result']).dt.date


    # Filter top providers and fixed broadband only
    top_provider_gps_ookla_df = ookla_df[
        (ookla_df['id_location_type'] == 1) &
        (ookla_df['attr_provider_name_common'].isin(['Globe', 'PLDT', 'PLDT Home Fiber', 'Converge'])) &
        (~ookla_df['attr_portal_categories'].isin([np.nan, 'Mobile Broadband']))
    ]

    logging.info("Adding WiFi Frequency Band Columns")
    top_provider_gps_ookla_df['Wifi Frequency Band'] = top_provider_gps_ookla_df['attr_wifi_frequency_mhz'].apply(
        lambda x: '2.4GHz' if (2000 <= x < 3000) else '5GHz' if (5000 <= x < 6000) else 'invalid'
    )

    top_provider_gps_ookla_df['5GHz_Users'] = top_provider_gps_ookla_df['Wifi Frequency Band'].apply(
        lambda x: 1 if x == '5GHz' else 0 if x == '2.4GHz' else None
    )

    logging.info("Calculating Metrics")
    top_provider_gps_ookla_df['test_value'] = np.where(
        (top_provider_gps_ookla_df['val_download_mbps'] >= 25) &
        (top_provider_gps_ookla_df['val_upload_mbps'] >= 3), 1, 0
    )

    top_provider_gps_ookla_df['portal_categories'] = np.where(
        top_provider_gps_ookla_df['attr_portal_categories'].isnull() |
        (top_provider_gps_ookla_df['attr_portal_categories'] == 'Mobile Broadband'), 0, 1
    )

    fixed_columns = [
        'id_device', 'portal_categories', 'attr_provider_name_common', 'id_location_type',
        'Territory', 'Province', 'Town (City/Municipality) PSGC)'
    ]

    grouped = top_provider_gps_ookla_df.groupby(fixed_columns)

    sum_values = grouped['test_value'].sum()
    count_values = grouped['test_value'].count()

    consistency_score = (
        (sum_values / count_values >= 0.5).astype(int).reset_index(name='consistency_score')
    )
    download_speed_mbps = grouped['val_download_mbps'].mean().reset_index(name='download_speed_mbps')
    upload_speed_mbps = grouped['val_upload_mbps'].mean().reset_index(name='upload_speed_mbps')
    multiserver_latency_ms = grouped['val_multiserver_latency_ms'].mean().reset_index(name='multiserver_latency_ms')

    logging.info("Aggregating by Town")
    group_by_columns = [
        'attr_provider_name_common', 'Town (City/Municipality) PSGC)', 'Town (City/Municipality) Name', 
        'Province', 'Territory', 'Globe-Defined Region'
        ]

    aggregation_functions = {
        'id_result': pd.Series.nunique,
        'id_device': pd.Series.nunique,
        '5GHz_Users': 'mean'
    }

    result_df = top_provider_gps_ookla_df.groupby(group_by_columns, as_index=False).agg(aggregation_functions)

    logging.info("Merging DataFrames")
    town_group_by = ['attr_provider_name_common', 'Town (City/Municipality) PSGC)', 'Territory']

    agg_consistency_df = consistency_score.groupby(town_group_by, as_index=False).agg({'consistency_score': 'mean'})
    agg_download_df = download_speed_mbps.groupby(town_group_by, as_index=False).agg({'download_speed_mbps': 'median'})
    agg_upload_df = upload_speed_mbps.groupby(town_group_by, as_index=False).agg({'upload_speed_mbps': 'median'})
    agg_latency_df = multiserver_latency_ms.groupby(town_group_by, as_index=False).agg({'multiserver_latency_ms': 'median'})

    result_df = result_df.merge(agg_consistency_df, on=town_group_by, how='left')
    result_df = result_df.merge(agg_download_df, on=town_group_by, how='left')
    result_df = result_df.merge(agg_upload_df, on=town_group_by, how='left')
    result_df = result_df.merge(agg_latency_df, on=town_group_by, how='left')

    print(result_df.columns)
    print(result_df)
    result_df = result_df.rename(columns={
        'attr_provider_name_common': 'ISP',
        'Town (City/Municipality) PSGC)': 'TOWN_PSGC',
        'Town (City/Municipality) Name': 'TOWN',
        'Territory': 'TERRITORY',
        'Province': 'PROVINCE',
        'Globe-Defined Region': 'REGION',
        # 'ts_result': 'DATE',
        'consistency_score': 'CONSISTENCY_SCORE',
        'id_device': 'USER_COUNT',
        'id_result': 'TEST_COUNT',
        'download_speed_mbps': 'DOWNLOAD_SPEED_MBPS',
        'upload_speed_mbps': 'UPLOAD_SPEED_MBPS',
        'multiserver_latency_ms': 'MULTISERVER_LATENCY_MS',
        '5GHz_Users': 'AVG_5GHZ_USERS'
    })

    result_df['CONNECTION_NET_TYPE'] = 'Overall'
    result_df['WEEK_NUM'] = week_num

    desired_columns = [
        'WEEK_NUM', 'ISP', 'TOWN_PSGC', 'TOWN', 'PROVINCE', 'TERRITORY',
        'REGION', 'CONNECTION_NET_TYPE', 'USER_COUNT', 'TEST_COUNT',
        'CONSISTENCY_SCORE', 'DOWNLOAD_SPEED_MBPS', 'UPLOAD_SPEED_MBPS',
        'MULTISERVER_LATENCY_MS', 'AVG_5GHZ_USERS'
    ]

    result_df = result_df[desired_columns]

    logging.info(f"Saving output to {output_file}")
    result_df.to_csv(output_file, index=False)
    logging.info("Done!")

if __name__ == '__main__':
    base_dir = '/apps/DASHBOARD/FIXED_OKR2/'
    input_dir = os.path.join(base_dir, "INPUT", "weekly")
    output_dir = os.path.join(base_dir, "OUTPUT", "weekly")

    start_date, end_date, week_num = get_last_week_range()
    date_list = generate_date_range(start_date, end_date)

    input_file = os.path.join(output_dir, f"tagged_fixed_network_performance_for_wk{week_num}.csv")
    output_file = os.path.join(output_dir, f"ookla_fixed_overall_town_level_wk{week_num}.csv")

    process_town_performance(input_file, output_file, week_num)

    # upload_gcs_t2(output_file, file_name)
