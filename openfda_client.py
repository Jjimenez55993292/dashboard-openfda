# openfda_client.py
from datetime import datetime, timedelta
from typing import Optional, Tuple

import pandas as pd
import requests

from config import BASE_URL, MAX_SAMPLE_ROWS, TIMEOUT


def build_date_search(lookback_days: int, year: Optional[int] = None):
    """
    Build the openFDA receivedate range clause.

    Returns:
        search_core (str): e.g. "receivedate:[20240101 TO 20240131]"
        start_date (date)
        end_date (date)

    If `year` is provided we use the full calendar year.
    Otherwise we use the last `lookback_days` days.
    """
    today = datetime.today().date()

    if year is not None:
        start_date = datetime(year, 1, 1).date()
        end_date = datetime(year, 12, 31).date()
    else:
        end_date = today
        start_date = today - timedelta(days=lookback_days)

    start = start_date.strftime("%Y%m%d")
    end = end_date.strftime("%Y%m%d")

    # NOTE: spaces around TO; requests will URL-encode them.
    search_core = f"receivedate:[{start} TO {end}]"
    return search_core, start_date, end_date


def add_optional_filters(search_core: str,
                         drug_name: Optional[str],
                         reaction: Optional[str]) -> str:
    """Attach optional drug name and reaction filters to the base search."""
    parts = [search_core]

    if drug_name:
        parts.append(f'patient.drug.medicinalproduct:"{drug_name}"')
    if reaction:
        parts.append(f'patient.reaction.reactionmeddrapt:"{reaction}"')

    return " AND ".join(parts)


def safe_get(params: dict) -> Tuple[Optional[dict], Optional[str]]:
    """Call openFDA with basic error handling."""
    try:
        resp = requests.get(BASE_URL, params=params, timeout=TIMEOUT)
        if resp.status_code != 200:
            return None, f"API error {resp.status_code}: {resp.text[:300]}"
        return resp.json(), None
    except Exception as e:
        return None, f"Request failed: {e}"


def fetch_sample_reports(search: str,
                         limit: int = MAX_SAMPLE_ROWS):
    """
    Get a sample of individual reports (for table and KPIs).

    Returns:
        df (DataFrame)
        total (int) -> API total count
        err (str | None)
    """
    params = {"search": search, "limit": limit}
    data, err = safe_get(params)
    if err or not data or "results" not in data:
        return pd.DataFrame(), 0, (err or "No results")

    total = data.get("meta", {}).get("results", {}).get("total", 0)
    rows = data["results"]

    records = []
    for r in rows:
        receivedate = r.get("receivedate")
        serious = r.get("serious")
        country = r.get("primarysourcecountry") or r.get("occurcountry")

        drugs = r.get("patient", {}).get("drug", []) or []
        drug_names = [d.get("medicinalproduct") for d in drugs
                      if d.get("medicinalproduct")]

        reactions = r.get("patient", {}).get("reaction", []) or []
        rx_terms = [rx.get("reactionmeddrapt") for rx in reactions
                    if rx.get("reactionmeddrapt")]

        records.append(
            {
                "receivedate": receivedate,
                "serious": serious,
                "country": country,
                "drug_names": ", ".join(sorted(set(drug_names))) if drug_names else None,
                "reactions": ", ".join(sorted(set(rx_terms))) if rx_terms else None,
            }
        )

    df = pd.DataFrame.from_records(records)
    if not df.empty:
        df["receivedate"] = pd.to_datetime(
            df["receivedate"], format="%Y%m%d", errors="coerce"
        )

    return df, total, None


def fetch_time_series(search: str, expected_days: int):
    """
    Use openFDA's count endpoint to get daily counts of events over time
    via count=receivedate.
    """
    bucket_limit = min(max(expected_days + 10, 30), 1000)
    params = {
        "search": search,
        "count": "receivedate",
        "limit": bucket_limit,
    }
    data, err = safe_get(params)
    if err or not data or "results" not in data:
        return pd.DataFrame(), (err or "No time-series data")

    rows = data["results"]
    ts_records = []
    for row in rows:
        term = row.get("time") or row.get("term")
        count = row.get("count", 0)
        if term:
            ts_records.append(
                {"date": pd.to_datetime(term, format="%Y%m%d"), "count": count}
            )

    ts_df = pd.DataFrame(ts_records)
    if not ts_df.empty:
        ts_df = ts_df.sort_values("date")

    return ts_df, None
