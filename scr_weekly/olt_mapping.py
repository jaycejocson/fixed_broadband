import os
import logging
import pandas as pd
import geopandas as gpd
from shapely import wkt
from shapely.geometry import Point

# Custom functions
from date_util import *
from getdata import generate_date_range
from logger import *

setup_logger('olt_mapping.log')

def generate_gdf(gdf_path, date_list, parquet_folder, ph_brgy_map_gdf, brgy_tag, nap_maps_gdf):
    """Process parquet files matching dates, join to maps, output CSV"""

    # Clear any old output
    with open(gdf_path, 'w'):
        pass

    # ✅ Collect all available parquet files for the dates
    parquet_files = [f for f in os.listdir(parquet_folder) if any(date in f for date in date_list)]
    logging.info(f"Files found: {len(parquet_files)} -> {parquet_files}")

    # ✅ Build a map of dates -> files found
    found_dates = {date: None for date in date_list}

    for f in parquet_files:
        for date in date_list:
            if date in f:
                found_dates[date] = f

    # ✅ Check that ALL expected dates are found AND non-empty
    missing = []
    empty = []

    for date, f in found_dates.items():
        if f is None:
            missing.append(date)
        else:
            f_path = os.path.join(parquet_folder, f)
            if os.stat(f_path).st_size == 0:
                empty.append(f)

    if missing or empty:
        logging.error(f"❌ Missing files for dates: {missing}")
        logging.error(f"❌ Empty files detected: {empty}")
        raise RuntimeError("FAIL-SAFE TRIGGERED: Weekly parquet files incomplete or corrupt!")

    logging.info(f"✅ All expected files found and valid for {len(date_list)} days")

    # ✅ Now safe to run processing
    ookla_cols = ['ts_result', 'ts_result_received', 'attr_location_timezone',
       'id_result', 'guid_result', 'id_device', 'attr_provider_name',
       'attr_provider_name_common', 'id_platform', 'id_connection_type',
       'attr_location_latitude', 'attr_location_longitude',
       'attr_location_altitude', 'attr_location_accuracy_m',
       'attr_location_age_ms', 'id_location_type', 'attr_place_name',
       'attr_place_country', 'attr_place_country_code', 'attr_place_region',
       'attr_place_subregion', 'attr_place_subsubregion',
       'attr_place_postal_code', 'attr_browser_agent', 'attr_test_method',
       'attr_test_ip_version', 'attr_result_test_source',
       'id_connection_net_speed', 'attr_network_ipv4_address',
       'attr_network_ipv6_address', 'attr_network_asn',
       'attr_wifi_mac_manufacturer', 'attr_wifi_frequency_mhz',
       'attr_wifi_channel_width_mhz', 'is_wifi_5ghz',
       'is_wifi_24ghz_band_supported', 'is_wifi_5ghz_supported',
       'is_wifi_6ghz_band_supported', 'is_wifi_60ghz_band_supported',
       'attr_wifi_base_station_id', 'attr_wifi_rssi_dbm',
       'attr_wifi_rx_link_speed_mbps', 'attr_wifi_tx_link_speed_mbps',
       'attr_wifi_max_supported_rx_link_speed_mbps',
       'attr_wifi_max_supported_tx_link_speed_mbps', 'attr_wifi_standard',
       'id_wifi_standard', 'val_download_mbps', 'val_upload_mbps',
       'val_latency_min_ms', 'val_latency_iqm_ms', 'val_latency_max_ms',
       'val_multiserver_latency_ms', 'val_download_latency_min_ms',
       'val_download_latency_iqm_ms', 'val_download_latency_max_ms',
       'val_upload_latency_min_ms', 'val_upload_latency_iqm_ms',
       'val_upload_latency_max_ms', 'num_packet_loss_sent',
       'num_packet_loss_received', 'metric_packet_loss_percent',
       'num_traceroute_hops', 'attr_traceroute0_ip_address',
       'val_traceroute0_latency_ms', 'attr_traceroute1_ip_address',
       'val_jitter_ms', 'val_multiserver_jitter_ms', 'attr_device_model',
       'attr_device_manufacturer', 'attr_device_chipset',
       'attr_device_chipset_manufacturer', 'attr_device_radio',
       'attr_device_ram_mb', 'attr_device_storage_mb',
       'attr_device_system_memory_mb', 'attr_device_processor_count',
       'attr_device_processor_type', 'attr_device_processor_frequency',
       'attr_app_version', 'attr_device_os_version', 'attr_server_name',
       'attr_server_country_code', 'attr_server_sponsor_name',
       'attr_server_latitude', 'attr_server_longitude',
       'attr_server_distance_km', 'is_server_auto_selected',
       'is_server_on_network', 'num_server_download', 'is_network_vpn',
       'is_portal_included', 'attr_portal_categories',
       'attr_sim_operator_common_name', 'attr_sim_operator_name_raw',
       'attr_connection_type_string', 'attr_connection_link_speed',
       'num_test_download_threads', 'num_test_upload_threads'
       ]

    for date, parquet_file in found_dates.items():
        parquet_path = os.path.join(parquet_folder, parquet_file)
        logging.info(f"Processing {parquet_file}")

        parquet_df = pd.read_parquet(parquet_path)
        parquet_df = parquet_df[ookla_cols]

        geometry = [Point(lon, lat) for lon, lat in zip(
            parquet_df['attr_location_longitude'], parquet_df['attr_location_latitude']
        )]
        parquet_gdf = gpd.GeoDataFrame(parquet_df, geometry=geometry, crs='EPSG:4326').to_crs('EPSG:3123')

        joined_gdf = gpd.sjoin(
            parquet_gdf,
            ph_brgy_map_gdf[['Brgy_PSGC', 'geometry']],
            how='left',
            predicate='within'
        ).drop(columns=['index_right'])

        joined_gdf = joined_gdf.merge(
            brgy_tag, how='left', left_on='Brgy_PSGC', right_on='Barangay PSGC'
        ).drop(columns=['Brgy_PSGC'])

        joined_gdf = gpd.sjoin_nearest(
            joined_gdf, nap_maps_gdf, how='left',
            distance_col="distance", max_distance=500
        )
        joined_gdf.sort_values(by=['distance', 'Cabinet'], inplace=True)
        joined_gdf.drop_duplicates(subset=['id_result'], keep='first', inplace=True)
        joined_gdf.drop(columns=['index_right', 'distance', 'geometry'], inplace=True)

        fcols = joined_gdf.select_dtypes('float').columns
        icols = joined_gdf.select_dtypes('integer').columns
        joined_gdf[fcols] = joined_gdf[fcols].apply(pd.to_numeric, downcast='float')
        joined_gdf[icols] = joined_gdf[icols].apply(pd.to_numeric, downcast='integer')

        file_empty = not os.path.exists(gdf_path) or os.stat(gdf_path).st_size == 0
        with open(gdf_path, 'a') as f:
            joined_gdf.to_csv(f, mode='a', header=file_empty, index=False)

        logging.info(f"✅ {parquet_file} done & appended to {gdf_path}")


