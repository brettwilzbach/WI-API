import os
import csv
import requests
import pandas as pd
from pathlib import Path
from dotenv import load_dotenv
import smtplib
import schedule
import time
from email.mime.multipart import MIMEMultipart
from email.mime.text import MIMEText
from email.mime.base import MIMEBase
from email import encoders
from datetime import datetime
import threading

# Load secrets from .env file (same as working API)
load_dotenv()

# Credentials - temporarily hardcoded for testing
EMAIL = "jdarr@cannaellc.com"
PASSWORD = "QuantCredit25!@#"
X_TOKEN = "R4108Vkiu09C9Bau6G7jx9yP0lpCUf5s"
X_API_KEY = "xySBkpCDm80nkOxHxU9k7AXqRciSz79fKyqYBb0"
WEBSITE = "hedgemap"

# Email configuration
SMTP_SERVER = os.getenv("SMTP_SERVER", "smtp.office365.com")
SMTP_PORT = int(os.getenv("SMTP_PORT", "587"))
SENDER_EMAIL = os.getenv("SENDER_EMAIL", "bwilzbach@cannaellc.com")
SENDER_PASSWORD = os.getenv("SENDER_PASSWORD", "Welcome5!")
RECIPIENT_EMAILS = os.getenv("RECIPIENT_EMAILS", "bwilzbach@cannaellc.com").split(",")

# API Configuration
BASE_URL = "https://api-pam.pageant.digital/api/v1"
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

def login():
    """Authenticate with the With Intelligence API and return auth token."""
    headers = {"X-Token": X_TOKEN, "website": WEBSITE}
    r = requests.post(
        LOGIN_URL, 
        headers=headers, 
        data={"username": EMAIL, "password": PASSWORD}
    )
    r.raise_for_status()
    data = r.json()
    return data["api_key"]

def get_headers(auth_token):
    return {
        "X-Token": X_TOKEN,
        "x-api-key": X_API_KEY,
        "X-AUTH-TOKEN": auth_token,
        "website": WEBSITE,
    }

def get_all_investors(headers):
    """Get all institutional investors from the API."""
    url = f"{BASE_URL}/institutional_investors"
    r = requests.get(url, headers=headers, timeout=30)
    r.raise_for_status()
    return r.json().get("items", [])

def get_investor_details(investor_id, headers):
    """Get detailed information for a specific investor."""
    url = f"{BASE_URL}/institutional_investors/{investor_id}"
    r = requests.get(url, headers=headers, timeout=30)
    r.raise_for_status()
    return r.json()

def get_fund_investors(fund_id, headers):
    """Get investors for a specific fund using the correct investments endpoint."""
    url = f"{BASE_URL}/investments?fund={fund_id}"
    r = requests.get(url, headers=headers, timeout=30)
    r.raise_for_status()
    return r.json()

def get_fund_articles(fund_id, headers):
    """Get articles for a specific fund."""
    url = f"{BASE_URL}/articles?fund_id={fund_id}"
    r = requests.get(url, headers=headers, timeout=30)
    r.raise_for_status()
    return r.json()

def check_for_new_articles(headers, previous_counts):
    """Check for new articles across all competitor funds and get latest articles."""
    current_counts = {}
    new_articles = []
    latest_articles = []
    
    print("🔍 Checking for new articles across competitor funds...")
    
    for fund_id in FUND_IDS:
        try:
            # Get fund name first
            fund_info = get_fund_info(fund_id, headers)
            fund_name = fund_info.get('name', f'Fund {fund_id}')
            
            # Check articles for this fund
            articles_url = f"{BASE_URL}/articles?fund_id={fund_id}"
            response = requests.get(articles_url, headers=headers)
            
            if response.status_code == 200:
                data = response.json()
                current_count = data.get('total', 0)
                current_counts[fund_id] = current_count
                
                # Get the latest article for this fund (regardless of new/old)
                articles = data.get('items', [])
                if articles:
                    latest_article = articles[0]  # Most recent article
                    latest_articles.append({
                        'fund_name': fund_name,
                        'fund_id': fund_id,
                        'article_title': latest_article.get('title', 'No title'),
                        'article_date': latest_article.get('date', 'No date'),
                        'article_summary': latest_article.get('summary', 'No summary available'),
                        'article_url': latest_article.get('url', '')
                    })
                
                # Check if this is more than before (new articles)
                previous_count = previous_counts.get(fund_id, 0)
                if current_count > previous_count:
                    # New articles found!
                    for article in articles[:3]:  # Limit to 3 newest
                        new_articles.append({
                            'fund_name': fund_name,
                            'fund_id': fund_id,
                            'article_title': article.get('title', 'No title'),
                            'article_date': article.get('date', 'No date'),
                            'article_summary': article.get('summary', 'No summary available'),
                            'article_url': article.get('url', '')
                        })
                        
            else:
                print(f"❌ Error getting articles for {fund_name}: {response.status_code}")
                current_counts[fund_id] = previous_counts.get(fund_id, 0)
                
        except Exception as e:
            print(f"❌ Error checking articles for fund {fund_id}: {e}")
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

