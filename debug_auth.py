import os
import requests
from pathlib import Path
from dotenv import load_dotenv

# Load secrets from custom .env path
load_dotenv(dotenv_path=Path("I:/BW Code/WI API/secrets.env.template"))

# Credentials from .env
EMAIL = os.getenv("WI_EMAIL")
PASSWORD = os.getenv("WI_PASSWORD")
X_TOKEN = os.getenv("WI_X_TOKEN")
X_API_KEY = os.getenv("WI_X_API_KEY")
WEBSITE = os.getenv("WI_WEBSITE")

print("=== Debug Authentication ===")
print(f"EMAIL: {EMAIL}")
print(f"PASSWORD: {'*' * len(PASSWORD) if PASSWORD else 'None'}")
print(f"X_TOKEN: {X_TOKEN[:10]}..." if X_TOKEN else "None")
print(f"X_API_KEY: {X_API_KEY[:10]}..." if X_API_KEY else "None")
print(f"WEBSITE: {WEBSITE}")
print()

BASE_URL = "https://api-pam.pageant.digital/api/v1"
LOGIN_URL = f"{BASE_URL}/login"

def test_login():
    headers = {"X-Token": X_TOKEN, "website": WEBSITE}
    data = {"username": EMAIL, "password": PASSWORD}
    
    print("=== Testing Login ===")
    print(f"URL: {LOGIN_URL}")
    print(f"Headers: {headers}")
    print(f"Data: {{'username': '{EMAIL}', 'password': '***'}}")
    
    try:
        r = requests.post(LOGIN_URL, headers=headers, data=data)
        print(f"Status Code: {r.status_code}")
        print(f"Response Headers: {dict(r.headers)}")
        print(f"Response Text: {r.text}")
        
        if r.status_code == 200:
            response_data = r.json()
            print(f"Login successful! API Key: {response_data.get('api_key', 'Not found')}")
            return response_data.get("api_key")
        else:
            print(f"Login failed with status {r.status_code}")
            return None
            
    except Exception as e:
        print(f"Login error: {e}")
        return None

def test_fund_access(auth_token):
    if not auth_token:
        print("No auth token available, skipping fund access test")
        return
        
    print("\n=== Testing Fund Access ===")
    headers = {
        "X-Token": X_TOKEN,
        "x-api-key": X_API_KEY,
        "X-AUTH-TOKEN": auth_token,
        "website": WEBSITE,
    }
    
    # Test with first fund ID
    fund_id = 18240  # 400 Capital
    url = f"{BASE_URL}/funds/{fund_id}/investors"
    
    print(f"URL: {url}")
    print(f"Headers: {headers}")
    
    try:
        r = requests.get(url, headers=headers, timeout=30)
        print(f"Status Code: {r.status_code}")
        print(f"Response Headers: {dict(r.headers)}")
        print(f"Response Text (first 500 chars): {r.text[:500]}")
        
        if r.status_code == 200:
            data = r.json()
            investors = data.get("items", [])
            print(f"Success! Found {len(investors)} investors for fund {fund_id}")
            if investors:
                print(f"Sample investor: {investors[0]}")
        else:
            print(f"Fund access failed with status {r.status_code}")
            
    except Exception as e:
        print(f"Fund access error: {e}")

if __name__ == "__main__":
    auth_token = test_login()
    test_fund_access(auth_token)
