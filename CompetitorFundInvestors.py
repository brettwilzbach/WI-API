import os
import csv
import requests
import pandas as pd
from pathlib import Path
from dotenv import load_dotenv
import schedule
import time
import glob
from datetime import datetime
import threading
from urllib.parse import unquote

# Create a session for persistent connections and headers
session = requests.Session()
session.headers.update({"Accept": "application/json"})

# Import from our email utility module
from email_utils import send_weekly_report_email, send_news_alert_email

# Load environment variables with improved error handling and validation
def load_environment_variables():
    """Load and validate all required environment variables with fallbacks."""
    # Try to load from .env file first
    env_file = os.getenv("ENV_FILE", ".env")
    if os.path.exists(env_file):
        print(f"📂 Loading environment from {env_file}")
        load_dotenv(env_file)
    else:
        alt_env_files = ['.env.local', 'secrets.env', '.env.template', 'secrets.env.template']
        for alt_file in alt_env_files:
            if os.path.exists(alt_file):
                print(f"📂 Loading environment from alternative file: {alt_file}")
                load_dotenv(alt_file)
                break
        else:
            print("⚠️ No environment file found. Using default values or system environment variables.")
    
    # Create a config dictionary with all settings
    config = {}
    
    # API credentials with validation - use WI_ prefixed variables from secrets.env.template
    config['API_EMAIL'] = os.getenv("WI_EMAIL", "jdarr@cannaellc.com")
    config['API_PASSWORD'] = os.getenv("WI_PASSWORD", "QuantCredit25!@#")
    config['API_WEBSITE'] = os.getenv("WI_WEBSITE", "hedgemap")
    config['X_TOKEN'] = os.getenv("WI_X_TOKEN", "R4108Vkiu09C9Bau6G7jx9yP0lpCUf5s")
    config['X_API_KEY'] = os.getenv("WI_X_API_KEY", "xySBkpCDm80nkOxHxU9k7AXqRciSz79fKyqYBb0")
    # Direct X-AUTH-TOKEN provided by user
    config['X_AUTH_TOKEN'] = os.getenv("WI_X_AUTH_TOKEN", "%2B4UzmUlfO%2FrgjM4XRPBoHeg2X75aStPqeFr6Uy%2BkiXw%3D")
    
    # Email configuration with validation
    config['SMTP_SERVER'] = os.getenv("SMTP_SERVER", "smtp.office365.com")
    
    # Validate SMTP port is a valid integer
    try:
        config['SMTP_PORT'] = int(os.getenv("SMTP_PORT", "587"))
    except ValueError:
        print("⚠️ Invalid SMTP_PORT in environment. Using default port 587.")
        config['SMTP_PORT'] = 587
    
    # Email credentials with validation
    config['SENDER_EMAIL'] = os.getenv("SENDER_EMAIL", "bwilzbach@cannaellc.com")
    if not config['SENDER_EMAIL'] or '@' not in config['SENDER_EMAIL']:
        print("⚠️ Invalid SENDER_EMAIL format. Please check your environment variables.")
    
    config['SENDER_PASSWORD'] = os.getenv("SENDER_PASSWORD", "")
    if not config['SENDER_PASSWORD']:
        print("⚠️ SENDER_PASSWORD not set. Email functionality may not work.")
    
    # Recipients with validation
    recipient_str = os.getenv("RECIPIENT_EMAILS", "bwilzbach@cannaellc.com")
    recipients = [email.strip() for email in recipient_str.split(",") if email.strip()]
    
    # Validate email format for each recipient
    valid_recipients = []
    for email in recipients:
        if '@' in email:
            valid_recipients.append(email)
        else:
            print(f"⚠️ Invalid email format: {email}. Skipping.")
    
    if not valid_recipients:
        print("⚠️ No valid recipient emails found. Using default.")
        valid_recipients = ["bwilzbach@cannaellc.com"]
    
    config['RECIPIENT_EMAILS'] = valid_recipients
    
    # API Configuration
    config['BASE_URL'] = os.getenv("BASE_URL", "https://api-pam.pageant.digital/api/v1")
    
    # Print configuration summary (hiding sensitive values)
    print("\n📋 Configuration Summary:")
    print(f"  API User: {config['API_EMAIL']}")
    print(f"  API Website: {config['API_WEBSITE']}")
    print(f"  SMTP Server: {config['SMTP_SERVER']}:{config['SMTP_PORT']}")
    print(f"  Sender Email: {config['SENDER_EMAIL']}")
    print(f"  Recipients: {', '.join(config['RECIPIENT_EMAILS'])}")
    print(f"  API Base URL: {config['BASE_URL']}")
    
    return config

# Load configuration
config = load_environment_variables()

# Extract variables for backward compatibility
EMAIL = config['API_EMAIL']
PASSWORD = config['API_PASSWORD']
WEBSITE = config['API_WEBSITE']
X_TOKEN = config['X_TOKEN']
X_API_KEY = config['X_API_KEY']
X_AUTH_TOKEN = config['X_AUTH_TOKEN']
SMTP_SERVER = config['SMTP_SERVER']
SMTP_PORT = config['SMTP_PORT']
SENDER_EMAIL = config['SENDER_EMAIL']
SENDER_PASSWORD = config['SENDER_PASSWORD']
RECIPIENT_EMAILS = config['RECIPIENT_EMAILS']
BASE_URL = config['BASE_URL']
LOGIN_URL = f"{BASE_URL}/login"

# Fund IDs of competitors
FUND_IDS = [
    18240,  # 400 Capital
    22465,  # Ellington
    20301,  # Libremax
    21613,  # Altum
    19731,  # Marathon
    35285,  # Shrewsbury
    20322,  # Axonic
    21587,  # Seer
    22484,  # One William Street
    36149,  # Hudson Cove
    541904, # Beach Point
    10208,  # Silver Point
    35596,  # Mill Hill
    14639,  # Waterfall
    54593,  # Third Point
    21267,  # Napier Park
    34780,  # Deer Park
    52135,  # Prime
    82971,  # Magnetar
    45660,  # Bramshill
    20321   # Vardero
]

