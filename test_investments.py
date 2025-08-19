#!/usr/bin/env python3
"""
Simple test to get investors from the investments endpoint
"""
import requests
import pandas as pd

# Test credentials
EMAIL = "jdarr@cannaellc.com"
PASSWORD = "QuantCredit25!@#"
X_TOKEN = "R4108Vkiu09C9Bau6G7jx9yP0lpCUf5s"
X_API_KEY = "xySBkpCDm80nkOxHxU9k7AXqRciSz79fKyqYBb0"
WEBSITE = "hedgemap"

BASE_URL = "https://api-pam.pageant.digital/api/v1"
LOGIN_URL = f"{BASE_URL}/login"

# Test fund ID
TEST_FUND_ID = 18240  # 400 Capital

def login():
    """Authenticate and get token"""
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

def test_investments_endpoint():
    """Test the investments endpoint"""
    print("🔄 Testing investments endpoint...")
    
    # Login
    auth_token = login()
    headers = get_headers(auth_token)
    
    # Test the investments endpoint
    url = f"{BASE_URL}/investments?fund={TEST_FUND_ID}"
    print(f"📡 Calling: {url}")
    
    r = requests.get(url, headers=headers, timeout=30)
    print(f"📊 Status Code: {r.status_code}")
    
    if r.status_code == 200:
        data = r.json()
        investments = data.get("items", [])
        print(f"✅ Found {len(investments)} investments for fund {TEST_FUND_ID}")
        
        # Show sample data
        for i, investment in enumerate(investments[:5]):
            investor = investment.get("investor", {})
            print(f"{i+1}. {investor.get('name', 'Unknown')} - ${investment.get('amount', 'N/A')}")
        
        # Export to CSV
        rows = []
        for investment in investments:
            investor = investment.get("investor", {})
            rows.append({
                "fund_id": TEST_FUND_ID,
                "investor_name": investor.get("name", "Unknown"),
                "investor_id": investor.get("id"),
                "investment_amount": investment.get("amount"),
                "currency": investment.get("currency", {}).get("short_name", ""),
                "investment_date": investment.get("date"),
                "investor_type": investor.get("type", {}).get("name", "") if investor.get("type") else "",
                "location": investor.get("address", {}).get("country", {}).get("name", "") if investor.get("address") else ""
            })
        
        df = pd.DataFrame(rows)
        filename = f"fund_{TEST_FUND_ID}_investors.csv"
        df.to_csv(filename, index=False)
        print(f"💾 Exported to {filename}")
        
    else:
        print(f"❌ Error: {r.status_code}")
        print(f"Response: {r.text}")

if __name__ == "__main__":
    test_investments_endpoint()
