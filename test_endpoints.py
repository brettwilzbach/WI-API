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

def test_endpoints():
    print("=== Testing Available Endpoints ===")
    
    try:
        auth_token = login()
        print(f"✅ Login successful! Auth token: {auth_token[:20]}...")
        headers = get_headers(auth_token)
        
        fund_id = 18240  # 400 Capital
        
        # Test endpoints that work in your working API
        endpoints_to_test = [
            f"/funds/{fund_id}",
            f"/funds/{fund_id}/stats", 
            f"/funds/{fund_id}/investors",  # This is what we want
            f"/funds/{fund_id}/performance",
            f"/funds/{fund_id}/holdings",
            f"/funds/{fund_id}/allocations",
            f"/funds",  # List all funds
        ]
        
        for endpoint in endpoints_to_test:
            url = f"{BASE_URL}{endpoint}"
            print(f"\nTesting: {endpoint}")
            
            try:
                r = requests.get(url, headers=headers, timeout=30)
                print(f"  Status: {r.status_code}")
                
                if r.status_code == 200:
                    data = r.json()
                    print(f"  ✅ Success! Data keys: {list(data.keys()) if isinstance(data, dict) else 'List/Other'}")
                    
                    # If this is the investors endpoint, show sample data
                    if "investors" in endpoint and isinstance(data, dict):
                        items = data.get("items", [])
                        print(f"  📊 Found {len(items)} investors")
                        if items:
                            sample = items[0]
                            print(f"  📋 Sample investor keys: {list(sample.keys())}")
                            
                elif r.status_code == 403:
                    print(f"  ❌ 403 Forbidden - No access to this endpoint")
                elif r.status_code == 404:
                    print(f"  ❌ 404 Not Found - Endpoint doesn't exist")
                else:
                    print(f"  ❌ {r.status_code} - {r.text[:100]}")
                    
            except Exception as e:
                print(f"  ❌ Error: {e}")
                
    except Exception as e:
        print(f"❌ Login failed: {e}")

if __name__ == "__main__":
    test_endpoints()