def login(session=None):
    """Authenticate with the API and get a token."""
    if session is None:
        session = requests.Session()
        session.headers.update({"Accept": "application/json"})
    
    # Try real login first
    try:
        email = os.getenv("WI_EMAIL", "jdarr@cannaellc.com")
        password = os.getenv("WI_PASSWORD", "QuantCredit25!@#")
        website = os.getenv("WI_WEBSITE", "hedgemap")
        x_token = os.getenv("WI_X_TOKEN", "R4108Vkiu09C9Bau6G7jx9yP0lpCUf5s")
        x_api_key = os.getenv("WI_X_API_KEY", "xySBkpCDm80nkOxHxU9k7AXqRciSz79fKyqYBb0")
        direct_token = os.getenv("WI_DIRECT_TOKEN", "%2B4UzmUlfO%2FrgjM4XRPBoHeg2X75aStPqeFr6Uy%2BkiXw%3D")
        
        # Decode the direct token if it contains percent signs
        decoded_token = unquote(direct_token) if "%" in direct_token else direct_token
        
        if email and password:
            print(f"🔑 Attempting login with credentials...")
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
            
            response = session.post(login_url, data=payload, headers=login_headers, timeout=30)
            
            if response.status_code == 200:
                # Try to extract token from various possible response formats
                data = response.json()
                
                # Check different possible token keys
                token_keys = ["X-AUTH-TOKEN", "x-auth-token", "token", "access_token", "api_key"]
                for key in token_keys:
                    if key in data:
                        token = data[key]
                        print(f"✅ Login successful! Token received.")
                        return token
                
                # If we got here, we couldn't find a token in the response
                print("⚠️ Login successful but no token found in response. Falling back to direct token.")
            else:
                print(f"⚠️ Login failed with status code {response.status_code}. Falling back to direct token.")
    except Exception as e:
        print(f"⚠️ Login attempt failed: {str(e)}. Falling back to direct token.")
    
    # Fallback to direct token
    direct_token = os.getenv(
        "WI_DIRECT_TOKEN",
        "%2B4UzmUlfO%2FrgjM4XRPBoHeg2X75aStPqeFr6Uy%2BkiXw%3D"
    )

    # If the token contains percent signs, decode it
    token = unquote(direct_token) if "%" in direct_token else direct_token
    print(f"✅ Using direct authentication token (decoded if needed)")
    return token

def get_headers(auth_token):
    """Get headers for API requests with all required authentication."""
    # Match curl command headers exactly
    return {
        "X-Token": os.getenv("WI_X_TOKEN", "R4108Vkiu09C9Bau6G7jx9yP0lpCUf5s"),
        "website": os.getenv("WI_WEBSITE", "hedgemap"),
        "x-api-key": os.getenv("WI_X_API_KEY", "xySBkpCDm80nkOxHxU9k7AXqRciSz79fKyqYBb0"),
        "X-AUTH-TOKEN": auth_token,                # raw token, not URL-encoded
        "Content-Type": "application/json",        # Default content type for most API calls
    }

def request_with_auto_login(method, url, **kwargs):
    """Make a request with auto-relogin on 401 responses."""
    # Ensure we always have a token
    if "X-AUTH-TOKEN" not in session.headers:
        token = login(session)
        session.headers.update(get_headers(token))

    r = session.request(method, url, timeout=30, allow_redirects=False, **kwargs)
    if r.status_code == 401:
        # Token expired or invalid. Re-login and retry once.
        print(f"⚠️ Received 401 Unauthorized. Re-authenticating...")
        token = login(session)
        session.headers.update(get_headers(token))
        r = session.request(method, url, timeout=30, allow_redirects=False, **kwargs)
    r.raise_for_status()
    return r

def get_all_investors():
    """Get all institutional investors from the API."""
    url = f"{BASE_URL}/institutional_investors"
    r = request_with_auto_login("GET", url)
    return r.json().get("items", [])

def get_investor_details(investor_id):
    """Get detailed information for a specific investor."""
    url = f"{BASE_URL}/institutional_investors/{investor_id}"
    r = request_with_auto_login("GET", url)
    return r.json()

def get_fund_investors(fund_id):
    """Get investors for a specific fund using the correct investments endpoint."""
    url = f"{BASE_URL}/investments?fund={fund_id}"
    r = request_with_auto_login("GET", url)
    return r.json()

def get_fund_articles(fund_id):
    """Get articles for a specific fund."""
    url = f"{BASE_URL}/articles?fund_id={fund_id}"
    r = request_with_auto_login("GET", url)
    return r.json()

def check_for_new_articles(previous_counts):
    """Check for new articles across all competitor funds and get latest articles."""
    current_counts = {}
    new_articles = []
    latest_articles = []
    
    print("🔍 Checking for new articles across competitor funds...")
    
    for fund_id in FUND_IDS:
        try:
            # Get fund name first
            fund_info = get_fund_info(fund_id)
            fund_name = fund_info.get('name', f'Fund {fund_id}')
            
            # Get articles for this fund
            url = f"{BASE_URL}/funds/{fund_id}/articles"
            try:
                response = request_with_auto_login("GET", url)
                
                if response.status_code == 200:
                    articles = response.json().get('data', [])
                    article_count = len(articles)
                    
                    # Update current count
                    current_counts[fund_id] = article_count
                    
                    # Check if this is more than we had before
                    previous_count = previous_counts.get(fund_id, 0)
                    
                    if article_count > previous_count:
                        # New articles found!
                        new_article_count = article_count - previous_count
                        print(f"🔔 {new_article_count} new article(s) for {fund_name}")
                        
                        # Add the new articles to our list
                        for article in articles[:new_article_count]:
                            new_articles.append({
                                'fund_id': fund_id,
                                'fund_name': fund_name,
                                'article_id': article.get('id'),
                                'article_title': article.get('title', 'No title'),
                                'article_date': article.get('date', 'Unknown date'),
                                'article_summary': article.get('summary', 'No summary available'),
                                'article_url': article.get('url', '#')
                            })
                            
                    # Add to latest articles list
                    for article in articles[:5]:  # Just get the 5 most recent
                        latest_articles.append({
                            'fund_id': fund_id,
                            'fund_name': fund_name,
                            'article_id': article.get('id'),
                            'article_title': article.get('title', 'No title'),
                            'article_date': article.get('date', 'Unknown date'),
                            'article_summary': article.get('summary', 'No summary available'),
                            'article_url': article.get('url', '#')
                        })
                        
                elif response.status_code == 401 or response.status_code == 403:
                    print(f"❌ Authentication error for {fund_name}: {response.status_code}. Please check API credentials.")
                    current_counts[fund_id] = previous_counts.get(fund_id, 0)
                elif response.status_code == 404:
                    print(f"❌ Fund {fund_name} (ID: {fund_id}) not found: {response.status_code}")
                    current_counts[fund_id] = previous_counts.get(fund_id, 0)
                else:
                    print(f"❌ Error getting articles for {fund_name}: HTTP {response.status_code} - {response.text[:100]}")
                    current_counts[fund_id] = previous_counts.get(fund_id, 0)
                    
            except requests.exceptions.Timeout:
                print(f"⏱️ Timeout while getting articles for {fund_name}. Network may be slow.")
                current_counts[fund_id] = previous_counts.get(fund_id, 0)
            except requests.exceptions.ConnectionError:
                print(f"🌐 Connection error while getting articles for {fund_name}. Check network connection.")
                current_counts[fund_id] = previous_counts.get(fund_id, 0)
            except requests.exceptions.RequestException as req_err:
                print(f"❌ Request error for {fund_name}: {req_err}")
                current_counts[fund_id] = previous_counts.get(fund_id, 0)
            except ValueError as json_err:
                print(f"❌ Invalid JSON response for {fund_name}: {json_err}")
                current_counts[fund_id] = previous_counts.get(fund_id, 0)
                
        except Exception as e:
            print(f"❌ Error checking articles for fund {fund_id}: {str(e)}")
            print(f"   Error type: {type(e).__name__}")
            current_counts[fund_id] = previous_counts.get(fund_id, 0)
    
    if new_articles:
        print(f"🚨 Found {len(new_articles)} new articles!")
    else:
        print(" No new articles found")
    
    return current_counts, new_articles, latest_articles

