import os
import pandas as pd
import numpy as np
from datetime import datetime
from date_util import *
from getdata import *
from logger import setup_logger

logger = setup_logger('daily_format.log')

def OKR2_OOkla_DB(df, date):
    """Pivot and transform Globe data to OKR2 format."""
    logger.info("Filtering ISP = Globe and cleaning TERRITORY column...")
    df = df[df['ISP'] == 'Globe'].copy()
    df['TERRITORY'] = 'T' + df['TERRITORY'].astype(str).str.strip(".0")
    df['WEIGHTED_CONSISTENCY'] = df['USER_COUNT'] * df['CONSISTENCY_SCORE']

    logger.info("Pivoting data...")
    agg_df = df.pivot_table(
        values=['USER_COUNT', 'WEIGHTED_CONSISTENCY'],
        index=['DATE', 'TERRITORY'],
        aggfunc='sum'
    ).reset_index()

    agg_df['CS'] = agg_df['WEIGHTED_CONSISTENCY'] / agg_df['USER_COUNT']

    logger.info("Building final DataFrame for DB upload...")

    output_df = pd.DataFrame()
    output_df['ID'] = agg_df.apply(
        lambda row: f"KPI_2025_{date}_{row['TERRITORY']}",
        axis=1
    )
    output_df['KPI'] = round(agg_df['CS'] * 100, 2)
    output_df['created_time'] = datetime.now().strftime('%Y-%m-%d %H:%M:%S')

    logger.info("Transformation complete.")
    logger.info(f"{output_df}")
    return output_df


if __name__ == '__main__':
    base_dir = '/apps/DASHBOARD/FIXED_OKR2/'
    output_dir = os.path.join(base_dir, "OUTPUT", "daily")

    date = get_day_offset()

    file_path = os.path.join(output_dir, f"ookla_fixed_overall_town_level_{date}.csv")
    logger.info(f"Reading file: {file_path}")

    df = pd.read_csv(file_path)

    final_df = OKR2_OOkla_DB(df, date)

    output_file = os.path.join(output_dir, f"ookla_fixed_cs_{date}.csv")
    final_df.to_csv(output_file, index=False)
    logger.info(f"Saved output to {output_file}")
