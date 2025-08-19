#!/usr/bin/env python3
"""
Generate actual CURL commands with real credentials for With Intelligence support.
This will create the exact commands that demonstrate the 403 errors.
"""

import os
from dotenv import load_dotenv

# Load environment variables
load_dotenv()

# Get credentials
X_TOKEN = os.getenv("WI_X_TOKEN")
X_API_KEY = os.getenv("WI_X_API_KEY") 
WEBSITE = os.getenv("WI_WEBSITE")
EMAIL = os.getenv("WI_EMAIL")
PASSWORD = os.getenv("WI_PASSWORD")

def generate_curl_examples():
    """Generate CURL commands with actual credentials."""
    
    print("=" * 60)
    print("CURL EXAMPLES FOR WITH INTELLIGENCE SUPPORT")
    print("Demonstrating 403 Forbidden errors on investor endpoints")
    print("=" * 60)
    
    print("\n🔐 STEP 1: LOGIN (This works)")
    print("-" * 40)
    login_curl = f'''curl -X POST "https://api-pam.pageant.digital/api/v1/login" \\
  -H "X-Token: {X_TOKEN}" \\
  -H "website: {WEBSITE}" \\
  -d "username={EMAIL}&password={PASSWORD}"'''
    
    print(login_curl)
    print("\n# Expected: {\"api_key\": \"some_api_key_here\"}")
    
    print("\n✅ STEP 2: FUND DATA (This works)")
    print("-" * 40)
    fund_curl = f'''curl -X GET "https://api-pam.pageant.digital/api/v1/funds/18240" \\
  -H "X-Token: {X_TOKEN}" \\
  -H "X-API-Key: {X_API_KEY}" \\
  -H "website: {WEBSITE}" \\
  -H "Authorization: Bearer [API_KEY_FROM_LOGIN]"'''
    
    print(fund_curl)
    print("\n# Expected: Full fund data (name, AUM, etc.)")
    
    print("\n❌ STEP 3: INVESTOR DATA (These fail with 403)")
    print("-" * 40)
    
    # Fund-specific investors
    print("\n# Fund-specific investors (403 Forbidden):")
    investor_curl = f'''curl -X GET "https://api-pam.pageant.digital/api/v1/funds/18240/investors" \\
  -H "X-Token: {X_TOKEN}" \\
  -H "X-API-Key: {X_API_KEY}" \\
  -H "website: {WEBSITE}" \\
  -H "Authorization: Bearer [API_KEY_FROM_LOGIN]"'''
    
    print(investor_curl)
    print("\n# Expected: 403 Forbidden")
    
    # General institutional investors
    print("\n# General institutional investors (403 Forbidden):")
    institutional_curl = f'''curl -X GET "https://api-pam.pageant.digital/api/v1/Institutional_Investors" \\
  -H "X-Token: {X_TOKEN}" \\
  -H "X-API-Key: {X_API_KEY}" \\
  -H "website: {WEBSITE}" \\
  -H "Authorization: Bearer [API_KEY_FROM_LOGIN]"'''
    
    print(institutional_curl)
    print("\n# Expected: 403 Forbidden")
    
    print("\n📋 TEST FUND IDS:")
    print("-" * 20)
    test_funds = {
        18240: "400 Capital Credit Opportunities Fund",
        22465: "Ellington Credit Opportunities Fund Ltd", 
        20301: "LibreMax Partners LP",
        21234: "Altum Credit Master Fund Ltd"
    }
    
    for fund_id, fund_name in test_funds.items():
        print(f"• {fund_id}: {fund_name}")
    
    print("\n🎯 WHAT WE NEED:")
    print("-" * 20)
    print("• Access to investor data for competitor funds")
    print("• Known investors, AUM, locations, investment dates")
    print("• Currently getting 403 Forbidden on all investor endpoints")
    
    print("\n" + "=" * 60)
    print("Copy the CURL commands above and send to With Intelligence support")
    print("Replace [API_KEY_FROM_LOGIN] with the actual API key from step 1")
    print("=" * 60)

if __name__ == "__main__":
    generate_curl_examples()
