import requests
import json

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

def inspect_fund_data():
    print("=== Inspecting Fund Data Structure ===")
    
    try:
        auth_token = login()
        headers = get_headers(auth_token)
        
        # Test with a couple of fund IDs
        fund_ids = [18240, 22465, 20301]  # 400 Capital, Ellington, Libremax
        
        for fund_id in fund_ids:
            print(f"\n--- Fund ID: {fund_id} ---")
            
            # Get basic fund info
            url = f"{BASE_URL}/funds/{fund_id}"
            r = requests.get(url, headers=headers, timeout=30)
            
            if r.status_code == 200:
                fund_data = r.json()
                print(f"Fund Name: {fund_data.get('name', 'Unknown')}")
                
                # Print all available fields
                print("Available fields:")
                for key, value in fund_data.items():
                    if isinstance(value, (dict, list)):
                        print(f"  {key}: {type(value).__name__} (length: {len(value) if hasattr(value, '__len__') else 'N/A'})")
                    else:
                        print(f"  {key}: {value}")
                
                # Look for any potential investor-related endpoints
                potential_endpoints = [
                    f"/funds/{fund_id}/contacts",
                    f"/funds/{fund_id}/service_providers", 
                    f"/funds/{fund_id}/related_funds",
                    f"/funds/{fund_id}/investors",
                    f"/funds/{fund_id}/allocations",
                    f"/funds/{fund_id}/holdings",
                    f"/funds/{fund_id}/mandates",
                ]
                
                print(f"\nTesting related endpoints for fund {fund_id}:")
                for endpoint in potential_endpoints:
                    try:
                        test_url = f"{BASE_URL}{endpoint}"
                        test_r = requests.get(test_url, headers=headers, timeout=30)
                        status = "✅" if test_r.status_code == 200 else "❌"
                        print(f"  {endpoint}: {test_r.status_code} {status}")
                        
                        if test_r.status_code == 200:
                            test_data = test_r.json()
                            if isinstance(test_data, dict) and 'items' in test_data:
                                items = test_data['items']
                                print(f"    Found {len(items)} items")
                                if items:
                                    print(f"    Sample item keys: {list(items[0].keys())}")
                                    
                    except Exception as e:
                        print(f"  {endpoint}: Error - {e}")
                        
            else:
                print(f"Failed to get fund data: {r.status_code}")
                
            print("-" * 50)
                
    except Exception as e:
        print(f"❌ Error: {e}")

if __name__ == "__main__":
    inspect_fund_data()
