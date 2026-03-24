from datetime import datetime, timedelta

def get_day_offset(days_ago=3):
    """
    Get date range for a single day ago (or custom days ago).
    Returns: (start_date, end_date, ISO_week_num)
    """
    today = datetime.today()
    target_day = today - timedelta(days=days_ago)
    date_processed = target_day.strftime('%Y-%m-%d')
    return date_processed


if __name__ == '__main__':
    print(get_day_offset())          # Yesterday by default
    print(get_day_offset(days_ago=2))  # 2 days ago