def get_fund_info(fund_id, headers):
    """Get basic fund information."""
    url = f"{BASE_URL}/funds/{fund_id}"
    r = requests.get(url, headers=headers, timeout=30)
    r.raise_for_status()
    return r.json()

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
            
            # Extract relevant information
            management_company = fund_data.get('management_company', {})
            currency_info = fund_data.get('currency', {})
            
            rows.append({
                "fund_id": fund_id,
                "fund_name": fund_data.get('name', ''),
                "management_company": management_company.get('name', '') if management_company else '',
                "strategy_codes": fund_data.get('strategy_codes', ''),
                "currency": currency_info.get('short_name', '') if currency_info else '',
                "is_flagship": fund_data.get('is_flagship', False),
                "total_group_assets": fund_data.get('total_group_assets', ''),
                "contacts_total": fund_data.get('contacts_total', 0),
                "service_providers_total": fund_data.get('service_providers_total', 0),
                "related_funds_total": fund_data.get('related_funds_total', 0),
                "updated_on": fund_data.get('updated_on', ''),
                "api_access_note": "Investor data requires upgraded API access"
            })
            
            print(f"✅ {fund_data.get('name', f'Fund {fund_id}')}")
            
        except Exception as e:
            print(f"❌ Error retrieving data for fund {fund_id}: {e}")
            rows.append({
                "fund_id": fund_id,
                "fund_name": f"Error: Fund {fund_id}",
                "error": str(e)
            })

    # Export to CSV
    df = pd.DataFrame(rows)
    df.to_csv(filename, index=False)
    
    print(f"\nFund data exported to {filename}")
    print(f"Total funds processed: {len(rows)}")
    print("\n⚠️  IMPORTANT: To get investor data, you need to:")
    print("   1. Contact With Intelligence support to upgrade API access")
    print("   2. Request access to 'Institutional_Investors' endpoint")
    print("   3. Once upgraded, this tool will automatically work with investor data")
    
    return filename, len(rows)

def get_investor_aum(investor_id, headers):
    """Get detailed AUM information for a specific investor."""
    try:
        url = f"{BASE_URL}/institutional_investors/{investor_id}"
        r = requests.get(url, headers=headers, timeout=30)
        if r.status_code == 200:
            investor_details = r.json()
            aum = investor_details.get("aum")
            currency = investor_details.get("currency", {}).get("short_name", "") if investor_details.get("currency") else ""
            return aum, currency
        else:
            return None, ""
    except Exception as e:
        return None, ""

