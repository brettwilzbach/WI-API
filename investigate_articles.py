#!/usr/bin/env python3
"""
Deep investigation into article endpoints to see what's really available.
"""

import requests
import os
from dotenv import load_dotenv
import json

# Load environment variables
load_dotenv()

# API Configuration
BASE_URL = "https://api-pam.pageant.digital/api/v1"
LOGIN_URL = f"{BASE_URL}/login"
X_TOKEN = os.getenv("WI_X_TOKEN")
X_API_KEY = os.getenv("WI_X_API_KEY")
WEBSITE = os.getenv("WI_WEBSITE")
EMAIL = os.getenv("WI_EMAIL")
PASSWORD = os.getenv("WI_PASSWORD")

def login():
    """Authenticate and get API key."""
    headers = {"X-Token": X_TOKEN, "website": WEBSITE}
    data = {"username": EMAIL, "password": PASSWORD}
    
    response = requests.post(LOGIN_URL, headers=headers, data=data)
    response.raise_for_status()
    return response.json()["api_key"]

def get_headers(api_key):
    """Get headers for authenticated requests."""
    return {
        "X-Token": X_TOKEN,
        "X-API-Key": X_API_KEY,
        "website": WEBSITE,
        "Authorization": f"Bearer {api_key}"
    }

# Test funds - let's focus on the biggest/most well-known ones
TEST_FUNDS = {
    18240: "400 Capital Credit Opportunities Fund",
    22465: "Ellington Credit Opportunities Fund Ltd", 
    20301: "LibreMax Partners LP",
    21234: "Altum Credit Master Fund Ltd"
}

def investigate_articles():
    """Deep dive into article availability."""
    print("🔍 DEEP ARTICLE INVESTIGATION")
    print("=" * 50)
    
    try:
        api_key = login()
        headers = get_headers(api_key)
        
        # Test 1: General articles endpoint
        print("\n📰 Testing general articles endpoint...")
        try:
            response = requests.get(f"{BASE_URL}/articles", headers=headers)
            print(f"Status: {response.status_code}")
            if response.status_code == 200:
                data = response.json()
                print(f"Total articles in system: {data.get('total', 0)}")
                print(f"Response keys: {list(data.keys())}")
                if data.get('items'):
                    print(f"Sample article: {data['items'][0]}")
            else:
                print(f"Error: {response.text}")
        except Exception as e:
            print(f"Error: {e}")
        
        # Test 2: Articles with different parameters
        print("\n🔍 Testing articles with parameters...")
        test_params = [
            {},
            {"limit": 10},
            {"page": 1},
            {"sort": "date"},
            {"date_from": "2024-01-01"},
            {"date_to": "2025-12-31"}
        ]
        
        for params in test_params:
            try:
                response = requests.get(f"{BASE_URL}/articles", headers=headers, params=params)
                if response.status_code == 200:
                    data = response.json()
                    print(f"Params {params}: {data.get('total', 0)} articles")
                else:
                    print(f"Params {params}: Error {response.status_code}")
            except Exception as e:
                print(f"Params {params}: Exception {e}")
        
        # Test 3: Fund-specific articles for our test funds
        print("\n🏢 Testing fund-specific articles...")
        for fund_id, fund_name in TEST_FUNDS.items():
            print(f"\n--- {fund_name} (ID: {fund_id}) ---")
            
            # Try different fund-specific endpoints
            endpoints_to_test = [
                f"/articles?fund_id={fund_id}",
                f"/articles?fund={fund_id}",
                f"/funds/{fund_id}/articles",
                f"/funds/{fund_id}/news",
                f"/funds/{fund_id}/media"
            ]
            
            for endpoint in endpoints_to_test:
                try:
                    response = requests.get(f"{BASE_URL}{endpoint}", headers=headers)
                    if response.status_code == 200:
                        data = response.json()
                        total = data.get('total', 0)
                        items = data.get('items', [])
                        print(f"  {endpoint}: ✅ {total} articles")
                        if items:
                            latest = items[0]
                            print(f"    Latest: {latest.get('title', 'No title')} ({latest.get('date', 'No date')})")
                    else:
                        print(f"  {endpoint}: ❌ {response.status_code}")
                except Exception as e:
                    print(f"  {endpoint}: ❌ Exception: {e}")
        
        # Test 4: Search for articles by fund name
        print("\n🔍 Testing article search by fund names...")
        for fund_id, fund_name in TEST_FUNDS.items():
            search_terms = [
                fund_name,
                fund_name.split()[0],  # First word
                "400 Capital" if "400" in fund_name else fund_name.split()[0]
            ]
            
            for term in search_terms:
                try:
                    params = {"search": term, "limit": 5}
                    response = requests.get(f"{BASE_URL}/articles", headers=headers, params=params)
                    if response.status_code == 200:
                        data = response.json()
                        print(f"  Search '{term}': {data.get('total', 0)} results")
                        if data.get('items'):
                            for item in data['items'][:2]:
                                print(f"    - {item.get('title', 'No title')} ({item.get('date', 'No date')})")
                    else:
                        print(f"  Search '{term}': Error {response.status_code}")
                except Exception as e:
                    print(f"  Search '{term}': Exception {e}")
        
        # Test 5: Check what other endpoints might have news/articles
        print("\n🌐 Testing alternative news endpoints...")
        alternative_endpoints = [
            "/news",
            "/press_releases", 
            "/media",
            "/publications",
            "/research",
            "/reports"
        ]
        
        for endpoint in alternative_endpoints:
            try:
                response = requests.get(f"{BASE_URL}{endpoint}", headers=headers)
                print(f"{endpoint}: {response.status_code}")
                if response.status_code == 200:
                    data = response.json()
                    if isinstance(data, dict):
                        print(f"  Keys: {list(data.keys())}")
                        if 'total' in data:
                            print(f"  Total items: {data['total']}")
            except Exception as e:
                print(f"{endpoint}: Exception {e}")
                
    except Exception as e:
        print(f"❌ Investigation failed: {e}")

if __name__ == "__main__":
    investigate_articles()
