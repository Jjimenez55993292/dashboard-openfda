# config.py
from datetime import datetime

# -------- Core settings --------
BASE_URL = "https://api.fda.gov/drug/event.json"
DEFAULT_DAYS = 365          # default lookback window
MAX_SAMPLE_ROWS = 200       # max reports to pull for the table
TIMEOUT = 10                # seconds for API calls


# -------- UI options helpers --------
def get_year_options():
    """
    Dropdown options for Year.
    -1 means 'All years (use lookback window instead)'.
    """
    options = [{"label": "All years (by lookback)", "value": -1}]
    for y in range(2015, datetime.utcnow().year + 1):
        options.append({"label": str(y), "value": y})
    return options


LOOKBACK_OPTIONS = [
    {"label": "Last 30 days", "value": 30},
    {"label": "Last 90 days", "value": 90},
    {"label": "Last 180 days", "value": 180},
    {"label": "Last 365 days", "value": 365},
]