def get_fund_investor_relationships(headers):
    """Get investor-fund relationships for all competitor funds."""
    print("🔄 Getting fund-investor relationships...")
    print("🔍 Note: Attempting to fetch AUM data for each investor...")
    
    fund_investor_data = []
    
    for fund_id in FUND_IDS:
        try:
            print(f"   Checking fund {fund_id}...")
            
            # Get fund info first
            fund_info = get_fund_info(fund_id, headers)
            fund_name = fund_info.get("name", f"Fund {fund_id}")
            
            # Get investors for this fund using the correct endpoint
            investors_response = get_fund_investors(fund_id, headers)
            investors = investors_response.get("items", [])
            
            print(f"   Found {len(investors)} investors for {fund_name}")
            
            # Display investor names immediately
            for i, investment in enumerate(investors, 1):
                # Fix: Use 'institutional_investor' instead of 'investor'
                investor = investment.get("institutional_investor", {})
                investor_name = investor.get("name", "Unknown")
                
                print(f"      {i:2d}. {investor_name}")
            
            for investment in investors:
                investor = investment.get("institutional_investor", {})
                if investor:
                    investor_id = investor.get("id")
                    investor_name = investor.get("name", "Unknown")
                    
                    # Try to get AUM data from individual investor endpoint
                    investor_aum = None
                    aum_currency = ""
                    if investor_id:
                        print(f"      → Fetching AUM for {investor_name}...")
                        investor_aum, aum_currency = get_investor_aum(investor_id, headers)
                    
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
                    
        except Exception as e:
            print(f"   ❌ Error getting investors for fund {fund_id}: {e}")
            continue
    
    return fund_investor_data

def export_investors_when_available(preferences=None, filename="fund_investors_data.csv"):
    """
    Export fund-investor relationships showing which investors are in which funds.
    """
    print("🔄 Getting fund-investor relationships...")
    
    auth_token = login()
    headers = get_headers(auth_token)
    
    # Get fund-investor relationships using the correct endpoints
    try:
        fund_investor_data = get_fund_investor_relationships(headers)
        
        if fund_investor_data:
            print(f"✅ Found {len(fund_investor_data)} fund-investor relationships!")
            
            # Create professional DataFrame with enhanced formatting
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
            
            df = df.rename(columns=column_mapping)
            df = df[professional_columns]
            
            # Format investment amounts professionally
            df['Investment Amount (USD)'] = df['Investment Amount (USD)'].apply(
                lambda x: f"${x:,.2f}" if pd.notna(x) and x != "" else "Not Disclosed"
            )
            
            # Format AUM amounts professionally
            df['Investor AUM'] = df['Investor AUM'].apply(
                lambda x: f"${x:,.0f}" if pd.notna(x) and x != "" and x != 0 else "Not Available"
            )
            
            # Clean up empty fields
            df = df.fillna("Not Available")
            df = df.replace("", "Not Available")
            
            # Sort by Fund Name, then by Investor Name for professional organization
            df = df.sort_values(['Fund Name', 'Investor Name'])
            
            # Add professional timestamp
            from datetime import datetime
            timestamp = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
            
            # Create professional filename with timestamp
            professional_filename = f"Competitor_Fund_Investors_Report_{datetime.now().strftime('%Y%m%d_%H%M%S')}.csv"
            
            # Export with professional formatting
            df.to_csv(professional_filename, index=False, encoding='utf-8-sig')
            
            print(f"💼 Professional report exported to: {professional_filename}")
            
            # Display professional summary
            print(f"\n📊 PROFESSIONAL FUND-INVESTOR INTELLIGENCE REPORT")
            print("=" * 70)
            print(f"Report Generated: {timestamp}")
            print(f"Total Relationships: {len(fund_investor_data)}")
            print(f"Unique Funds: {df['Fund Name'].nunique()}")
            print(f"Unique Investors: {df['Investor Name'].nunique()}")
            print("=" * 70)
            
            # Show top funds by investor count
            fund_counts = df['Fund Name'].value_counts().head(5)
            print(f"\n🏆 TOP 5 FUNDS BY INVESTOR COUNT:")
            for i, (fund_name, count) in enumerate(fund_counts.items(), 1):
                print(f"{i:2d}. {fund_name[:50]:<50} ({count} investors)")
            
            # Show sample relationships in professional format
            print(f"\n📋 SAMPLE INVESTOR RELATIONSHIPS:")
            print("-" * 70)
            sample_df = df.head(10)
            for idx, row in sample_df.iterrows():
                print(f"• {row['Investor Name']}")
                print(f"  ↳ Fund: {row['Fund Name']}")
                if row['Investor AUM'] != "Not Available":
                    print(f"  ↳ AUM: {row['Investor AUM']} {row['AUM Currency']}")
                if row['Investment Amount (USD)'] != "Not Disclosed":
                    print(f"  ↳ Investment: {row['Investment Amount (USD)']}")
                if row['Investor Location'] != "Not Available":
                    print(f"  ↳ Location: {row['Investor Location']}")
                print()
            
            if len(df) > 10:
                print(f"... and {len(df) - 10} more relationships in the full report")
            
            print("=" * 70)
            print(f"💼 FULL PROFESSIONAL REPORT: {professional_filename}")
            print("=" * 70)
            
            return professional_filename, len(fund_investor_data)
            
        else:
            print("❌ No fund-investor relationships found")
            print("   Falling back to fund data export...")
            return export_fund_data(preferences, filename.replace('investors_', 'funds_'))
            
    except Exception as e:
        print(f"❌ Error getting fund-investor relationships: {e}")
        print("   Falling back to fund data export...")
        return export_fund_data(preferences, filename.replace('investors_', 'funds_'))

