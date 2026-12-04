"""Bounded retries for unavailable or malformed ESPN scoreboards."""
import json
import time
import requests

def fetch_scoreboard(fetch, url):
    for attempt in range(3):
        try:
            data = json.loads(fetch(url))
            if not isinstance(data, dict) or not isinstance(data.get('events'), list):
                raise ValueError('Missing scoreboard events list')
            return data
        except (requests.RequestException, ValueError) as error:
            if attempt == 2:
                raise ValueError('NBA scoreboard unavailable after 3 attempts: ' + url) from error
            time.sleep(2 ** attempt)


def fetch_parquet(fetch, url, optional=False):
    """Validate downloaded bytes before any forecast or result logs are written."""
    import io
    import pandas as pd
    for attempt in range(3):
        try:
            data = fetch(url, optional=True) if optional else fetch(url)
            if data is None and optional:
                return None
            if len(data) < 8 or data[:4] != b'PAR1' or data[-4:] != b'PAR1':
                raise ValueError('Source response is not a complete Parquet file')
            pd.read_parquet(io.BytesIO(data))
            return data
        except (requests.RequestException, ValueError, OSError) as error:
            if attempt == 2:
                raise ValueError('NBA Parquet source unavailable after 3 attempts: ' + url) from error
            time.sleep(2 ** attempt)
