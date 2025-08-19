import requests
import sys

# Direct token provided
X_AUTH_TOKEN = "%2B4UzmUlfO%2FrgjM4XRPBoHeg2X75aStPqeFr6Uy%2BkiXw%3D"
X_TOKEN = "R4108Vkiu09C9Bau6G7jx9yP0lpCUf5s"
X_API_KEY = "xySBkpCDm80nkOxHxU9k7AXqRciSz79fKyqYBb0"
WEBSITE = "hedgemap"

BASE_URL = "https://api-pam.pageant.digital/api/v1"

def main():
    print("Starting simple API test...")
    sys.stdout.flush()
    
    headers = {
        "X-Token": X_TOKEN,
        "x-api-key": X_API_KEY,
        "X-AUTH-TOKEN": X_AUTH_TOKEN,
        "website": WEBSITE,
    }
    
    url = f"{BASE_URL}/funds/18240"
    print(f"Testing URL: {url}")
    sys.stdout.flush()
    
    try:
        response = requests.get(url, headers=headers, timeout=30)
        print(f"Status code: {response.status_code}")
        sys.stdout.flush()
        
        if response.status_code == 200:
            print("Success! Response received.")
            data = response.json()
            print(f"Keys in response: {list(data.keys())}")
        else:
            print(f"Failed with status {response.status_code}")
            print(f"Response text: {response.text[:200]}")
        
    except Exception as e:
        print(f"Error occurred: {str(e)}")
    
    print("Test completed.")
    sys.stdout.flush()

if __name__ == "__main__":
    main()
