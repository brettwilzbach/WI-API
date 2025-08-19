#!/usr/bin/env python3
"""
Simple script to show CURL commands for With Intelligence support.
"""

import os
from dotenv import load_dotenv

load_dotenv()

X_TOKEN = os.getenv("WI_X_TOKEN")
X_API_KEY = os.getenv("WI_X_API_KEY") 
WEBSITE = os.getenv("WI_WEBSITE")
EMAIL = os.getenv("WI_EMAIL")
PASSWORD = os.getenv("WI_PASSWORD")

print("CURL EXAMPLES FOR WITH INTELLIGENCE SUPPORT")
print("=" * 50)

print("\n1. LOGIN (WORKS):")
print(f'curl -X POST "https://api-pam.pageant.digital/api/v1/login" \\')
print(f'  -H "X-Token: {X_TOKEN}" \\')
print(f'  -H "website: {WEBSITE}" \\')
print(f'  -d "username={EMAIL}&password={PASSWORD}"')

print("\n2. FUND DATA (WORKS):")
print(f'curl -X GET "https://api-pam.pageant.digital/api/v1/funds/18240" \\')
print(f'  -H "X-Token: {X_TOKEN}" \\')
print(f'  -H "X-API-Key: {X_API_KEY}" \\')
print(f'  -H "website: {WEBSITE}" \\')
print(f'  -H "Authorization: Bearer [API_KEY_FROM_LOGIN]"')

print("\n3. INVESTOR DATA (403 FORBIDDEN):")
print(f'curl -X GET "https://api-pam.pageant.digital/api/v1/funds/18240/investors" \\')
print(f'  -H "X-Token: {X_TOKEN}" \\')
print(f'  -H "X-API-Key: {X_API_KEY}" \\')
print(f'  -H "website: {WEBSITE}" \\')
print(f'  -H "Authorization: Bearer [API_KEY_FROM_LOGIN]"')

print("\n4. INSTITUTIONAL INVESTORS (403 FORBIDDEN):")
print(f'curl -X GET "https://api-pam.pageant.digital/api/v1/Institutional_Investors" \\')
print(f'  -H "X-Token: {X_TOKEN}" \\')
print(f'  -H "X-API-Key: {X_API_KEY}" \\')
print(f'  -H "website: {WEBSITE}" \\')
print(f'  -H "Authorization: Bearer [API_KEY_FROM_LOGIN]"')

print("\nTEST FUND: 18240 (400 Capital Credit Opportunities Fund)")
print("ACCOUNT:", EMAIL)
print("\nCommands 1 & 2 work. Commands 3 & 4 return 403 Forbidden.")
print("Please upgrade API access for investor endpoints.")