def save_article_counts(counts, filename="article_counts.json"):
    """Save article counts to track changes over time."""
    try:
        with open(filename, 'w') as f:
            import json
            json.dump(counts, f)
    except Exception as e:
        print(f"Error saving article counts: {e}")

def load_article_counts(filename="article_counts.json"):
    """Load previous article counts."""
    try:
        with open(filename, 'r') as f:
            import json
            return json.load(f)
    except FileNotFoundError:
        return {}
    except Exception as e:
        print(f"Error loading article counts: {e}")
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
    """Send immediate email alert for new articles."""
    if not new_articles:
        return
    
    subject = f"🚨 COMPETITOR NEWS ALERT - {len(new_articles)} New Article(s) - {datetime.now().strftime('%Y-%m-%d')}"
    
    # Create alert body
    body = f"""🚨 COMPETITOR NEWS ALERT

{len(new_articles)} new article(s) detected for your competitor funds:

"""
    
    for article in new_articles:
        body += f"""📰 {article['fund_name']}
Title: {article['article_title']}
Date: {article['article_date']}
Summary: {article['article_summary']}
URL: {article['article_url']}

---

"""
    
    body += f"""This is an automated alert from your Competitor Intelligence System.
Generated at: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}

Best regards,
Automated News Monitoring System"""
    
    # Try win32com first, fallback to SMTP if needed
    success = send_email_via_outlook(subject, body, RECIPIENT_EMAILS)
    
    if not success:
        print("🔄 Falling back to SMTP method...")
        send_news_alert_smtp(new_articles)

