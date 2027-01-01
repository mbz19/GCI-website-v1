# app/clock.py
# The club runs on Georgetown time, but a hosting server's own clock is usually UTC.

from datetime import datetime
from zoneinfo import ZoneInfo

EASTERN = ZoneInfo("America/New_York")


def now():
    """The current Eastern time, without a time zone attached, like the timestamps in the sheets."""
    return datetime.now(EASTERN).replace(tzinfo=None)


def parse_date(value):
    """Reads 2027-01-20 (what the app writes) or 1/20/2027 (what people type in a sheet)."""
    text = str(value or "").strip()
    for pattern in ("%Y-%m-%d", "%m/%d/%Y"):
        try:
            return datetime.strptime(text, pattern).date()
        except ValueError:
            pass
    return None


def parse_time(value):
    """Reads 20:00 (what the app writes) or 8:00 PM (what people type in a sheet)."""
    text = str(value or "").strip().upper()
    for pattern in ("%H:%M", "%H:%M:%S", "%I:%M %p", "%I:%M:%S %p", "%I %p"):
        try:
            return datetime.strptime(text, pattern).time()
        except ValueError:
            pass
    return None
