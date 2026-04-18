import datetime

def analyze_dates(start_date_str, end_date_str):
    """
    Analyzes the trip dates for weekends and generates a crowd suggestion.
    """
    try:
        start_date = datetime.datetime.strptime(start_date_str, "%Y-%m-%d").date()
        end_date = datetime.datetime.strptime(end_date_str, "%Y-%m-%d").date()
        
        # Calculate days
        days = (end_date - start_date).days + 1
        if days <= 0:
            return -1, "Invalid date range.", False

        # Check for weekends
        has_weekend = False
        current_date = start_date
        while current_date <= end_date:
            if current_date.weekday() >= 5: # 5=Sat, 6=Sun
                has_weekend = True
                break
            current_date += datetime.timedelta(days=1)
            
        suggestion = None
        if has_weekend:
            # Suggest next Mon-Wed if possible
            days_to_monday = (7 - start_date.weekday()) % 7
            if days_to_monday == 0:
                days_to_monday = 7
            next_mon = start_date + datetime.timedelta(days=days_to_monday)
            next_end = next_mon + datetime.timedelta(days=days-1)
            suggestion = f"⚠️ Your trip spans a weekend which often brings heavy crowds. For a more peaceful visit, we suggest shifting to {next_mon.strftime('%b %d')} - {next_end.strftime('%b %d')}."
        else:
            suggestion = "✅ Great choice! Weekdays are generally less crowded, ensuring a peaceful experience."
            
        return days, suggestion, has_weekend

    except ValueError:
        return -1, "Invalid dates provided.", False
