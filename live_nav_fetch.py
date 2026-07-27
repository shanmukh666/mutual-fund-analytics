"""
Day 1 - Live NAV Fetch Script
Capstone Project I: Mutual Fund Analytics

What this script does:
1. Fetches live NAV history from mfapi.in for HDFC Top 100 Direct (125497)
2. Fetches live NAV history for 5 key schemes:
   SBI Bluechip, ICICI Bluechip, Nippon Large Cap, Axis Bluechip, Kotak Bluechip
3. Parses each JSON response and saves it as a raw CSV in data/raw/
4. Also writes one combined CSV of all schemes together for convenience

Usage:
    python live_nav_fetch.py

API reference:
    GET https://api.mfapi.in/mf/<scheme_code>
    Returns JSON: {"meta": {...}, "data": [{"date": ..., "nav": ...}, ...]}
"""

import time
from pathlib import Path

import pandas as pd
import requests

OUT_DIR = Path("data/raw")

# AMFI scheme codes
SCHEMES = {
    "HDFC_Top_100_Direct": 125497,
    "SBI_Bluechip": 119551,
    "ICICI_Bluechip": 120503,
    "Nippon_Large_Cap": 118632,
    "Axis_Bluechip": 119092,
    "Kotak_Bluechip": 120841,
}

BASE_URL = "https://api.mfapi.in/mf/{code}"
REQUEST_TIMEOUT = 10  # seconds
DELAY_BETWEEN_REQUESTS = 0.5  # seconds, be polite to the free API


def fetch_nav(scheme_code: int) -> dict:
    """Fetch NAV JSON data for a single scheme code."""
    url = BASE_URL.format(code=scheme_code)
    response = requests.get(url, timeout=REQUEST_TIMEOUT)
    response.raise_for_status()
    return response.json()


def nav_json_to_df(payload: dict, scheme_code: int) -> pd.DataFrame:
    """Convert the mfapi.in JSON payload into a tidy DataFrame."""
    meta = payload.get("meta", {})
    records = payload.get("data", [])

    df = pd.DataFrame(records)
    if df.empty:
        print(f"[WARN] No NAV records returned for scheme {scheme_code}")
        return df

    df["date"] = pd.to_datetime(df["date"], format="%d-%m-%Y", errors="coerce")
    df["nav"] = pd.to_numeric(df["nav"], errors="coerce")
    df["scheme_code"] = scheme_code
    df["scheme_name"] = meta.get("scheme_name")
    df["fund_house"] = meta.get("fund_house")
    df["scheme_category"] = meta.get("scheme_category")
    df["scheme_type"] = meta.get("scheme_type")

    # Most recent first from the API; sort ascending by date for downstream analysis
    df = df.sort_values("date").reset_index(drop=True)

    return df[
        ["scheme_code", "scheme_name", "fund_house", "scheme_category",
         "scheme_type", "date", "nav"]
    ]


def main() -> None:
    OUT_DIR.mkdir(parents=True, exist_ok=True)
    all_frames = []

    for name, code in SCHEMES.items():
        print(f"Fetching NAV for {name} (code {code})...")
        try:
            payload = fetch_nav(code)
        except requests.exceptions.RequestException as e:
            print(f"[ERROR] Failed to fetch scheme {code} ({name}): {e}")
            continue

        df = nav_json_to_df(payload, code)
        if df.empty:
            continue

        out_path = OUT_DIR / f"nav_{name}.csv"
        df.to_csv(out_path, index=False)
        print(f"  -> Saved {len(df)} rows to {out_path}")

        all_frames.append(df)
        time.sleep(DELAY_BETWEEN_REQUESTS)

    if all_frames:
        combined = pd.concat(all_frames, ignore_index=True)
        combined_path = OUT_DIR / "nav_combined_key_schemes.csv"
        combined.to_csv(combined_path, index=False)
        print(f"\n[OK] Combined NAV file for all schemes saved to {combined_path}")
        print(f"Total rows: {len(combined)}")
    else:
        print("\n[WARN] No NAV data was fetched successfully.")


if __name__ == "__main__":
    main()
