#!/usr/bin/env python
import requests
import pandas as pd
import os
from dotenv import load_dotenv

# Load environment variables
load_dotenv()

# Credentials from .env file (required)
EMAIL = os.getenv("WI_EMAIL")
PASSWORD = os.getenv("WI_PASSWORD")
X_TOKEN = os.getenv("WI_X_TOKEN")
X_API_KEY = os.getenv("WI_X_API_KEY")

# Validate required credentials
if not all([EMAIL, PASSWORD, X_TOKEN, X_API_KEY]):
    exit("Error: Missing required credentials in .env file. Please check WI_EMAIL, WI_PASSWORD, WI_X_TOKEN, WI_X_API_KEY")
BASE_URL = "https://api-pam.pageant.digital/api/v1"

fund_names = {18240: "400 Capital", 22465: "Ellington", 20301: "Libremax", 21613: "Altum", 
              19731: "Marathon", 35285: "Shrewsbury", 20322: "Axonic", 21587: "Seer", 
              22484: "One William Street", 36149: "Hudson Cove"}

# Authenticate
session = requests.Session()
headers = {"X-Token": X_TOKEN, "x-api-key": X_API_KEY, "website": "hedgemap", "Accept": "application/json"}
r = session.post(f"{BASE_URL}/login", json={"username": EMAIL, "password": PASSWORD}, headers=headers)

if r.status_code != 200:
    exit(f"Login failed: {r.status_code}")

token = r.json().get("api_key") or r.json().get("data", {}).get("api_key")
if not token:
    exit("No api_key in response")

headers["X-AUTH-TOKEN"] = token

# Collect data
all_rows = []
for fund_id in fund_names:
    r = session.get(f"{BASE_URL}/funds/{fund_id}/stats", headers=headers)
    if r.status_code != 200:
        continue
        
    for item in r.json().get("items", r.json().get("data", [r.json()])):
        if not isinstance(item, dict) or not item.get("date"):
            continue
            
        date, performance, aum = item.get("date"), item.get("performance"), item.get("aum")
        nav = item.get("fund_aum", {}).get("strategy_aum", {}).get("nav") if isinstance(item.get("fund_aum"), dict) else None
        
        # Format date to YYYY-MM-DD only
        clean_date = date.split('T')[0] if 'T' in str(date) else str(date)
        
        if performance is not None:
            all_rows.append({"Date": clean_date, "fund_name": fund_names[fund_id], 
                           "type": "rtn", "val": float(performance), "aum": float(aum) if aum else None})
        if nav is not None:
            all_rows.append({"Date": clean_date, "fund_name": fund_names[fund_id], 
                           "type": "value", "val": float(nav), "aum": float(aum) if aum else None})

# Save CSV
filename = "combined_performance.csv"
try:
    pd.DataFrame(all_rows).to_csv(filename, index=False)
except PermissionError:
    filename = "combined_performance_new.csv"
    pd.DataFrame(all_rows).to_csv(filename, index=False)

print(f"Saved {len(all_rows)} records to {filename}")
