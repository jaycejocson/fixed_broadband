import pandas as pd
import geopandas as gpd

# df = pd.read_parquet("FIXED_OKR2/INPUT/OOKLA/2026/01/FixedNetworkPerformance_2026-01-01.parquet")
# print(df.columns)
gdf = gpd.read_file("FIXED_OKR2/INPUT/SHAPEFILE/Philippine Barangay Map 2019 V4_region.shp")
# gdf = gpd.read_file("FIXED_OKR2/INPUT/SHAPEFILE/Philippine Barangay Map 2019 V4_region_updated3.shp")
# print(gdf.columns)
gdf = gdf.to_crs('EPSG:3123')
print(gdf.head())
# gdf.reset_index(drop=True, inplace=True)
# print(gdf)