def filter_investors_by_preferences(investors, preferences=None):
    """
    Filter investors based on specified preferences.
    
    Args:
        investors: List of investor dictionaries
        preferences: Dict with filtering criteria like:
            {
                'structured_credit': True,
                'emerging_manager': True,
                'min_aum': 100000000,  # $100M minimum
                'locations': ['New York', 'London'],
                'exclude_keywords': ['pension', 'endowment']
            }
    """
    if not preferences:
        return investors
    
    filtered = []
    
    for investor in investors:
        # Skip if investor data is incomplete
        if not investor.get('name'):
            continue
            
        # AUM filtering
        if preferences.get('min_aum'):
            aum = investor.get('aum', 0)
            if isinstance(aum, str):
                # Try to extract numeric value from string
                import re
                aum_match = re.search(r'[\d,]+', str(aum).replace('$', '').replace('M', '000000').replace('B', '000000000'))
                aum = int(aum_match.group().replace(',', '')) if aum_match else 0
            if aum < preferences['min_aum']:
                continue
        
        # Location filtering
        if preferences.get('locations'):
            location = investor.get('location', '').lower()
            if not any(loc.lower() in location for loc in preferences['locations']):
                continue
        
        # Keyword exclusions
        if preferences.get('exclude_keywords'):
            name_lower = investor.get('name', '').lower()
            if any(keyword.lower() in name_lower for keyword in preferences['exclude_keywords']):
                continue
        
        # Structured credit interest (placeholder - would need additional API data)
        if preferences.get('structured_credit'):
            # This would require additional API calls to get investment preferences
            # For now, we'll include all investors
            pass
        
        # Emerging manager interest (placeholder - would need additional API data)
        if preferences.get('emerging_manager'):
            # This would require additional API calls to get investment preferences
            # For now, we'll include all investors
            pass
        
        filtered.append(investor)
    
    return filtered

def get_fund_info(fund_id):
    """Get basic fund information with improved error handling."""
    url = f"{BASE_URL}/funds/{fund_id}"
    try:
        r = request_with_auto_login("GET", url)
        r.raise_for_status()
        return r.json()
    except requests.exceptions.HTTPError as http_err:
        status_code = getattr(http_err.response, 'status_code', 0)
        if status_code == 401 or status_code == 403:
            raise ValueError(f"Authentication error: HTTP {status_code}. Please check API credentials.")
        elif status_code == 404:
            raise ValueError(f"Fund ID {fund_id} not found (HTTP 404)")
        else:
            response_text = getattr(http_err.response, 'text', '')[:100]
            raise ValueError(f"HTTP error {status_code}: {response_text}")
    except requests.exceptions.Timeout:
        raise ValueError(f"Request timed out for fund {fund_id}. Network may be slow.")
    except requests.exceptions.ConnectionError:
        raise ValueError(f"Connection error for fund {fund_id}. Check network connection.")
    except requests.exceptions.RequestException as req_err:
        raise ValueError(f"Request error: {str(req_err)}")
    except ValueError as json_err:
        raise ValueError(f"Invalid JSON response: {str(json_err)}")
    except Exception as e:
        raise ValueError(f"Unexpected error: {str(e)} ({type(e).__name__})")


