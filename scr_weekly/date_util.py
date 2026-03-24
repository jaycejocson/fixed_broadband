from datetime import datetime, timedelta

def get_last_week_range(weeks_ago=5):
    today = datetime.today()
    # Find this week's Monday
    this_week_monday = today - timedelta(days=today.weekday())
    # Get target week's Monday
    target_week_monday = this_week_monday - timedelta(days=7 * weeks_ago)
    # Start and end date
    start_date = target_week_monday.strftime('%Y-%m-%d')
    target_week_sunday = target_week_monday + timedelta(days=6)
    end_date = target_week_sunday.strftime('%Y-%m-%d')
    # ISO week number
    week_num = target_week_monday.isocalendar()[1]

    return start_date, end_date, week_num

if __name__ == '__main__':
    print(get_last_week_range())          # Last week
    print(get_last_week_range(weeks_ago=2))  # 2 weeks ago
