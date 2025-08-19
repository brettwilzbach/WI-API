import requests
import json
from datetime import datetime

# Hardcoded credentials for testing
EMAIL = "jdarr@cannaellc.com"
PASSWORD = "QuantCredit25!@#"
X_TOKEN = "R4108Vkiu09C9Bau6G7jx9yP0lpCUf5s"
X_API_KEY = "xySBkpCDm80nkOxHxU9k7AXqRciSz79fKyqYBb0"
WEBSITE = "hedgemap"

BASE_URL = "https://api-pam.pageant.digital/api/v1"
LOGIN_URL = f"{BASE_URL}/login"

def login():
    """Authenticate with the With Intelligence API and return auth token."""
    headers = {"X-Token": X_TOKEN, "website": WEBSITE}
    r = requests.post(
        LOGIN_URL, 
        headers=headers, 
        data={"username": EMAIL, "password": PASSWORD}
    )
    r.raise_for_status()
    data = r.json()
    return data["api_key"]

def get_headers(auth_token):
    return {
        "X-Token": X_TOKEN,
        "x-api-key": X_API_KEY,
        "X-AUTH-TOKEN": auth_token,
        "website": WEBSITE,
    }

def test_news_endpoints():
    print("=== Testing News/Article Endpoints ===")
    
    try:
        auth_token = login()
        headers = get_headers(auth_token)
        
        # Test fund IDs with known article counts
        test_funds = [
            (18240, "400 Capital"),  # articles_total: 1
            (22465, "Ellington"),    # articles_total: 1  
            (20301, "LibreMax"),     # articles_total: 1
        ]
        
        for fund_id, fund_name in test_funds:
            print(f"\n--- Testing {fund_name} (Fund ID: {fund_id}) ---")
            
            # Test various article/news endpoints
            potential_endpoints = [
                f"/funds/{fund_id}/articles",
                f"/funds/{fund_id}/news", 
                f"/funds/{fund_id}/press",
                f"/funds/{fund_id}/media",
                f"/articles?fund_id={fund_id}",
                f"/news?fund_id={fund_id}",
            ]
            
            for endpoint in potential_endpoints:
                try:
                    url = f"{BASE_URL}{endpoint}"
                    r = requests.get(url, headers=headers, timeout=30)
                    
                    status_icon = "✅" if r.status_code == 200 else "❌"
                    print(f"  {endpoint}: {r.status_code} {status_icon}")
                    
                    if r.status_code == 200:
                        data = r.json()
                        if isinstance(data, dict):
                            print(f"    Keys: {list(data.keys())}")
                            if 'items' in data:
                                items = data['items']
                                print(f"    Articles found: {len(items)}")
                                if items:
                                    sample = items[0]
                                    print(f"    Sample article keys: {list(sample.keys())}")
                                    print(f"    Sample title: {sample.get('title', 'N/A')[:100]}...")
                                    print(f"    Sample date: {sample.get('date', sample.get('published_date', 'N/A'))}")
                        else:
                            print(f"    Data type: {type(data)}")
                            
                    elif r.status_code == 403:
                        print(f"    403 Forbidden - No access")
                    elif r.status_code == 404:
                        print(f"    404 Not Found - Endpoint doesn't exist")
                        
                except Exception as e:
                    print(f"    Error: {e}")
        
        # Test general article/news endpoints
        print(f"\n--- Testing General News Endpoints ---")
        general_endpoints = [
            "/articles",
            "/news", 
            "/press_releases",
            "/media",
        ]
        
        for endpoint in general_endpoints:
            try:
                url = f"{BASE_URL}{endpoint}"
                r = requests.get(url, headers=headers, timeout=30)
                
                status_icon = "✅" if r.status_code == 200 else "❌"
                print(f"  {endpoint}: {r.status_code} {status_icon}")
                
                if r.status_code == 200:
                    data = r.json()
                    if isinstance(data, dict) and 'items' in data:
                        items = data['items']
                        print(f"    Total articles: {len(items)}")
                        if items:
                            print(f"    Sample article: {items[0].get('title', 'N/A')[:80]}...")
                            
            except Exception as e:
                print(f"    Error: {e}")
                
    except Exception as e:
        print(f"❌ Authentication failed: {e}")

if __name__ == "__main__":
    test_news_endpoints()