def export_fund_data(preferences=None, filename="competitor_funds_data.csv"):
    """
    Export available competitor fund data.
    Note: Investor endpoints require higher API access level.
    
    Args:
        preferences: Dict with filtering criteria
        filename: Output CSV filename
    """
    auth_token = login()
    headers = get_headers(auth_token)
    
    rows = []
    total_funds = len(FUND_IDS)
    
    print(f"Fetching data for {total_funds} competitor funds...")
    print("Note: Investor data requires upgraded API access")
    
    for fund_id in FUND_IDS:
        try:
            fund_data = get_fund_info(fund_id, headers)
            
            # Extract relevant information with safe gets
            fund_name = fund_data.get('name', f'Fund {fund_id}')
            management_company = fund_data.get('management_company', {})
            
            # Build a complete row with all necessary fields
            rows.append({
                "fund_id": fund_id,
                "fund_name": fund_name,
                "management_company": management_company.get('name', 'Unknown'),
                "total_group_assets": fund_data.get('total_group_assets', 'Unknown'),
                "strategy_codes": fund_data.get('strategy_codes', 'Unknown'),
                "inception_date": fund_data.get('inception_date', 'Unknown'),
                "contact_count": len(fund_data.get('contacts', [])),
                "service_provider_count": len(fund_data.get('service_providers', [])),
                "last_updated": datetime.now().strftime('%Y-%m-%d %H:%M:%S')
            })
            
            print(f"✅ {fund_name}")
            
        except Exception as e:
            error_msg = f"Error: {str(e)}"
            print(f"❌ Error retrieving data for fund {fund_id}: {e}")
            print(f"   Error type: {type(e).__name__}")
            rows.append({
                "fund_id": fund_id,
                "fund_name": f"Error: Fund {fund_id}",
                "management_company": "Unknown",
                "total_group_assets": "Unknown",
                "strategy_codes": "Unknown",
                "inception_date": "Unknown",
                "contact_count": 0,
                "service_provider_count": 0,
                "last_updated": datetime.now().strftime('%Y-%m-%d %H:%M:%S'),
                "error": error_msg
            })

    # Export to CSV with error handling
    try:
        if not rows:
            print("\n⚠️ No data to export. Check API connection and credentials.")
            return None, 0
            
        df = pd.DataFrame(rows)
        
        # Ensure directory exists
        output_dir = os.path.dirname(filename)
        if output_dir and not os.path.exists(output_dir):
            try:
                os.makedirs(output_dir)
                print(f"Created directory: {output_dir}")
            except Exception as dir_err:
                print(f"⚠️ Could not create directory {output_dir}: {dir_err}")
                # Fall back to current directory
                filename = os.path.basename(filename)
        
        # Try to export the data
        df.to_csv(filename, index=False)
        
        # Calculate success rate
        success_count = sum(1 for row in rows if "error" not in row)
        success_rate = (success_count / len(rows)) * 100 if rows else 0
        
        print(f"\n✅ Fund data exported to {filename}")
        print(f"Total funds processed: {len(rows)}")
        print(f"Successful: {success_count}/{len(rows)} ({success_rate:.1f}%)")
        
        if success_rate < 100:
            print(f"⚠️ Some funds had errors. Check the CSV file for details.")
            
        print("\n⚠️  IMPORTANT: To get investor data, you need to:")
        print("   1. Contact With Intelligence support to upgrade API access")
        print("   2. Request access to 'Institutional_Investors' endpoint")
        print("   3. Once upgraded, this tool will automatically work with investor data")
        
        return filename, len(rows)
        
    except Exception as e:
        print(f"\n❌ Error exporting data to CSV: {e}")
        print(f"   Error type: {type(e).__name__}")
        
        # Try to save to a backup file
        try:
            backup_filename = f"backup_fund_data_{datetime.now().strftime('%Y%m%d_%H%M%S')}.csv"
            pd.DataFrame(rows).to_csv(backup_filename, index=False)
            print(f"✅ Data saved to backup file: {backup_filename}")
            return backup_filename, len(rows)
        except Exception as backup_err:
            print(f"❌ Could not save backup file: {backup_err}")
            return None, len(rows)

def get_investor_aum(investor_id):
    """Get detailed AUM information for a specific investor with improved error handling."""
    try:
        url = f"{BASE_URL}/institutional_investors/{investor_id}"
        try:
            r = request_with_auto_login("GET", url)
            
            if r.status_code == 200:
                investor_details = r.json()
                aum = investor_details.get("aum")
                currency = investor_details.get("currency", {}).get("short_name", "") if investor_details.get("currency") else ""
                return aum, currency
            elif r.status_code == 401 or r.status_code == 403:
                print(f"🔒 Authentication error getting AUM for investor {investor_id}: HTTP {r.status_code}")
                print("   Please check API credentials or upgrade API access level")
                return None, None
            elif r.status_code == 404:
                print(f"⚠️ Investor {investor_id} not found: HTTP 404")
                return None, None
            else:
                print(f"❌ Error getting AUM for investor {investor_id}: HTTP {r.status_code} - {r.text[:100]}")
                return None, None
                
        except requests.exceptions.Timeout:
            print(f"⏱️ Timeout while getting AUM for investor {investor_id}. Network may be slow.")
            return None, None
        except requests.exceptions.ConnectionError:
            print(f"🌐 Connection error while getting AUM for investor {investor_id}. Check network connection.")
            return None, None
        except requests.exceptions.RequestException as req_err:
            print(f"❌ Request error for investor {investor_id}: {req_err}")
            return None, None
        except ValueError as json_err:
            print(f"❌ Invalid JSON response for investor {investor_id}: {json_err}")
            return None, None
            
    except Exception as e:
        print(f"❌ Unexpected error getting AUM for investor {investor_id}: {str(e)}")
        print(f"   Error type: {type(e).__name__}")
        return None, None

def get_fund_investor_relationships(headers):
    """Get investor-fund relationships for all competitor funds with improved error handling."""
    print("🔄 Getting fund-investor relationships...")
    print("🔍 Note: Attempting to fetch AUM data for each investor...")
    
    fund_investor_data = []
    success_count = 0
    error_count = 0
    
    for fund_id in FUND_IDS:
        try:
            print(f"   Checking fund {fund_id}...")
            
            # Get fund info first with error handling
            try:
                fund_info = get_fund_info(fund_id, headers)
                fund_name = fund_info.get("name", f"Fund {fund_id}")
                
                # Get investors for this fund using the correct endpoint
                try:
                    investors_response = get_fund_investors(fund_id, headers)
                    investors = investors_response.get("items", [])
                    
                    if investors:
                        print(f"   ✅ Found {len(investors)} investors for {fund_name}")
                        
                        # Display investor names immediately
                        for i, investment in enumerate(investors, 1):
                            # Fix: Use 'institutional_investor' instead of 'investor'
                            investor = investment.get("institutional_investor", {})
                            investor_name = investor.get("name", "Unknown")
                            
                            print(f"      {i:2d}. {investor_name}")
                        
                        investor_success = 0
                        investor_error = 0
                        
                        for investment in investors:
                            investor = investment.get("institutional_investor", {})
                            if investor:
                                investor_id = investor.get("id")
                                investor_name = investor.get("name", "Unknown")
                                
                                # Try to get AUM data from individual investor endpoint
                                investor_aum = None
                                aum_currency = ""
                                
                                if investor_id:
                                    try:
                                        print(f"      → Fetching AUM for {investor_name}...")
                                        investor_aum, aum_currency = get_investor_aum(investor_id)
                                        if investor_aum is not None:
                                            investor_success += 1
                                        else:
                                            investor_error += 1
                                    except Exception as aum_err:
                                        print(f"      ⚠️ Could not get AUM for {investor_name}: {aum_err}")
                                        investor_error += 1
                                
                                fund_investor_data.append({
                                    "fund_id": fund_id,
                                    "fund_name": fund_name,
                                    "investor_id": investor_id,
                                    "investor_name": investor_name,
                                    "investor_aum": investor_aum,
                                    "aum_currency": aum_currency,
                                    "investment_amount": investment.get("amount"),
                                    "investment_currency": investment.get("currency", {}).get("short_name", ""),
                                    "investment_date": investment.get("date"),
                                    "investor_type": investor.get("type", {}).get("name", "") if investor.get("type") else "",
                                    "investor_location": investor.get("address", {}).get("country", {}).get("name", "") if investor.get("address") else ""
                                })
                        
                        print(f"   ℹ️ AUM data retrieved for {investor_success}/{len(investors)} investors")
                        success_count += 1
                    else:
                        print(f"   ⚠️ No investors found for {fund_name}")
                        error_count += 1
                        
                except Exception as inv_err:
                    print(f"   ❌ Error getting investors for {fund_name}: {str(inv_err)}")
                    print(f"      Error type: {type(inv_err).__name__}")
                    error_count += 1
                    continue
                    
            except Exception as fund_err:
                print(f"   ❌ Error getting fund info for ID {fund_id}: {str(fund_err)}")
                print(f"      Error type: {type(fund_err).__name__}")
                error_count += 1
                continue
                
        except Exception as e:
            print(f"   ❌ Unexpected error processing fund {fund_id}: {str(e)}")
            print(f"      Error type: {type(e).__name__}")
            error_count += 1
            continue
    
    print(f"\nℹ️ Fund processing summary:")
    print(f"   - Total funds: {len(FUND_IDS)}")
    print(f"   - Successful: {success_count}")
    print(f"   - Failed: {error_count}")
    print(f"   - Total relationships found: {len(fund_investor_data)}")
    
    return fund_investor_data

