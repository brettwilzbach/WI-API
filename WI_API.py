# wi_pull.py
import requests, getpass, math, os
from datetime import datetime
import pandas as pd

# Note: .env file loading removed due to encoding issues
# Using direct fallback values instead

BASE = "https://api-pam.pageant.digital/api/v1"
LOGIN_URL = f"{BASE}/login"

# Load credentials from environment variables with fallbacks
EMAIL = os.getenv("WI_EMAIL", "jdarr@cannaellc.com")
PASSWORD = os.getenv("WI_PASSWORD") or "QuantCredit25!@#"  # Fallback for testing
X_TOKEN = os.getenv("WI_X_TOKEN", "R4108Vkiu09C9Bau6G7jx9yP0lpCUf5s")
X_API_KEY = os.getenv("WI_X_API_KEY", "xySBkpCDm80nkOxHxU9k7AXqRciSz79fKyqYBb0")
WEBSITE = os.getenv("WI_WEBSITE", "hedgemap")

def human_currency(x):
    if x is None:
        return "N/A"
    try:
        x = float(x)
        if math.isnan(x) or math.isinf(x):
            return "N/A"
        sign = "-" if x < 0 else ""
        n = abs(x)
    except (ValueError, TypeError):
        return "N/A"
    if n >= 1_000_000_000:
        return f"{sign}${n/1_000_000_000:.2f}B"
    if n >= 1_000_000:
        return f"{sign}${n/1_000_000:.1f}M"
    if n >= 1_000:
        return f"{sign}${n/1_000:.0f}K"
    return f"{sign}${n:,.0f}"

def login(email: str, password: str) -> str:
    headers = {"X-Token": X_TOKEN, "website": WEBSITE}
    r = requests.post(LOGIN_URL, headers=headers, data={"username": email, "password": password})
    r.raise_for_status()
    data = r.json()
    return data["api_key"]

def headers(x_auth_token: str):
    return {
        "X-Token": X_TOKEN,
        "x-api-key": X_API_KEY,
        "X-AUTH-TOKEN": x_auth_token,
        "website": WEBSITE,
    }

def get_fund(fund_id: int, hdrs: dict):
    url = f"{BASE}/funds/{fund_id}"
    r = requests.get(url, headers=hdrs, timeout=30)
    r.raise_for_status()
    return r.json()

def get_fund_stats(fund_id: int, hdrs: dict):
    url = f"{BASE}/funds/{fund_id}/stats"
    print(f"\nDEBUG: Calling {url}")
    
    r = requests.get(url, headers=hdrs, timeout=30)
    print(f"DEBUG: Response status = {r.status_code}")
    
    if r.status_code != 200:
        print(f"DEBUG: Error response = {r.text}")
        r.raise_for_status()
    
    response_data = r.json()
    print(f"DEBUG: Response keys = {list(response_data.keys())}")
    
    # API uses 'items' for paginated data, not 'data'
    if 'items' in response_data:
        data = response_data['items']
        print(f"DEBUG: Found {len(data)} items in response")
        print(f"DEBUG: Total records available = {response_data.get('total', 'unknown')}")
        if isinstance(data, list) and len(data) > 0:
            print(f"DEBUG: First record keys = {list(data[0].keys())}")
            print(f"DEBUG: First record sample = {data[0]}")
        return data
    elif 'data' in response_data:
        # Fallback to 'data' key if present
        data = response_data['data']
        print(f"DEBUG: Found data key with {len(data) if isinstance(data, list) else 'N/A'} items")
        return data
    else:
        print(f"DEBUG: No 'items' or 'data' key found. Available keys: {list(response_data.keys())}")
        return []

def compute_ytd(df_stats: pd.DataFrame):
    # Compute YTD return from monthly returns
    current_year = datetime.now().year
    df_year = df_stats[df_stats['year'] == current_year]
    if df_year.empty:
        return None
    vals = 1 + df_year['monthly_return'] / 100.0
    cum = vals.prod() - 1
    return cum * 100.0

