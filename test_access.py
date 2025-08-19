import requests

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

def test_access():
    print("=== Testing API Access ===")
    
    try:
        auth_token = login()
        print(f"✅ Login successful!")
        headers = get_headers(auth_token)
        
        # Test the endpoints we know work from your working API
        working_endpoints = [
            "/funds/18240",  # Fund info
            "/funds/18240/stats",  # Fund stats
        ]
        
        # Test the investor endpoints
        investor_endpoints = [
            "/Institutional_Investors",
            "/institutional_investors",  # Try lowercase
            "/investors",  # Try simplified
        ]
        
        print("\n--- Testing Working Endpoints ---")
        for endpoint in working_endpoints:
            url = f"{BASE_URL}{endpoint}"
            try:
                r = requests.get(url, headers=headers, timeout=30)
                print(f"{endpoint}: {r.status_code} {'✅' if r.status_code == 200 else '❌'}")
                if r.status_code == 200:
                    data = r.json()
                    print(f"  Keys: {list(data.keys()) if isinstance(data, dict) else 'List/Other'}")
            except Exception as e:
                print(f"{endpoint}: Error - {e}")
        
        print("\n--- Testing Investor Endpoints ---")
        for endpoint in investor_endpoints:
            url = f"{BASE_URL}{endpoint}"
            try:
                r = requests.get(url, headers=headers, timeout=30)
                print(f"{endpoint}: {r.status_code} {'✅' if r.status_code == 200 else '❌'}")
                if r.status_code == 200:
                    data = r.json()
                    print(f"  Keys: {list(data.keys()) if isinstance(data, dict) else 'List/Other'}")
                    if isinstance(data, dict) and 'items' in data:
                        print(f"  Items count: {len(data['items'])}")
                elif r.status_code == 403:
                    print(f"  403 Forbidden - No access to this endpoint")
                elif r.status_code == 404:
                    print(f"  404 Not Found - Endpoint doesn't exist")
            except Exception as e:
                print(f"{endpoint}: Error - {e}")
                
        # Let's also check what's available in the fund data
        print("\n--- Checking Fund Data for Investor Info ---")
        try:
            url = f"{BASE_URL}/funds/18240"
            r = requests.get(url, headers=headers, timeout=30)
            if r.status_code == 200:
                fund_data = r.json()
                print("Fund data keys:", list(fund_data.keys()))
                
                # Look for any investor-related fields
                for key, value in fund_data.items():
                    if 'investor' in key.lower():
                        print(f"  Found investor field: {key} = {value}")
                        
        except Exception as e:
            print(f"Error checking fund data: {e}")
                
    except Exception as e:
        print(f"❌ Login failed: {e}")

if __name__ == "__main__":
    test_access()