def export_investors_when_available(preferences=None, filename="fund_investors_data.csv"):
    """
    Export fund-investor relationships showing which investors are in which funds.
    Enhanced with robust error handling and fallback mechanisms.
    """
    print("🔄 Getting fund-investor relationships...")
    
    try:
        # Get authentication with error handling
        try:
            auth_token = login()
            headers = get_headers(auth_token)
        except Exception as auth_err:
            print(f"❌ Authentication error: {str(auth_err)}")
            print("   Cannot proceed without valid authentication")
            return None, 0
        
        # Get fund-investor relationships using the correct endpoints
        try:
            fund_investor_data = get_fund_investor_relationships()
            
            if not fund_investor_data:
                print("⚠️ No fund-investor relationships found")
                print("   Falling back to fund data export...")
                return export_fund_data(preferences, filename.replace('investors_', 'funds_'))
                
            print(f"✅ Found {len(fund_investor_data)} fund-investor relationships!")
            
            # Create professional DataFrame with enhanced formatting and error handling
            try:
                df = pd.DataFrame(fund_investor_data)
                
                # Reorder and rename columns for professional presentation
                column_mapping = {
                    'investor_name': 'Investor Name',
                    'fund_name': 'Fund Name',
                    'investor_aum': 'Investor AUM',
                    'aum_currency': 'AUM Currency',
                    'investment_amount': 'Investment Amount (USD)',
                    'investment_currency': 'Currency',
                    'investment_date': 'Investment Date',
                    'investor_type': 'Investor Type',
                    'investor_location': 'Investor Location',
                    'fund_id': 'Fund ID',
                    'investor_id': 'Investor ID'
                }
                
                # Select and reorder columns for professional presentation
                professional_columns = [
                    'Investor Name', 'Fund Name', 'Investor AUM', 'AUM Currency',
                    'Investment Amount (USD)', 'Currency', 'Investment Date', 
                    'Investor Type', 'Investor Location', 'Fund ID', 'Investor ID'
                ]
                
                # Safely rename columns with error handling
                try:
                    df = df.rename(columns=column_mapping)
                    
                    # Check if all columns exist before selecting
                    missing_columns = [col for col in professional_columns if col not in df.columns]
                    if missing_columns:
                        print(f"⚠️ Warning: Missing columns in data: {', '.join(missing_columns)}")
                        # Use only available columns
                        available_columns = [col for col in professional_columns if col in df.columns]
                        df = df[available_columns]
                    else:
                        df = df[professional_columns]
                        
                except Exception as col_err:
                    print(f"⚠️ Column formatting error: {str(col_err)}")
                    # Continue with original dataframe
                
                # Format data with error handling
                try:
                    # Format investment amounts professionally
                    if 'Investment Amount (USD)' in df.columns:
                        df['Investment Amount (USD)'] = df['Investment Amount (USD)'].apply(
                            lambda x: f"${x:,.2f}" if pd.notna(x) and x != "" and isinstance(x, (int, float)) else "Not Disclosed"
                        )
                    
                    # Format AUM amounts professionally
                    if 'Investor AUM' in df.columns:
                        df['Investor AUM'] = df['Investor AUM'].apply(
                            lambda x: f"${x:,.0f}" if pd.notna(x) and x != "" and isinstance(x, (int, float)) and x != 0 else "Not Available"
                        )
                except Exception as format_err:
                    print(f"⚠️ Data formatting error: {str(format_err)}")
                    # Continue with unformatted data
                
                # Clean up empty fields
                df = df.fillna("Not Available")
                df = df.replace("", "Not Available")
                
                # Sort by Fund Name, then by Investor Name for professional organization
                try:
                    if 'Fund Name' in df.columns and 'Investor Name' in df.columns:
                        df = df.sort_values(['Fund Name', 'Investor Name'])
                except Exception as sort_err:
                    print(f"⚠️ Sorting error: {str(sort_err)}")
                    # Continue with unsorted data
                
                # Add professional timestamp
                from datetime import datetime
                timestamp = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
                
                # Create professional filename with timestamp
                professional_filename = f"Competitor_Fund_Investors_Report_{datetime.now().strftime('%Y%m%d_%H%M%S')}.csv"
                
                # Export with professional formatting and error handling
                try:
                    # Ensure directory exists
                    output_dir = os.path.dirname(professional_filename)
                    if output_dir and not os.path.exists(output_dir):
                        try:
                            os.makedirs(output_dir)
                        except Exception as dir_err:
                            print(f"⚠️ Could not create directory {output_dir}: {dir_err}")
                            # Fall back to current directory
                            professional_filename = os.path.basename(professional_filename)
                    
                    df.to_csv(professional_filename, index=False, encoding='utf-8-sig')
                    print(f"💼 Professional report exported to: {professional_filename}")
                except Exception as export_err:
                    print(f"❌ Error exporting to CSV: {str(export_err)}")
                    # Try a backup filename
                    try:
                        backup_filename = f"backup_investor_report_{datetime.now().strftime('%Y%m%d_%H%M%S')}.csv"
                        df.to_csv(backup_filename, index=False)
                        print(f"✅ Data saved to backup file: {backup_filename}")
                        professional_filename = backup_filename
                    except Exception as backup_err:
                        print(f"❌ Could not save backup file: {str(backup_err)}")
                        return None, len(fund_investor_data)
                
                # Display professional summary with error handling
                try:
                    print(f"\n📊 PROFESSIONAL FUND-INVESTOR INTELLIGENCE REPORT")
                    print("=" * 70)
                    print(f"Report Generated: {timestamp}")
                    print(f"Total Relationships: {len(fund_investor_data)}")
                    
                    if 'Fund Name' in df.columns:
                        print(f"Unique Funds: {df['Fund Name'].nunique()}")
                    if 'Investor Name' in df.columns:
                        print(f"Unique Investors: {df['Investor Name'].nunique()}")
                    print("=" * 70)
                    
                    # Show top funds by investor count
                    if 'Fund Name' in df.columns:
                        fund_counts = df['Fund Name'].value_counts().head(5)
                        print(f"\n🏆 TOP 5 FUNDS BY INVESTOR COUNT:")
                        for i, (fund_name, count) in enumerate(fund_counts.items(), 1):
                            print(f"{i:2d}. {fund_name[:50]:<50} ({count} investors)")
                    
                    # Show sample relationships in professional format
                    print(f"\n📋 SAMPLE INVESTOR RELATIONSHIPS:")
                    print("-" * 70)
                    sample_df = df.head(10)
                    for idx, row in sample_df.iterrows():
                        print(f"• {row.get('Investor Name', 'Unknown')}")
                        print(f"  ↳ Fund: {row.get('Fund Name', 'Unknown')}")
                        if 'Investor AUM' in row and row.get('Investor AUM') != "Not Available":
                            print(f"  ↳ AUM: {row.get('Investor AUM')} {row.get('AUM Currency', '')}")
                        if 'Investment Amount (USD)' in row and row.get('Investment Amount (USD)') != "Not Disclosed":
                            print(f"  ↳ Investment: {row.get('Investment Amount (USD)')}")
                        if 'Investor Location' in row and row.get('Investor Location') != "Not Available":
                            print(f"  ↳ Location: {row.get('Investor Location')}")
                        print()
                    
                    if len(df) > 10:
                        print(f"... and {len(df) - 10} more relationships in the full report")
                    
                    print("=" * 70)
                    print(f"💼 FULL PROFESSIONAL REPORT: {professional_filename}")
                    print("=" * 70)
                except Exception as display_err:
                    print(f"⚠️ Error displaying report summary: {str(display_err)}")
                    print(f"Report saved to: {professional_filename}")
                
                return professional_filename, len(fund_investor_data)
                
            except Exception as df_err:
                print(f"❌ Error processing investor data: {str(df_err)}")
                print(f"   Error type: {type(df_err).__name__}")
                print("   Falling back to fund data export...")
                return export_fund_data(preferences, filename.replace('investors_', 'funds_'))
                
        except Exception as rel_err:
            print(f"❌ Error getting fund-investor relationships: {str(rel_err)}")
            print(f"   Error type: {type(rel_err).__name__}")
            print("   Falling back to fund data export...")
            return export_fund_data(preferences, filename.replace('investors_', 'funds_'))
            
    except Exception as e:
        print(f"❌ Unexpected error in export process: {str(e)}")
        print(f"   Error type: {type(e).__name__}")
        print("   Falling back to fund data export...")
        try:
            return export_fund_data(preferences, filename.replace('investors_', 'funds_'))
        except Exception as fallback_err:
            print(f"❌ Fallback also failed: {str(fallback_err)}")
            return None, 0

