from datetime import datetime as dt

def todays_date() -> str:
    """
    Returns the current date.

    Returns:
        str: Today's date in YYYY-MM-DD format.
    """
    return dt.now().strftime("%Y-%m-%d")