if __name__ == '__main__':
    base_dir = '/apps/DASHBOARD/FIXED_OKR2/'
    input_dir = os.path.join(base_dir, "INPUT", "weekly")
    shp_dir = os.path.join(input_dir, "shp")
    output_dir = os.path.join(base_dir, "OUTPUT", "weekly")

    start_date, end_date, week_num = get_last_week_range()
    date_list = generate_date_range(start_date, end_date)

    logging.info("Reading Shapefile...")
    shapefile_path = os.path.join(shp_dir, "Philippine Barangay Map 2019 V3_region.shp")
    ph_brgy_map_gdf = gpd.read_file(shapefile_path).to_crs('EPSG:3123')
    logging.info(ph_brgy_map_gdf.info())

    logging.info("Reading Barangay Town Tagging...")
    v18_cols = ['Barangay PSGC', 'Town (City/Municipality) PSGC)',
                'Town (City/Municipality) Name', 'Province',
                'Globe-Defined Region', 'Territory']
    brgy_tag = pd.read_excel(
        os.path.join(input_dir, "NTG_DATABASE_COMMON_FIELD.xlsx"),
        sheet_name='Barangay Tagging V2',
        usecols=v18_cols,
        engine='openpyxl'
    )
    logging.info(f"Barangay Tagging shape: {brgy_tag.shape}")

    logging.info("Reading NAP Maps CSV...")
    nap_maps_df = pd.read_csv(os.path.join(input_dir, "GPON_MAPS.csv"))
    nap_maps_df['geometry'] = nap_maps_df['geometry'].apply(wkt.loads)
    nap_maps_gdf = gpd.GeoDataFrame(nap_maps_df, geometry='geometry', crs='EPSG:4326').to_crs('EPSG:3123')
    nap_maps_gdf.rename(columns={'OLT Name': 'Cabinet'}, inplace=True)
    logging.info(f"NAP Maps shape: {nap_maps_gdf.shape}")

    gdf_filename = f"tagged_fixed_network_performance_for_wk{week_num}.csv"
    gdf_path = os.path.join(output_dir, gdf_filename)

    os.makedirs(output_dir, exist_ok=True)
    logging.info(f"Output directory verified/created: {output_dir}")

    generate_gdf(
        gdf_path=gdf_path,
        date_list=date_list,
        parquet_folder=input_dir,
        ph_brgy_map_gdf=ph_brgy_map_gdf,
        brgy_tag=brgy_tag,
        nap_maps_gdf=nap_maps_gdf
    )