def run(fund_id: int):
    print(f"Authenticating as {EMAIL} …")
    
    # Debug: Check if environment variable is loaded
    print(f"DEBUG: PASSWORD from env = {'***SET***' if PASSWORD else 'NOT SET'}")
    
    # Get password from environment or prompt user
    pwd = PASSWORD
    if not pwd:
        print("No environment variable found, prompting for password...")
        pwd = getpass.getpass("Enter With Intelligence password: ")
    else:
        print("Using password from environment variable")
    
    x_auth = login(EMAIL, pwd)
    hdrs = headers(x_auth)

    fund = get_fund(fund_id, hdrs)
    fund_name = fund.get("name") or f"Fund {fund_id}"
    latest_aum_text = fund.get("latest_aum")
    assets_in_strategy_text = fund.get("assets_in_strategy")

    print(f"\n=== FUND INFO ===")
    print(f"Name: {fund_name}")
    print(f"Last Updated: {fund.get('updated_on')}")
    print(f"Latest AUM: {human_currency(latest_aum_text)}")
    print(f"Assets in Strategy: {human_currency(assets_in_strategy_text)}")

    # Get fund stats/returns using documented API fields
    stats = get_fund_stats(fund_id, hdrs)
    if stats:
        print(f"\n=== FUND STATS & RETURNS ===")
        print(f"Found {len(stats)} stat records")
        
        latest = stats[0]
        all_keys = list(latest.keys())
        print(f"Available keys: {all_keys}")
        
        # Extract data using documented field names
        print(f"\n--- Latest Performance Data ---")
        
        # Monthly return from 'performance' field
        performance = latest.get('performance')
        if performance is not None:
            try:
                perf_pct = round(float(performance) * 100, 2)
                print(f"Monthly Return (performance): {perf_pct}%")
            except (ValueError, TypeError):
                print(f"Monthly Return (performance): {performance}")
        else:
            print("Monthly Return (performance): N/A")
        
        # YTD return if available, or compute from monthly data
        ytd_return = latest.get('ytd_return')
        if ytd_return is not None:
            try:
                ytd_pct = round(float(ytd_return) * 100, 2)
                print(f"YTD Return (from API): {ytd_pct}%")
            except (ValueError, TypeError):
                print(f"YTD Return (from API): {ytd_return}")
        else:
            # Compute YTD from monthly returns
            current_year = 2025  # Based on the data we're seeing
            ytd_records = []
            for record in stats:
                date_str = record.get('date', '')
                perf_val = record.get('performance')
                if date_str and str(current_year) in date_str and perf_val is not None:
                    ytd_records.append(float(perf_val))
            
            if ytd_records:
                # Compound the returns: (1 + r1) * (1 + r2) * ... - 1
                ytd_compound = 1.0
                for monthly_return in reversed(ytd_records):  # Start from earliest
                    ytd_compound *= (1 + monthly_return)
                ytd_computed = (ytd_compound - 1) * 100
                print(f"YTD Return (computed from {len(ytd_records)} months): {ytd_computed:.2f}%")
            else:
                print("YTD Return: N/A (no monthly data for current year)")
        
        # AUM/NAV data from nested structure
        fund_aum = latest.get('fund_aum')
        if fund_aum and isinstance(fund_aum, dict):
            strategy_aum = fund_aum.get('strategy_aum')
            if strategy_aum and isinstance(strategy_aum, dict):
                nav = strategy_aum.get('nav')
                if nav is not None:
                    print(f"NAV: {human_currency(nav)}")
                else:
                    print("NAV: N/A")
            else:
                print("Strategy AUM: N/A")
        else:
            print("Fund AUM data: N/A")
        
        # Show date if available
        date_fields = [k for k in all_keys if 'date' in k.lower()]
        for date_field in date_fields:
            date_val = latest.get(date_field)
            if date_val:
                print(f"Date ({date_field}): {date_val}")
        
        # Display all other non-null fields for debugging
        print(f"\n--- All Available Data ---")
        for key, value in latest.items():
            if value is not None:
                print(f"{key}: {value}")
        
        # Historical data (show all available records)
        if len(stats) > 1:
            print(f"\n--- Historical Performance (All {len(stats)} Records) ---")
            for i, record in enumerate(stats):
                date_val = None
                perf_val = record.get('performance')
                
                # Find date
                for key, value in record.items():
                    if 'date' in key.lower() and value:
                        date_val = value
                        break
                
                if date_val and perf_val is not None:
                    try:
                        perf_pct = round(float(perf_val) * 100, 2)
                        print(f"{date_val}: {perf_pct}%")
                    except (ValueError, TypeError):
                        print(f"{date_val}: {perf_val}")
    else:
        print(f"\nNo stats available for this fund.")
    
    # Try additional returns endpoints
    print(f"\n=== TRYING ADDITIONAL RETURNS ENDPOINTS ===")
    
    # Try returns endpoint
    try:
        returns_url = f"{BASE}/funds/{fund_id}/returns"
        r = requests.get(returns_url, headers=hdrs, timeout=30)
        if r.status_code == 200:
            returns_data = r.json()
            print(f"Returns endpoint found data: {returns_data}")
        else:
            print(f"Returns endpoint returned status {r.status_code}")
    except Exception as e:
        print(f"Returns endpoint error: {e}")
    
    # Try performance endpoint
    try:
        perf_url = f"{BASE}/funds/{fund_id}/performance"
        r = requests.get(perf_url, headers=hdrs, timeout=30)
        if r.status_code == 200:
            perf_data = r.json()
            print(f"Performance endpoint found data: {perf_data}")
        else:
            print(f"Performance endpoint returned status {r.status_code}")
    except Exception as e:
        print(f"Performance endpoint error: {e}")

if __name__ == "__main__":
    run(fund_id=18240)
