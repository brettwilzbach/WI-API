#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""
With Intelligence API Client (Simplified)
----------------------------------------
Fetch and report fund performance with minimal functions and explicit comments.

Author: Brett Wilzbach
Date: August 2025
"""

import os
import math
import requests
import pandas as pd
from datetime import datetime

# API Configuration
BASE_URL = "https://api-pam.pageant.digital/api/v1"
LOGIN_URL = f"{BASE_URL}/login"

# Credentials (from environment variables with fallbacks)
EMAIL = os.getenv("WI_EMAIL", "jdarr@cannaellc.com")
PASSWORD = os.getenv("WI_PASSWORD", "QuantCredit25!@#")  # Fallback for testing
X_TOKEN = os.getenv("WI_X_TOKEN", "R4108Vkiu09C9Bau6G7jx9yP0lpCUf5s")
X_API_KEY = os.getenv("WI_X_API_KEY", "xySBkpCDm80nkOxHxU9k7AXqRciSz79fKyqYBb0")
WEBSITE = os.getenv("WI_WEBSITE", "hedgemap")

def _format_currency_millions(value):
    """Internal helper: format a number already expressed in millions.
    Examples: 123.4 -> "$123.4M"; 1500 -> "$1.50B"; None/NaN -> "N/A".
    """
    if value is None:
        return "N/A"
    try:
        value = float(value)
        if math.isnan(value) or math.isinf(value):
            return "N/A"
        sign = "-" if value < 0 else ""
        n = abs(value)
    except (ValueError, TypeError):
        return "N/A"

    # Values are already in millions, so adjust thresholds accordingly
    if n >= 1_000:  # 1000 million = 1 billion
        return f"{sign}${n/1_000:.2f}B"
    else:  # Display in millions
        return f"{sign}${n:.1f}M"


def _format_percent(value):
    """Internal helper: format a decimal (e.g., 0.023) as a percentage string."""
    if value is None:
        return "N/A"
    try:
        value = float(value)
        if math.isnan(value) or math.isinf(value):
            return "N/A"
        return f"{value*100:.2f}%"
    except (ValueError, TypeError):
        return "N/A"


def fetch_fund_performance(fund_id):
    """
    Do everything needed to return a DataFrame of fund performance data.

    Steps (all in one place with explicit comments):
    1) Authenticate with email/password to get an auth token (api_key).
    2) Build request headers using X-Token, x-api-key, website, and auth token.
    3) Request fund info (name) and fund stats (monthly performance + AUM/NAV).
    4) Build a pandas DataFrame, flatten nested NAV if present, and return it.
    """
    # 1) Authenticate and get an auth token (api_key)
    print(f"Authenticating as {EMAIL}...")
    login_headers = {"X-Token": X_TOKEN, "website": WEBSITE}
    login_payload = {"username": EMAIL, "password": PASSWORD}
    r = requests.post(LOGIN_URL, headers=login_headers, data=login_payload, timeout=30)
    r.raise_for_status()
    auth_token = r.json()["api_key"]

    # 2) Build headers that include the auth token for subsequent requests
    headers = {
        "X-Token": X_TOKEN,
        "x-api-key": X_API_KEY,
        "X-AUTH-TOKEN": auth_token,
        "website": WEBSITE,
    }

    # 3a) Request basic fund info (for the fund's human-readable name)
    fund_info_url = f"{BASE_URL}/funds/{fund_id}"
    r_info = requests.get(fund_info_url, headers=headers, timeout=30)
    r_info.raise_for_status()
    fund = r_info.json()
    fund_name = fund.get("name", f"Fund {fund_id}")

    # 3b) Request fund performance stats (monthly returns, aum/nav, etc.)
    fund_stats_url = f"{BASE_URL}/funds/{fund_id}/stats"
    r_stats = requests.get(fund_stats_url, headers=headers, timeout=30)
    r_stats.raise_for_status()
    stats_payload = r_stats.json()

    # The API might wrap results in 'items' (paginated) or 'data'; handle both
    if isinstance(stats_payload, dict):
        if "items" in stats_payload:
            stats = stats_payload["items"]
        elif "data" in stats_payload:
            stats = stats_payload["data"]
        else:
            stats = []
    else:
        stats = stats_payload or []

    if not stats:
        print(f"No performance data available for fund {fund_id}")
        return None

    # 4) Build DataFrame and extract nested NAV if present under fund_aum.strategy_aum.nav
    df = pd.DataFrame(stats)

    # Create a 'nav' column and fill it by looking into nested dicts if available
    df = df.assign(nav=None)
    for i, row in df.iterrows():
        fund_aum = row.get("fund_aum")
        if isinstance(fund_aum, dict):
            strategy_aum = fund_aum.get("strategy_aum")
            if isinstance(strategy_aum, dict):
                df.at[i, "nav"] = strategy_aum.get("nav")

    # Add a friendly name column for display/reporting
    df["fund_name"] = fund_name

    # Return only the columns we care about, keeping order when available
    wanted = ["fund_name", "date", "performance", "nav", "aum"]
    available = [c for c in wanted if c in df.columns]
    return df[available].copy()
def main(fund_id=18240):
    """
    Retrieve, display, and export fund performance data.

    What this does:
    - Calls one function (fetch_fund_performance) that performs auth + requests + DataFrame prep.
    - Builds a display table with formatted returns and currency units.
    - Prints key facts, summary statistics, and saves full data to CSV.
    """
    try:
        # Pull the performance DataFrame (includes fund_name/date/performance/nav/aum when available)
        df = fetch_fund_performance(fund_id)

        if df is None or df.empty:
            print("No data returned.")
            return None

        # Prepare a human-friendly copy for display
        display_df = df.copy()

        # Normalize ISO timestamps (e.g., 2024-01-31T00:00:00Z -> 2024-01-31)
        if 'date' in display_df.columns:
            display_df['date'] = display_df['date'].apply(
                lambda x: x.split('T')[0] if isinstance(x, str) and 'T' in x else x
            )

        # Add formatted percentage string for monthly return
        if 'performance' in display_df.columns:
            display_df['return'] = display_df['performance'].apply(_format_percent)

        # Format NAV and AUM (already in millions per API semantics)
        if 'nav' in display_df.columns:
            display_df['nav'] = display_df['nav'].apply(_format_currency_millions)
        if 'aum' in display_df.columns:
            display_df['aum'] = display_df['aum'].apply(_format_currency_millions)

        # Columns to show (only those that actually exist)
        display_cols = ['fund_name', 'date', 'return', 'nav', 'aum']
        available_cols = [c for c in display_cols if c in display_df.columns]

        # Configure pandas print width for clearer console output
        pd.set_option('display.max_columns', None)
        pd.set_option('display.width', 120)
        pd.set_option('display.precision', 2)

        # Show the most recent 10 rows
        print("\nMost Recent Performance Data:")
        recent = display_df.sort_values('date', ascending=False)
        print(recent[available_cols].head(10).to_string(index=False))

        # Key facts section (latest month + YTD for current year)
        print("\nKey Facts:")
        latest = recent.iloc[0] if not recent.empty else None

        # Compute YTD by compounding monthly decimal returns inside the current year
        y = datetime.now().year
        ytd_pct = None
        if 'performance' in df.columns:
            # Filter rows whose 'date' string contains the current year
            temp = df[df['date'].astype(str).str.contains(str(y))].copy()
            if not temp.empty:
                # Ensure numeric
                temp['performance'] = pd.to_numeric(temp['performance'], errors='coerce')
                # Compound in chronological order
                comp = 1.0
                for mret in temp.sort_values('date')['performance']:
                    if pd.notna(mret):
                        comp *= (1 + float(mret))
                ytd_pct = (comp - 1) * 100

        if latest is not None:
            print(f"Monthly Return: {latest.get('return', 'N/A')}")
            print(f"YTD {y} Return: {ytd_pct:.2f}%" if ytd_pct is not None else "YTD Return: N/A")
            print(f"AUM: {latest.get('aum', 'N/A')}")
            print(f"Last Update: {latest.get('date', 'N/A')}")

        # Summary stats across all months
        print("\nSummary Statistics:")
        if 'performance' in df.columns:
            perf = pd.to_numeric(df['performance'], errors='coerce')
            print(f"Average Monthly Return: {perf.mean()*100:.2f}%")
            print(f"Best Month: {perf.max()*100:.2f}%")
            print(f"Worst Month: {perf.min()*100:.2f}%")
            print(f"Standard Deviation: {perf.std()*100:.2f}%")
            print(f"Annualized Return: {(((1 + perf.mean()) ** 12) - 1) * 100:.2f}%")

        print(f"\nTotal records: {len(display_df)}")

        # Save full unformatted data to CSV (clean date for readability)
        export_df = df.copy()
        if 'date' in export_df.columns:
            export_df['date'] = export_df['date'].apply(
                lambda x: x.split('T')[0] if isinstance(x, str) and 'T' in x else x
            )
        csv_filename = f"fund_{fund_id}_performance.csv"
        export_df.to_csv(csv_filename, index=False)
        print(f"\nFull data saved to {csv_filename}")

        return df

    except Exception as e:
        print(f"Error: {e}")
        return None


def process_multiple_funds(fund_ids):
    """
    Run the report for multiple funds in sequence.

    - Prints a separator between funds for clarity.
    - Continues processing even if one fund fails.
    """
    print(f"Processing {len(fund_ids)} funds...\n")
    for i, fid in enumerate(fund_ids):
        if i > 0:
            print("\n" + "-" * 80 + "\n")
        try:
            main(fund_id=fid)
        except Exception as e:
            print(f"Error processing fund ID {fid}: {e}")
            continue

if __name__ == "__main__":
    # Define the list of funds you want to process when running this script directly.
    # You can modify this list as needed.
    fund_ids = [
        18240,  # 400 Capital
        22465,  # Ellington
        20301,  # Libremax
        21613,  # Altum
        19731,  # Marathon
        35285,  # Shrewsbury
        20322,  # Axonic
        21587,  # Seer
        22484,  # One William Street
        36149,  # Hudson Cove
    ]

    # Choose whether to run a single fund or all funds.
    if len(fund_ids) == 1:
        main(fund_id=fund_ids[0])
    else:
        process_multiple_funds(fund_ids)
