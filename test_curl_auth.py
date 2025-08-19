import os
import requests
from urllib.parse import unquote
from dotenv import load_dotenv

# Load environment variables
load_dotenv()

# API configuration
BASE_URL = "https://api-pam.pageant.digital/api/v1"

def test_curl_auth():
    """Test authentication using the exact curl command format."""
    # Get credentials from environment or use defaults
    email = os.getenv("WI_EMAIL", "jdarr@cannaellc.com")
    password = os.getenv("WI_PASSWORD", "QuantCredit25!@#")
    website = os.getenv("WI_WEBSITE", "hedgemap")
    x_token = os.getenv("WI_X_TOKEN", "R4108Vkiu09C9Bau6G7jx9yP0lpCUf5s")
    x_api_key = os.getenv("WI_X_API_KEY", "xySBkpCDm80nkOxHxU9k7AXqRciSz79fKyqYBb0")
    direct_token = os.getenv("WI_DIRECT_TOKEN", "%2B4UzmUlfO%2FrgjM4XRPBoHeg2X75aStPqeFr6Uy%2BkiXw%3D")
    
    # Decode the direct token if it contains percent signs
    decoded_token = unquote(direct_token) if "%" in direct_token else direct_token
    
    print(f"🔑 Testing authentication with curl command format...")
    login_url = f"{BASE_URL}/login"
    
    # Set up headers exactly as in curl command
    login_headers = {
        "X-Token": x_token,
        "website": website,
        "x-api-key": x_api_key,
        "X-AUTH-TOKEN": decoded_token,
        "Content-Type": "application/x-www-form-urlencoded"
    }
    
    # Use form-urlencoded data format as shown in curl command
    payload = {
        "username": email,
        "password": password
    }
    
    print("\n📤 Request details:")
    print(f"URL: {login_url}")
    print(f"Headers: {login_headers}")
    print(f"Payload: {payload}")
    
    # Create a session for consistent headers
    session = requests.Session()
    
    try:
        response = session.post(login_url, data=payload, headers=login_headers, timeout=30)
        
        print(f"\n📥 Response status code: {response.status_code}")
        print(f"Response headers: {dict(response.headers)}")
        
        if response.status_code == 200:
            try:
                data = response.json()
                print(f"\n✅ Login successful!")
                print(f"Response data: {data}")
                
                # Check for token in response
                token_keys = ["X-AUTH-TOKEN", "x-auth-token", "token", "access_token", "api_key"]
                found_token = None
                
                for key in token_keys:
                    if key in data:
                        found_token = data[key]
                        print(f"✅ Found token with key '{key}': {found_token[:10]}...")
                        break
                
                if not found_token:
                    print("⚠️ No token found in response.")
                
                # Test a simple API endpoint with the token
                if found_token:
                    test_api_with_token(session, found_token)
                else:
                    test_api_with_token(session, decoded_token)
                    
            except ValueError:
                print(f"⚠️ Response not in JSON format: {response.text[:200]}")
        else:
            print(f"❌ Login failed with status code {response.status_code}")
            print(f"Response: {response.text[:200]}")
            
            # Try with direct token anyway
            print("\n🔄 Trying API access with direct token...")
            test_api_with_token(session, decoded_token)
            
    except Exception as e:
        print(f"❌ Error during login: {str(e)}")

def test_api_with_token(session, token):
    """Test API access with the given token."""
    # Set up headers for API request
    api_headers = {
        "X-Token": os.getenv("WI_X_TOKEN", "R4108Vkiu09C9Bau6G7jx9yP0lpCUf5s"),
        "website": os.getenv("WI_WEBSITE", "hedgemap"),
        "x-api-key": os.getenv("WI_X_API_KEY", "xySBkpCDm80nkOxHxU9k7AXqRciSz79fKyqYBb0"),
        "X-AUTH-TOKEN": token,
        "Content-Type": "application/json"
    }
    
    # Test endpoints
    endpoints = [
        "/funds",
        "/institutional_investors",
        "/articles"
    ]
    
    for endpoint in endpoints:
        url = f"{BASE_URL}{endpoint}"
        print(f"\n🔍 Testing endpoint: {url}")
        
        try:
            response = session.get(url, headers=api_headers, timeout=30)
            print(f"Status code: {response.status_code}")
            
            if response.status_code == 200:
                data = response.json()
                if isinstance(data, dict) and "items" in data:
                    print(f"✅ Success! Found {len(data['items'])} items")
                    if data['items']:
                        print(f"Sample item: {data['items'][0]}")
                else:
                    print(f"✅ Success! Response: {str(data)[:200]}...")
            else:
                print(f"❌ Failed with status {response.status_code}: {response.text[:100]}")
                
        except Exception as e:
            print(f"❌ Error testing endpoint {endpoint}: {str(e)}")

if __name__ == "__main__":
    test_curl_auth()