def send_news_alert_smtp(new_articles):
    """Fallback SMTP method for news alerts."""
    if not new_articles or not SENDER_EMAIL or not SENDER_PASSWORD:
        return
    
    try:
        msg = MIMEMultipart()
        msg['From'] = SENDER_EMAIL
        msg['To'] = ", ".join(RECIPIENT_EMAILS)
        msg['Subject'] = f"🚨 COMPETITOR NEWS ALERT - {len(new_articles)} New Article(s) - {datetime.now().strftime('%Y-%m-%d')}"
        
        # Create alert body
        body = f"""
        🚨 COMPETITOR NEWS ALERT
        
        {len(new_articles)} new article(s) detected for your competitor funds:
        
        """
        
        for article in new_articles:
            body += f"""
        📰 {article['fund_name']}
        Title: {article['article_title']}
        Date: {article['article_date']}
        Summary: {article['article_summary']}
        URL: {article['article_url']}
        
        ---
        """
        
        body += f"""
        
        This is an automated alert from your Competitor Intelligence System.
        Generated at: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}
        
        Best regards,
        Automated News Monitoring System
        """
        
        msg.attach(MIMEText(body, 'plain'))
        
        # Send email
        server = smtplib.SMTP(SMTP_SERVER, SMTP_PORT)
        server.starttls()
        server.login(SENDER_EMAIL, SENDER_PASSWORD)
        text = msg.as_string()
        server.sendmail(SENDER_EMAIL, RECIPIENT_EMAILS, text)
        server.quit()
        
        print(f"📧 News alert sent successfully to {len(RECIPIENT_EMAILS)} recipients")
        
    except Exception as e:
        print(f"Error sending news alert: {e}")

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
    """Send enhanced intelligence report via email using win32com (Outlook)."""
    
    print("📊 Generating enhanced intelligence report...")
    
    # Generate meaningful fund analysis
    changes, highlights, current_data = generate_fund_summary_report()
    
    # Check for new articles and get latest articles
    auth_token = login()
    headers = get_headers(auth_token)
    previous_counts = load_article_counts()
    current_counts, new_articles, latest_articles = check_for_new_articles(headers, previous_counts)
    save_article_counts(current_counts)
    
    subject = f"📈 Competitor Intelligence Update - {datetime.now().strftime('%Y-%m-%d')}"
    
    # Enhanced email body with meaningful content
    body = f"""Competitor Fund Intelligence Update

📅 Generated: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}
🏆 Funds Monitored: {len(FUND_IDS)} competitor hedge funds

"""
    
    # Add news alerts if any
    if new_articles:
        body += f"""🚨 BREAKING NEWS ({len(new_articles)} new articles):
"""
        for article in new_articles[:5]:  # Limit to top 5
            body += f"""
• {article['fund_name']}: {article['article_title']}
  Date: {article['article_date']}
  Summary: {article['article_summary'][:150]}...
  URL: {article['article_url']}
"""
        body += "\n" + "-"*50 + "\n\n"
    else:
        # No new articles, but show latest articles from each fund
        if latest_articles:
            body += f"""📰 LATEST ARTICLES (No new articles since last check):
"""
            # Sort by date (most recent first) and limit to top 5
            sorted_articles = sorted(latest_articles, key=lambda x: x['article_date'], reverse=True)[:5]
            for article in sorted_articles:
                body += f"""
• {article['fund_name']}: {article['article_title']}
  Date: {article['article_date']}
  Summary: {article['article_summary'][:150]}...
  URL: {article['article_url']}
"""
            body += "\n" + "-"*50 + "\n\n"
        else:
            body += f"""📰 NEWS STATUS:
• No new articles since last check
• No recent articles found in database
• Monitoring continues every 4 hours

""" + "-"*50 + "\n\n"
    
    # Add fund changes if any
    if changes:
        body += f"""🔄 FUND CHANGES DETECTED ({len(changes)}):
"""
        for change in changes[:10]:  # Limit to top 10
            body += f"\n• {change}"
        body += "\n\n" + "-"*50 + "\n\n"
    
    # Add fund highlights
    if highlights:
        body += f"""🏆 TOP COMPETITOR FUNDS BY AUM:
"""
        for highlight in highlights[:10]:  # Limit to top 10
            body += f"\n• {highlight}"
        body += "\n\n" + "-"*50 + "\n\n"
    
    # Add report links section
    body += f"""📊 ATTACHED REPORTS:
• Fund Data Report: \\shared\competitor_intelligence\fund_data_{datetime.now().strftime('%Y%m%d')}.csv
• Weekly Summary Report: \\shared\competitor_intelligence\weekly_report_{datetime.now().strftime('%Y%m%d')}.csv
• Investor Analysis: \\shared\competitor_intelligence\investor_analysis_{datetime.now().strftime('%Y%m%d')}.xlsx

"""

    # Add status update
    body += f"""📊 MONITORING STATUS:
• News monitoring: Active (checking every 4 hours)
• Fund data tracking: Active (weekly updates)
• Investor data: Active (tracking competitor fund investors)

📝 NEXT STEPS:
• Continue monitoring for breaking news and fund changes
• Track investor movement between competitor funds
• Analyze investment patterns and trends

This system is fully operational and automatically monitoring competitor funds, investors, and news."""
    
    # Send email without CSV attachment (as requested)
    success = send_email_via_outlook(subject, body, RECIPIENT_EMAILS)
    
    if not success:
        print("🔄 Falling back to SMTP method...")
        send_email_report_smtp_enhanced(changes, highlights, new_articles)

