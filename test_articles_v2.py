#!/usr/bin/env python3
"""
Test With Intelligence API v2 article endpoints to find real article data.
"""

import requests
import os
from dotenv import load_dotenv
import json

# Load environment variables
load_dotenv()

# API Configuration - Using v2 as per documentation
BASE_URL = "https://api-pam.pageant.digital/api/v2"
LOGIN_URL = "https://api-pam.pageant.digital/api/v1/login"  # Login still v1
X_TOKEN = os.getenv("WI_X_TOKEN")
X_API_KEY = os.getenv("WI_X_API_KEY")
WEBSITE = os.getenv("WI_WEBSITE")
EMAIL = os.getenv("WI_EMAIL")
PASSWORD = os.getenv("WI_PASSWORD")

# Our competitor fund names to search for
COMPETITOR_FUNDS = [
    "400 Capital",
    "Ellington",
    "LibreMax",
    "Altum",
    "Marathon",
    "Silver Point",
    "Third Point"
]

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

def test_v2_articles():
    """Test API v2 article endpoints."""
    print("🔍 TESTING WITH INTELLIGENCE API v2 ARTICLES")
    print("=" * 60)
    
    try:
        api_key = login()
        headers = get_headers(api_key)
        print("✅ Authentication successful")
        
        # Test 1: General articles endpoint
        print("\n📰 Testing v2 articles endpoint...")
        try:
            response = requests.get(f"{BASE_URL}/articles", headers=headers)
            print(f"GET /api/v2/articles: {response.status_code}")
            
            if response.status_code == 200:
                data = response.json()
                print(f"✅ Success! Found {data.get('total', 0)} total articles")
                print(f"Response structure: {list(data.keys())}")
                
                # Show sample articles
                items = data.get('items', [])
                if items:
                    print(f"\n📄 Sample articles (showing first 3):")
                    for i, article in enumerate(items[:3]):
                        print(f"\n  Article {i+1}:")
                        print(f"    ID: {article.get('id')}")
                        print(f"    Title: {article.get('title', 'No title')}")
                        print(f"    Date: {article.get('published_date', 'No date')}")
                        print(f"    URL: {article.get('url', 'No URL')}")
                        
                        # Test the firms endpoint for this article
                        if article.get('id'):
                            test_article_firms(article['id'], headers)
                else:
                    print("❌ No articles found in response")
            else:
                print(f"❌ Error: {response.status_code} - {response.text}")
                
        except Exception as e:
            print(f"❌ Exception: {e}")
        
        # Test 2: Search for our competitor funds
        print(f"\n🔍 Searching for competitor fund articles...")
        for fund_name in COMPETITOR_FUNDS:
            try:
                # Try different search parameters
                search_params = [
                    {"search": fund_name},
                    {"q": fund_name},
                    {"query": fund_name},
                    {"title": fund_name}
                ]
                
                for params in search_params:
                    response = requests.get(f"{BASE_URL}/articles", headers=headers, params=params)
                    if response.status_code == 200:
                        data = response.json()
                        total = data.get('total', 0)
                        if total > 0:
                            print(f"  ✅ {fund_name} (params: {params}): {total} articles found!")
                            # Show first result
                            items = data.get('items', [])
                            if items:
                                article = items[0]
                                print(f"      Latest: {article.get('title', 'No title')} ({article.get('published_date', 'No date')})")
                            break
                    else:
                        continue
                else:
                    print(f"  ❌ {fund_name}: No articles found with any search method")
                    
            except Exception as e:
                print(f"  ❌ {fund_name}: Exception {e}")
        
        # Test 3: Try different article endpoints
        print(f"\n🌐 Testing alternative v2 endpoints...")
        alternative_endpoints = [
            "/articles",
            "/news", 
            "/press",
            "/media",
            "/publications"
        ]
        
        for endpoint in alternative_endpoints:
            try:
                response = requests.get(f"{BASE_URL}{endpoint}", headers=headers)
                if response.status_code == 200:
                    data = response.json()
                    total = data.get('total', 0) if isinstance(data, dict) else len(data) if isinstance(data, list) else 0
                    print(f"  ✅ {endpoint}: {response.status_code} - {total} items")
                else:
                    print(f"  ❌ {endpoint}: {response.status_code}")
            except Exception as e:
                print(f"  ❌ {endpoint}: Exception {e}")
                
    except Exception as e:
        print(f"❌ Investigation failed: {e}")

def test_article_firms(article_id, headers):
    """Test the article/firms relationship endpoint."""
    try:
        response = requests.get(f"{BASE_URL}/articles/{article_id}/firms", headers=headers)
        if response.status_code == 200:
            firms = response.json()
            fund_firms = [f for f in firms if f.get('type') == 'fund']
            if fund_firms:
                print(f"    🏢 Associated funds: {len(fund_firms)}")
                for firm in fund_firms[:2]:  # Show first 2
                    print(f"      - {firm.get('name', 'Unknown')} ({firm.get('country', 'Unknown')})")
        else:
            print(f"    ❌ Firms endpoint error: {response.status_code}")
    except Exception as e:
        print(f"    ❌ Firms endpoint exception: {e}")

if __name__ == "__main__":
    test_v2_articles()