def save_article_counts(counts, filename="article_counts.json"):
    """Save article counts to track changes over time with improved error handling."""
    if not counts:
        print("⚠️ No article counts to save")
        return False
        
    try:
        # Ensure directory exists
        output_dir = os.path.dirname(filename)
        if output_dir and not os.path.exists(output_dir):
            try:
                os.makedirs(output_dir)
                print(f"Created directory: {output_dir}")
            except Exception as dir_err:
                print(f"⚠️ Could not create directory {output_dir}: {dir_err}")
                # Fall back to current directory
                filename = os.path.basename(filename)
        
        # Create backup of previous counts if exists
        if os.path.exists(filename):
            try:
                import shutil
                backup_name = f"{os.path.splitext(filename)[0]}_backup_{datetime.now().strftime('%Y%m%d_%H%M%S')}.json"
                shutil.copy2(filename, backup_name)
                print(f"✅ Created backup of previous counts: {backup_name}")
            except Exception as backup_err:
                print(f"⚠️ Could not create backup: {backup_err}")
        
        # Save the new counts
        with open(filename, 'w') as f:
            import json
            json.dump(counts, f, indent=2)  # Pretty print with indentation
            print(f"✅ Article counts saved to {filename}")
            return True
            
    except PermissionError:
        print(f"❌ Permission denied when saving to {filename}")
        # Try alternative location
        alt_filename = f"article_counts_{datetime.now().strftime('%Y%m%d_%H%M%S')}.json"
        try:
            with open(alt_filename, 'w') as f:
                import json
                json.dump(counts, f, indent=2)
                print(f"✅ Article counts saved to alternative file: {alt_filename}")
                return True
        except Exception as alt_err:
            print(f"❌ Could not save to alternative file: {alt_err}")
            return False
            
    except Exception as e:
        print(f"❌ Error saving article counts: {e}")
        print(f"   Error type: {type(e).__name__}")
        return False

