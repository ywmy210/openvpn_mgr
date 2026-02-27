"""Time utility functions."""
from datetime import datetime
from pytz import timezone
import pytz


# Timezone for Asia/Shanghai
TZ = timezone('Asia/Shanghai')


def now():
    """Get current time in Asia/Shanghai timezone."""
    return datetime.now(TZ)


def utc_to_local(utc_dt):
    """Convert UTC datetime to local time (Asia/Shanghai)."""
    if utc_dt is None:
        return None
    
    if utc_dt.tzinfo is None:
        utc_dt = utc_dt.replace(tzinfo=pytz.UTC)
    
    return utc_dt.astimezone(TZ)


def format_datetime(dt, fmt='%Y-%m-%d %H:%M:%S'):
    """Format datetime for display."""
    if dt is None:
        return None
    
    local_dt = utc_to_local(dt)
    return local_dt.strftime(fmt)


def parse_datetime(dt_str, fmt='%Y-%m-%d %H:%M:%S'):
    """Parse datetime string to datetime object."""
    return datetime.strptime(dt_str, fmt).replace(tzinfo=TZ)
