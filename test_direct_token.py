import requests
import json
from pprint import pprint

# Direct token provided
X_AUTH_TOKEN = "%2B4UzmUlfO%2FrgjM4XRPBoHeg2X75aStPqeFr6Uy%2BkiXw%3D"
X_TOKEN = "R4108Vkiu09C9Bau6G7jx9yP0lpCUf5s"
X_API_KEY = "xySBkpCDm80nkOxHxU9k7AXqRciSz79fKyqYBb0"
WEBSITE = "hedgemap"

BASE_URL = "https://api-pam.pageant.digital/api/v1"

def get_headers():
    """Get headers using the direct X-AUTH-TOKEN."""
    return {
        "X-Token": X_TOKEN,
        "x-api-key": X_API_KEY,
        "X-AUTH-TOKEN": X_AUTH_TOKEN,
        "website": WEBSITE,
    }

def test_direct_access():
    """Test API access using the provided X-AUTH-TOKEN directly."""
    print("=== Testing API Access with Direct Token ===")
    
    headers = get_headers()
    print(f"Headers being used: {json.dumps(headers, indent=2)}")
    
    # Test the endpoints we need
    endpoints_to_test = [
        "/funds/18240",  # Fund info
        "/funds/18240/stats",  # Fund stats
        "/funds/18240/investors",  # Fund investors
        "/institutional_investors",  # All investors
    ]
    
    for endpoint in endpoints_to_test:
        url = f"{BASE_URL}{endpoint}"
        print(f"\nTesting: {url}")
        
        try:
            r = requests.get(url, headers=headers, timeout=30)
            print(f"Status: {r.status_code}")
            
            if r.status_code == 200:
                data = r.json()
                if isinstance(data, dict):
                    print(f"Success! Data keys: {list(data.keys())}")
                    
                    # If this is the investors endpoint, show sample data
                    if "investors" in endpoint:
                        items = data.get("items", [])
                        print(f"Found {len(items)} investors")
                        if items and len(items) > 0:
                            sample = items[0]
                            print(f"Sample investor keys: {list(sample.keys())}")
                            print(f"Sample data: {json.dumps(sample, indent=2)[:500]}...")
                else:
                    print(f"Success! Received non-dictionary data")
            else:
                print(f"Failed with status {r.status_code}")
                print(f"Response: {r.text[:200]}")
                
        except Exception as e:
            print(f"Error: {str(e)}")

if __name__ == "__main__":
    test_direct_access()