def load_article_counts(filename="article_counts.json"):
    """Load previous article counts with improved error handling."""
    try:
        if not os.path.exists(filename):
            print(f"ℹ️ No previous article counts found at {filename}. Starting fresh.")
            return {}
            
        with open(filename, 'r') as f:
            import json
            data = json.load(f)
            count = sum(1 for _ in data.values())
            print(f"✅ Loaded article counts for {len(data)} funds with {count} total articles")
            return data
            
    except FileNotFoundError:
        print(f"ℹ️ Article counts file not found: {filename}. Starting fresh.")
        return {}
        
    except json.JSONDecodeError as json_err:
        print(f"❌ Invalid JSON in article counts file: {json_err}")
        
        # Try to recover from backup if available
        backup_files = glob.glob(f"{os.path.splitext(filename)[0]}_backup_*.json")
        if backup_files:
            # Get the most recent backup
            latest_backup = max(backup_files, key=os.path.getmtime)
            print(f"ℹ️ Attempting to recover from backup: {latest_backup}")
            try:
                with open(latest_backup, 'r') as backup_f:
                    backup_data = json.load(backup_f)
                    print(f"✅ Successfully recovered from backup")
                    return backup_data
            except Exception as backup_err:
                print(f"❌ Could not recover from backup: {backup_err}")
                return {}
        else:
            print("⚠️ No backup files found. Starting fresh.")
            return {}
            
    except PermissionError:
        print(f"❌ Permission denied when reading {filename}")
        return {}
        
    except Exception as e:
        print(f"❌ Error loading article counts: {e}")
        print(f"   Error type: {type(e).__name__}")
        return {}

def send_email_via_outlook(subject, body, recipients, attachment_path=None):
    """Send email using Outlook via win32com (corporate-friendly)."""
    try:
        import win32com.client
        
        # Create Outlook application object
        outlook = win32com.client.Dispatch("Outlook.Application")
        
        # Create mail item
        mail = outlook.CreateItem(0)  # 0 = olMailItem
        
        # Set email properties
        mail.Subject = subject
        mail.Body = body
        mail.To = "; ".join(recipients)
        
        # Add attachment if provided
        if attachment_path and os.path.exists(attachment_path):
            mail.Attachments.Add(os.path.abspath(attachment_path))
        
        # Send email
        mail.Send()
        
        print(f"✅ Email sent successfully via Outlook to {len(recipients)} recipients")
        return True
        
    except ImportError:
        print("⚠️  win32com not available. Installing...")
        try:
            import subprocess
            subprocess.check_call(["pip", "install", "pywin32"])
            print("✅ pywin32 installed. Please restart the script.")
            return False
        except Exception as e:
            print(f"❌ Error installing pywin32: {e}")
            return False
            
    except Exception as e:
        print(f"❌ Error sending email via Outlook: {e}")
        print("Possible issues:")
        print("- Outlook not installed or not configured")
        print("- Outlook security settings blocking automation")
        print("- User not logged into Outlook")
        return False

def send_news_alert(new_articles):
    """Send immediate email alert for new articles using the email utility module."""
    if not new_articles:
        return
    
    print(f"🚨 Sending news alert for {len(new_articles)} new articles...")
    
    # Use our centralized email utility function
    success, message = send_news_alert_email(
        new_articles=new_articles,
        debug=True  # Enable debug output
    )
    
    if success:
        print(f"✅ {message}")
    else:
        print(f"❌ {message}")
    
    return success

def generate_fund_summary_report():
    """Generate a meaningful summary of fund changes and updates."""
    try:
        auth_token = login()
        headers = get_headers(auth_token)
        
        # Load previous fund data if exists
        previous_data = load_previous_fund_data()
        current_data = {}
        
        changes = []
        highlights = []
        
        print("🔍 Analyzing competitor fund changes...")
        
        for fund_id in FUND_IDS:
            try:
                fund_info = get_fund_info(fund_id, headers)
                fund_name = fund_info.get('name', f'Fund {fund_id}')
                
                current_data[fund_id] = {
                    'name': fund_name,
                    'total_group_assets': fund_info.get('total_group_assets', ''),
                    'contacts_total': fund_info.get('contacts_total', 0),
                    'service_providers_total': fund_info.get('service_providers_total', 0),
                    'updated_on': fund_info.get('updated_on', ''),
                    'management_company': fund_info.get('management_company', {}).get('name', '') if fund_info.get('management_company') else '',
                    'strategy_codes': fund_info.get('strategy_codes', '')
                }
                
                # Check for changes
                if fund_id in previous_data:
                    prev = previous_data[fund_id]
                    curr = current_data[fund_id]
                    
                    # AUM changes
                    if prev.get('total_group_assets') != curr.get('total_group_assets'):
                        changes.append(f"💰 {fund_name}: AUM changed from {prev.get('total_group_assets', 'N/A')} to {curr.get('total_group_assets', 'N/A')}")
                    
                    # Contact changes
                    if prev.get('contacts_total') != curr.get('contacts_total'):
                        changes.append(f"📞 {fund_name}: Contacts changed from {prev.get('contacts_total', 0)} to {curr.get('contacts_total', 0)}")
                    
                    # Service provider changes
                    if prev.get('service_providers_total') != curr.get('service_providers_total'):
                        changes.append(f"🏢 {fund_name}: Service providers changed from {prev.get('service_providers_total', 0)} to {curr.get('service_providers_total', 0)}")
                
                # Highlight large funds
                aum_str = str(current_data[fund_id]['total_group_assets'])
                if any(char.isdigit() for char in aum_str) and ('B' in aum_str or int(''.join(filter(str.isdigit, aum_str))) > 1000):
                    highlights.append(f"🏆 {fund_name}: {current_data[fund_id]['total_group_assets']} ({current_data[fund_id]['strategy_codes']})")
                    
            except Exception as e:
                print(f"❌ Error analyzing fund {fund_id}: {e}")
        
        # Save current data for next comparison
        save_previous_fund_data(current_data)
        
        return changes, highlights, current_data
        
    except Exception as e:
        print(f"Error generating fund summary: {e}")
        return [], [], {}

def save_previous_fund_data(data, filename="previous_fund_data.json"):
    """Save fund data for comparison next time."""
    try:
        with open(filename, 'w') as f:
            import json
            json.dump(data, f)
    except Exception as e:
        print(f"Error saving fund data: {e}")

def load_previous_fund_data(filename="previous_fund_data.json"):
    """Load previous fund data for comparison."""
    try:
        with open(filename, 'r') as f:
            import json
            return json.load(f)
    except FileNotFoundError:
        return {}
    except Exception as e:
        print(f"Error loading previous fund data: {e}")
        return {}

