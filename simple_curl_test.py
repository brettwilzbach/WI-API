import requests
from urllib.parse import unquote

# API configuration
BASE_URL = "https://api-pam.pageant.digital/api/v1"

# Credentials
email = "jdarr@cannaellc.com"
password = "QuantCredit25!@#"
website = "hedgemap"
x_token = "R4108Vkiu09C9Bau6G7jx9yP0lpCUf5s"
x_api_key = "xySBkpCDm80nkOxHxU9k7AXqRciSz79fKyqYBb0"
direct_token = "%2B4UzmUlfO%2FrgjM4XRPBoHeg2X75aStPqeFr6Uy%2BkiXw%3D"

# Decode the direct token
decoded_token = unquote(direct_token)
print(f"Decoded token: {decoded_token}")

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

print("Testing login...")
login_url = f"{BASE_URL}/login"
response = requests.post(login_url, data=payload, headers=login_headers)
print(f"Status code: {response.status_code}")

if response.status_code == 200:
    print("Login successful!")
    print(f"Response: {response.text[:200]}")
else:
    print(f"Login failed: {response.text[:200]}")

# Test a simple endpoint with the direct token
print("\nTesting /funds endpoint with direct token...")
api_headers = {
    "X-Token": x_token,
    "website": website,
    "x-api-key": x_api_key,
    "X-AUTH-TOKEN": decoded_token,
    "Content-Type": "application/json"
}

funds_url = f"{BASE_URL}/funds"
response = requests.get(funds_url, headers=api_headers)
print(f"Status code: {response.status_code}")

if response.status_code == 200:
    data = response.json()
    print(f"Success! Found {len(data.get('items', []))} funds")
else:
    print(f"Failed: {response.text[:200]}")
