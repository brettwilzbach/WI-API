"""
Simple test script to verify the error handling improvements
"""
import os
import sys
from CompetitorFundInvestors import login, get_headers

# Set correct API credentials
os.environ['API_EMAIL'] = "jdarr@cannaellc.com"
os.environ['API_PASSWORD'] = "QuantCredit25!@#"

print("Testing login with correct credentials...")
try:
    auth_token = login()
    print(f"Login successful! Token: {auth_token[:10]}...")
    
    # Test headers
    headers = get_headers(auth_token)
    print(f"Headers created successfully: {headers}")
    
except Exception as e:
    print(f"Error: {str(e)}")
    print(f"Error type: {type(e).__name__}")
