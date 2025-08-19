#!/usr/bin/env python3
"""
Simple script to display investor names clearly
"""
import requests
import pandas as pd
from datetime import datetime

# Credentials
EMAIL = "jdarr@cannaellc.com"
PASSWORD = "QuantCredit25!@#"
X_TOKEN = "R4108Vkiu09C9Bau6G7jx9yP0lpCUf5s"
X_API_KEY = "xySBkpCDm80nkOxHxU9k7AXqRciSz79fKyqYBb0"
WEBSITE = "hedgemap"

BASE_URL = "https://api-pam.pageant.digital/api/v1"
LOGIN_URL = f"{BASE_URL}/login"

# Test with a few key funds
FUND_IDS = [18240, 10208, 21613, 14639]  # 400 Capital, Silver Point, Altum, Waterfall

def login():
    headers = {"X-Token": X_TOKEN, "website": WEBSITE}
    r = requests.post(LOGIN_URL, headers=headers, data={"username": EMAIL, "password": PASSWORD})
    r.raise_for_status()
    return r.json()["api_key"]

def get_headers(auth_token):
    return {
        "X-Token": X_TOKEN,
        "x-api-key": X_API_KEY,
        "X-AUTH-TOKEN": auth_token,
        "website": WEBSITE,
    }

def get_fund_info(fund_id, headers):
    url = f"{BASE_URL}/funds/{fund_id}"
    r = requests.get(url, headers=headers, timeout=30)
    r.raise_for_status()
    return r.json()

def get_fund_investors(fund_id, headers):
    url = f"{BASE_URL}/investments?fund={fund_id}"
    r = requests.get(url, headers=headers, timeout=30)
    r.raise_for_status()
    return r.json()

def show_investor_names():
    print("🔍 Getting Investor Names...")
    print("=" * 60)
    
    auth_token = login()
    headers = get_headers(auth_token)
    
    all_investors = []
    
    for fund_id in FUND_IDS:
        try:
            # Get fund name
            fund_info = get_fund_info(fund_id, headers)
            fund_name = fund_info.get("name", f"Fund {fund_id}")
            
            # Get investors
            investors_response = get_fund_investors(fund_id, headers)
            investments = investors_response.get("items", [])
            
            print(f"\n📊 {fund_name}")
            print(f"    Fund ID: {fund_id}")
            print(f"    Investors Found: {len(investments)}")
            print("    " + "-" * 50)
            
            for i, investment in enumerate(investments, 1):
                investor = investment.get("investor", {})
                investor_name = investor.get("name", "Unknown")
                amount = investment.get("amount", "N/A")
                currency = investment.get("currency", {}).get("short_name", "")
                
                print(f"    {i:2d}. {investor_name}")
                if amount != "N/A":
                    print(f"        Amount: ${amount:,} {currency}")
                
                # Store for CSV
                all_investors.append({
                    "fund_id": fund_id,
                    "fund_name": fund_name,
                    "investor_name": investor_name,
                    "investment_amount": amount,
                    "currency": currency,
                    "investor_id": investor.get("id"),
                    "investor_type": investor.get("type", {}).get("name", "") if investor.get("type") else "",
                    "location": investor.get("address", {}).get("country", {}).get("name", "") if investor.get("address") else ""
                })
            
        except Exception as e:
            print(f"❌ Error with fund {fund_id}: {e}")
    
    # Export to CSV with timestamp to avoid permission issues
    if all_investors:
        timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
        filename = f"investor_names_{timestamp}.csv"
        df = pd.DataFrame(all_investors)
        df.to_csv(filename, index=False)
        print(f"\n💾 Exported {len(all_investors)} investor records to: {filename}")
    
    print(f"\n✅ Total Investors Found: {len(all_investors)}")

if __name__ == "__main__":
    show_investor_names()