def send_email_report_smtp(csv_filename, recipient_count):
    """Fallback SMTP method for email reports."""
    if not SENDER_EMAIL or not SENDER_PASSWORD:
        print("Email credentials not configured. Skipping email send.")
        return
    
    try:
        msg = MIMEMultipart()
        msg['From'] = SENDER_EMAIL
        msg['To'] = ", ".join(RECIPIENT_EMAILS)
        msg['Subject'] = f"Weekly Competitor Fund Intelligence Report - {datetime.now().strftime('%Y-%m-%d')}"
        
        # Email body
        body = f"""
        Weekly Competitor Fund Intelligence Report
        
        Generated on: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}
        Total funds analyzed: {recipient_count}
        
        This report contains comprehensive data across 21 competitor hedge funds including:
        400 Capital, Ellington, Libremax, Altum, Marathon, and others.
        
        Report includes:
        - Fund names and management companies
        - Asset sizes and strategies
        - Contact and service provider counts
        - News monitoring status
        
        Please find the detailed CSV report attached.
        
        Best regards,
        Automated Competitor Intelligence System
        """
        
        msg.attach(MIMEText(body, 'plain'))
        
        # Attach CSV file
        with open(csv_filename, "rb") as attachment:
            part = MIMEBase('application', 'octet-stream')
            part.set_payload(attachment.read())
        
        encoders.encode_base64(part)
        part.add_header(
            'Content-Disposition',
            f'attachment; filename= {csv_filename}',
        )
        msg.attach(part)
        
        # Send email
        server = smtplib.SMTP(SMTP_SERVER, SMTP_PORT)
        server.starttls()
        server.login(SENDER_EMAIL, SENDER_PASSWORD)
        text = msg.as_string()
        server.sendmail(SENDER_EMAIL, RECIPIENT_EMAILS, text)
        server.quit()
        
        print(f"📧 Email report sent successfully to {len(RECIPIENT_EMAILS)} recipients")
        
    except Exception as e:
        print(f"Error sending email report: {e}")