def send_email_report(csv_filename, recipient_count):
    """Send enhanced intelligence report via email using the email utility module."""
    
    print("📊 Generating enhanced intelligence report...")
    
    # Try to get top investors for the report
    top_investors = []
    try:
        # Try to load investor data from the most recent CSV file
        investor_files = glob.glob("fund_investors_data.csv") or glob.glob("investors_by_fund.csv")
        if investor_files:
            investor_file = max(investor_files, key=os.path.getctime)
            print(f"Loading investor data from {investor_file}...")
            df = pd.read_csv(investor_file)
            # Get top 5 investors by AUM if available
            if 'investor_aum' in df.columns and 'investor_name' in df.columns:
                df = df.sort_values('investor_aum', ascending=False)
                top_investors = df.head(5).to_dict('records')
                print(f"Found {len(top_investors)} top investors by AUM")
            else:
                # Just get first 5 investors
                top_investors = df.head(5).to_dict('records')
                print(f"Found {len(top_investors)} investors (AUM data not available)")
    except Exception as e:
        print(f"Error loading investor data: {e}")
        top_investors = []
    
    # Generate meaningful fund analysis
    changes, highlights, current_data = generate_fund_summary_report()
    
    # Check for new articles and get latest articles
    auth_token = login()
    headers = get_headers(auth_token)
    previous_counts = load_article_counts()
    current_counts, new_articles, latest_articles = check_for_new_articles(headers, previous_counts)
    save_article_counts(current_counts)
    
    print("Sending weekly report email...")
    
    # Use our centralized email utility function
    success, message = send_weekly_report_email(
        changes=changes,
        highlights=highlights,
        new_articles=new_articles,
        top_investors=top_investors,
        debug=True  # Enable debug output
    )
    
    if success:
        print(f"✅ {message}")
    else:
        print(f"❌ {message}")
    
    return success


def run_news_monitoring():
    """Run news monitoring and send alerts if new articles found."""
    try:
        auth_token = login()
        headers = get_headers(auth_token)
        
        previous_counts = load_article_counts()
        current_counts, new_articles, latest_articles = check_for_new_articles(headers, previous_counts)
        
        if new_articles:
            send_news_alert(new_articles)
        
        save_article_counts(current_counts)
        
    except Exception as e:
        print(f"Error in news monitoring: {e}")

def run_weekly_report():
    """
    Generate and email the enhanced weekly intelligence report.
    Note: Full automation paused until investor API access is available.
    """
    print(f"📈 Running enhanced intelligence report at {datetime.now()}")
    print("⚠️  Note: Full automation paused pending investor API access")
    
    # Run news monitoring first
    run_news_monitoring()
    
    # Generate enhanced report (no CSV needed)
    send_email_report(None, len(FUND_IDS))

def start_scheduler():
    """
    Start the monitoring scheduler (PAUSED until investor API access).
    """
    print("⚠️  AUTOMATION PAUSED")
    print("Reason: Waiting for investor API access from With Intelligence")
    print()
    print("Current monitoring capabilities:")
    print("- ✅ News monitoring: Available")
    print("- ✅ Fund data tracking: Available")
    print("- ❌ Investor data: Requires API upgrade")
    print()
    print("To proceed:")
    print("1. Contact With Intelligence support for API upgrade")
    print("2. Request access to 'Institutional_Investors' endpoint")
    print("3. Once confirmed, restart with: python CompetitorFundInvestors.py --schedule")
    print()
    print("For manual operations:")
    print("- News check: python CompetitorFundInvestors.py --news")
    print("- Test report: python CompetitorFundInvestors.py --weekly")
    print("- Test email: python CompetitorFundInvestors.py --test-email")
    print()
    print("🔄 Automation is now active and running on schedule.")
    
    # Automated scheduling
    schedule.every().monday.at("09:00").do(run_weekly_report)
    schedule.every().monday.at("09:00").do(run_news_monitoring)
    schedule.every(4).hours.do(run_news_monitoring)
    schedule.every().day.at("08:00").do(export_investors_when_available)
    
    while True:
        schedule.run_pending()
        time.sleep(60)

def test_email():
    """Send a test email to verify email functionality"""
    print("\n📧 Sending test email...")
    try:
        # Use our email utility functions to send test emails
        print("Sending test weekly report email...")
        success1, message1 = send_weekly_report_email(
            changes=["Test fund change 1", "Test fund change 2"],
            highlights=["Test highlight 1", "Test highlight 2"],
            new_articles=[{
                'fund_name': 'Test Fund',
                'article_title': 'Test Article',
                'article_date': datetime.now().strftime('%Y-%m-%d'),
                'article_summary': 'This is a test article summary for email testing purposes.',
                'article_url': 'https://example.com/test-article'
            }],
            top_investors=[{
                'investor_name': 'Test Investor',
                'fund_name': 'Test Fund',
                'investor_aum': 1000000
            }],
            debug=True
        )
        
        print("Sending test news alert email...")
        success2, message2 = send_news_alert_email(
            new_articles=[{
                'fund_name': 'Test Fund',
                'article_title': 'Breaking Test News',
                'article_date': datetime.now().strftime('%Y-%m-%d'),
                'article_summary': 'This is a test breaking news article summary for email testing purposes.',
                'article_url': 'https://example.com/test-breaking-news'
            }],
            debug=True
        )
        
        if success1 and success2:
            print("✅ Both test emails sent successfully")
            return True
        else:
            print(f"❌ Issues sending test emails: {message1}, {message2}")
            return False
    except Exception as e:
        print(f"❌ Error sending test email: {e}")
        return False

if __name__ == "__main__":
    import sys
    import argparse
    parser = argparse.ArgumentParser(description="Competitor Fund Investor Intelligence")
    parser.add_argument("--weekly", action="store_true", help="Generate weekly report")
    parser.add_argument("--news", action="store_true", help="Check for news")
    parser.add_argument("--funds", action="store_true", help="Export fund data")
    parser.add_argument("--investors", action="store_true", help="Export investor data")
    parser.add_argument("--schedule", action="store_true", help="Run scheduled tasks")
    parser.add_argument("--test-email", action="store_true", help="Send a test email")
    args = parser.parse_args()
    
    if args.test_email:
        # Send test email
        test_email()
    elif args.weekly:
        # Generate weekly report
        run_weekly_report()
    elif args.news:
        # Check for news
        run_news_monitoring()
    else:
        # Default: try investors, fall back to fund data
        export_investors_when_available()