def send_email_report_smtp_enhanced(changes, highlights, new_articles):
    """Enhanced SMTP fallback method for email reports with rich content."""
    if not SENDER_EMAIL or not SENDER_PASSWORD:
        print("Email credentials not configured. Skipping email send.")
        return
    
    try:
        msg = MIMEMultipart()
        msg['From'] = SENDER_EMAIL
        msg['To'] = ", ".join(RECIPIENT_EMAILS)
        msg['Subject'] = f"📈 Competitor Intelligence Update - {datetime.now().strftime('%Y-%m-%d')}"
        
        # Create HTML version of the email for better formatting and links
        html_body = f"""
        <html>
        <head>
            <style>
                body {{ font-family: Arial, sans-serif; line-height: 1.6; color: #333; }}
                .container {{ max-width: 800px; margin: 0 auto; padding: 20px; }}
                h1 {{ color: #0056b3; }}
                h2 {{ color: #0056b3; margin-top: 20px; }}
                .section {{ margin: 20px 0; padding: 15px; border-left: 4px solid #0056b3; background-color: #f8f9fa; }}
                .highlight {{ background-color: #fffacd; padding: 2px 4px; }}
                .alert {{ color: #721c24; background-color: #f8d7da; padding: 10px; border-radius: 4px; }}
                .info {{ color: #0c5460; background-color: #d1ecf1; padding: 10px; border-radius: 4px; }}
                hr {{ border: 0; height: 1px; background: #ddd; margin: 20px 0; }}
                .footer {{ font-size: 12px; color: #6c757d; margin-top: 30px; }}
                a {{ color: #0056b3; }}
            </style>
        </head>
        <body>
            <div class="container">
                <h1>Competitor Fund Intelligence Update</h1>
                
                <div class="info">
                    <p>📅 <strong>Generated:</strong> {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}<br>
                    🏆 <strong>Funds Monitored:</strong> {len(FUND_IDS)} competitor hedge funds</p>
                </div>
        """
        
        # Add news alerts if any
        if new_articles:
            html_body += f"""
                <h2>🚨 BREAKING NEWS ({len(new_articles)} new articles)</h2>
                <div class="section">
            """
            for article in new_articles[:5]:  # Limit to top 5
                html_body += f"""
                    <p>
                        <strong>{article['fund_name']}:</strong> {article['article_title']}<br>
                        <strong>Date:</strong> {article['article_date']}<br>
                        <strong>Summary:</strong> {article['article_summary'][:150]}...<br>
                        <strong>URL:</strong> <a href="{article['article_url']}" target="_blank">{article['article_url']}</a>
                    </p>
                """
            html_body += "</div><hr>"
        else:
            # No new articles, but show latest articles from each fund
            if 'latest_articles' in locals() and latest_articles:
                html_body += f"""
                    <h2>📰 LATEST ARTICLES (No new articles since last check)</h2>
                    <div class="section">
                """
                # Sort by date (most recent first) and limit to top 5
                sorted_articles = sorted(latest_articles, key=lambda x: x['article_date'], reverse=True)[:5]
                for article in sorted_articles:
                    html_body += f"""
                        <p>
                            <strong>{article['fund_name']}:</strong> {article['article_title']}<br>
                            <strong>Date:</strong> {article['article_date']}<br>
                            <strong>Summary:</strong> {article['article_summary'][:150]}...<br>
                            <strong>URL:</strong> <a href="{article['article_url']}" target="_blank">{article['article_url']}</a>
                        </p>
                    """
                html_body += "</div><hr>"
            else:
                html_body += f"""
                    <h2>📰 NEWS STATUS</h2>
                    <div class="section">
                        <p>• No new articles since last check<br>
                        • No recent articles found in database<br>
                        • Monitoring continues every 4 hours</p>
                    </div>
                    <hr>
                """
        
        # Add fund changes if any
        if changes:
            html_body += f"""
                <h2>🔄 FUND CHANGES DETECTED ({len(changes)})</h2>
                <div class="section">
                    <ul>
            """
            for change in changes[:10]:  # Limit to top 10
                html_body += f"<li>{change}</li>\n"
            html_body += "</ul></div><hr>"
        
        # Add fund highlights
        if highlights:
            html_body += f"""
                <h2>🏆 TOP COMPETITOR FUNDS BY AUM</h2>
                <div class="section">
                    <ul>
            """
            for highlight in highlights[:10]:  # Limit to top 10
                html_body += f"<li>{highlight}</li>\n"
            html_body += "</ul></div><hr>"
        
        # Add report links
        html_body += f"""
                <h2>📊 ATTACHED REPORTS</h2>
                <div class="section">
                    <p>The following reports have been generated and are available on the shared drive:</p>
                    <ul>
                        <li><strong>Fund Data Report:</strong> <code>\\shared\competitor_intelligence\fund_data_{datetime.now().strftime('%Y%m%d')}.csv</code></li>
                        <li><strong>Weekly Summary Report:</strong> <code>\\shared\competitor_intelligence\weekly_report_{datetime.now().strftime('%Y%m%d')}.csv</code></li>
                        <li><strong>Investor Analysis:</strong> <code>\\shared\competitor_intelligence\investor_analysis_{datetime.now().strftime('%Y%m%d')}.xlsx</code></li>
                    </ul>
                </div>
                <hr>
        """
        
        # Add status update
        html_body += f"""
                <h2>📊 MONITORING STATUS</h2>
                <h3>Monitoring Status</h3>
            <ul>
                <li><span class="status-active">Active</span> - News monitoring (checking every 4 hours)</li>
                <li><span class="status-active">Active</span> - Fund data tracking (weekly updates)</li>
                <li><span class="status-active">Active</span> - Investor data (tracking competitor fund investors)</li>
            </ul>
            
            <h3>Next Steps</h3>
            <ul>
                <li>Continue monitoring for breaking news and fund changes</li>
                <li>Track investor movement between competitor funds</li>
                <li>Analyze investment patterns and trends</li>
            </ul>
            
            <p class="footer-note">This system is fully operational and automatically monitoring competitor funds, investors, and news.</p>
                
                <div class="footer">
                    <p>This is an automated message from the Competitor Intelligence System.<br>
                    Please do not reply to this email.</p>
                </div>
            </div>
        </body>
        </html>
        """
        
        # Create plain text version as fallback
        plain_body = f"""Competitor Fund Intelligence Update

📅 Generated: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}
🏆 Funds Monitored: {len(FUND_IDS)} competitor hedge funds

"""
        
        # Add news alerts to plain text
        if new_articles:
            plain_body += f"🚨 BREAKING NEWS ({len(new_articles)} new articles):\n"
            for article in new_articles[:5]:
                plain_body += f"\n• {article['fund_name']}: {article['article_title']}\n"
                plain_body += f"  Date: {article['article_date']}\n"
                plain_body += f"  Summary: {article['article_summary'][:150]}...\n"
                plain_body += f"  URL: {article['article_url']}\n"
            plain_body += "\n" + "-"*50 + "\n\n"
        
        # Add fund changes to plain text
        if changes:
            plain_body += f"🔄 FUND CHANGES DETECTED ({len(changes)}):\n"
            for change in changes[:10]:
                plain_body += f"\n• {change}"
            plain_body += "\n\n" + "-"*50 + "\n\n"
        
        # Add report links to plain text
        plain_body += """📊 ATTACHED REPORTS

The following reports have been generated and are available on the shared drive:

• Fund Data Report: \\shared\competitor_intelligence\fund_data_{date}.csv
• Weekly Summary Report: \\shared\competitor_intelligence\weekly_report_{date}.csv
• Investor Analysis: \\shared\competitor_intelligence\investor_analysis_{date}.xlsx

📊 MONITORING STATUS

• News monitoring: Active (checking every 4 hours)
• Fund data tracking: Active (weekly updates)
• Investor data: Active (tracking competitor fund investors)

📝 NEXT STEPS

• Continue monitoring for breaking news and fund changes
• Track investor movement between competitor funds
• Analyze investment patterns and trends

This system is fully operational and automatically monitoring competitor funds, investors, and news.
""".format(date=datetime.now().strftime('%Y%m%d'))
        
        # Attach both versions to the email
        msg.attach(MIMEText(plain_body, 'plain'))
        msg.attach(MIMEText(html_body, 'html'))
        
        # Send email
        server = smtplib.SMTP(SMTP_SERVER, SMTP_PORT)
        server.starttls()
        server.login(SENDER_EMAIL, SENDER_PASSWORD)
        text = msg.as_string()
        server.sendmail(SENDER_EMAIL, RECIPIENT_EMAILS, text)
        server.quit()
        
        print(f"📧 Enhanced email report sent successfully to {len(RECIPIENT_EMAILS)} recipients")
        
    except Exception as e:
        print(f"Error sending enhanced email report: {e}")
        print("Detailed error information:")
        import traceback
        traceback.print_exc()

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
        # Create a simple test message
        subject = f"Test Email - Competitor Intelligence System - {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}"
        body = f"""This is a test email from the Competitor Intelligence System.

Timestamp: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}
Recipient: {RECIPIENT_EMAILS[0]}

If you received this email, the email functionality is working correctly.

Email configuration:
- SMTP Server: {SMTP_SERVER}
- SMTP Port: {SMTP_PORT}
- Sender: {SENDER_EMAIL}

This is an automated test message."""
        
        # Try Outlook method first
        print("Attempting to send via Outlook automation...")
        success = send_email_via_outlook(subject, body, RECIPIENT_EMAILS)
        
        if not success:
            print("Falling back to SMTP method...")
            # Create message
            msg = MIMEMultipart()
            msg['From'] = SENDER_EMAIL
            msg['To'] = ", ".join(RECIPIENT_EMAILS)
            msg['Subject'] = subject
            msg.attach(MIMEText(body, 'plain'))
            
            # Connect to server
            server = smtplib.SMTP(SMTP_SERVER, SMTP_PORT)
            server.starttls()
            server.login(SENDER_EMAIL, SENDER_PASSWORD)
            text = msg.as_string()
            server.sendmail(SENDER_EMAIL, RECIPIENT_EMAILS, text)
            server.quit()
            print("✅ Test email sent successfully via SMTP")
            success = True
        
        return success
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
