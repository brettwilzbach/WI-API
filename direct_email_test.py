#!/usr/bin/env python3
"""
Direct email test script for sending both weekly report and breaking news alert emails.
Uses the shared email utility module for consistent formatting and behavior.
"""
import sys
from datetime import datetime

# Import from our email utility module
from email_utils import send_weekly_report_email, send_news_alert_email


def generate_sample_weekly_data():
    """Generate sample data for weekly report email"""
    # Sample fund changes
    changes = [
        "Citadel Advisors increased AUM by $2.3B (now $57.8B)",
        "Point72 Asset Management added 3 new positions in tech sector",
        "Renaissance Technologies reduced healthcare exposure by 12%"
    ]
    
    # Sample fund highlights
    highlights = [
        "D.E. Shaw & Co reported highest quarterly returns among competitors",
        "Two Sigma Investments launched new AI-focused fund",
        "Bridgewater Associates announced new leadership team"
    ]
    
    # Sample news articles
    new_articles = [
        {
            "fund_name": "Citadel Advisors",
            "article_title": "Citadel's Griffin Says AI Investments Will Transform Finance",
            "article_date": "2025-08-12",
            "article_summary": "Ken Griffin, founder of Citadel Advisors, stated in a recent interview that the firm's investments in artificial intelligence will fundamentally transform financial markets over the next decade.",
            "article_url": "https://www.bloomberg.com/news/articles/2025-08-12/citadel-griffin-ai-investments"
        },
        {
            "fund_name": "Renaissance Technologies",
            "article_title": "Renaissance Technologies Reports 22% Return in Flagship Fund",
            "article_date": "2025-08-10",
            "article_summary": "Renaissance Technologies' Medallion Fund reported a 22% return for the first half of 2025, outperforming most hedge fund competitors and the broader market indices.",
            "article_url": "https://www.wsj.com/articles/renaissance-technologies-medallion-fund-returns-2025-11628599876"
        }
    ]
    
    # Sample investor data
    investor_data = [
        {"investor_name": "California Public Employees' Retirement System", "fund_name": "Bridgewater Associates", "investor_aum": 442500},
        {"investor_name": "Government Pension Investment Fund (Japan)", "fund_name": "Renaissance Technologies", "investor_aum": 1723600},
        {"investor_name": "Norway Government Pension Fund Global", "fund_name": "Two Sigma Investments", "investor_aum": 1345800},
        {"investor_name": "Abu Dhabi Investment Authority", "fund_name": "Citadel Advisors", "investor_aum": 829400},
        {"investor_name": "China Investment Corporation", "fund_name": "D.E. Shaw & Co", "investor_aum": 1222000}
    ]
    
    return changes, highlights, new_articles, investor_data


def test_weekly_report_email():
    """Send a test weekly report email using the email utility module"""
    print("Sending weekly report test email...")
    
    # Generate sample data
    changes, highlights, new_articles, investor_data = generate_sample_weekly_data()
    
    # Send the email using our utility function
    success, message = send_weekly_report_email(
        changes=changes,
        highlights=highlights,
        new_articles=new_articles,
        top_investors=investor_data,
        debug=True
    )
    
    if success:
        print(f"✅ {message}")
    else:
        print(f"❌ {message}")
    
    return success


def test_news_alert_email():
    """Send a test breaking news alert email using the email utility module"""
    print("Sending breaking news alert test email...")
    
    # Sample news articles
    new_articles = [
        {
            "fund_name": "Citadel Advisors",
            "article_title": "BREAKING: Citadel Advisors Acquires Quantum Fund for $3.2B",
            "article_date": "2025-08-19",
            "article_summary": "In a surprise move, Citadel Advisors announced today the acquisition of Quantum Fund for $3.2 billion. This acquisition represents one of the largest deals in the hedge fund industry this year.",
            "article_url": "https://www.bloomberg.com/news/articles/2025-08-19/citadel-acquires-quantum-fund"
        },
        {
            "fund_name": "Two Sigma Investments",
            "article_title": "Two Sigma Launches Revolutionary AI-Driven Credit Fund",
            "article_date": "2025-08-19",
            "article_summary": "Two Sigma Investments announced today the launch of a new credit fund that leverages advanced artificial intelligence to identify opportunities in fixed income markets.",
            "article_url": "https://www.wsj.com/articles/two-sigma-ai-credit-fund-launch-12983745"
        }
    ]
    
    # Send the email using our utility function
    success, message = send_news_alert_email(
        new_articles=new_articles,
        debug=True
    )
    
    if success:
        print(f"✅ {message}")
    else:
        print(f"❌ {message}")
    
    return success


def main():
    """Run both email tests"""
    print("\n=== COMPETITOR FUND EMAIL TESTS ===\n")
    
    # Test weekly report email
    weekly_success = test_weekly_report_email()
    
    print("\n---\n")
    
    # Test breaking news alert email
    news_success = test_news_alert_email()
    
    # Summary
    print("\n=== TEST SUMMARY ===")
    print(f"Weekly Report Email: {'✅ Success' if weekly_success else '❌ Failed'}")
    print(f"Breaking News Alert: {'✅ Success' if news_success else '❌ Failed'}")
    
    return weekly_success and news_success


if __name__ == "__main__":
    main()
    """
    
    # Add each article
    for article in new_articles:
        html_body += f"""
                <div class="article">
                    <div class="article-title">{article['fund_name']}: {article['article_title']}</div>
                    <div class="article-meta">
                        <strong>Date:</strong> {article['article_date']}
                    </div>
                    <div class="article-summary">
                        <strong>Summary:</strong> {article['article_summary']}
                    </div>
                    <div class="article-link">
                        <a href="{article['article_url']}" target="_blank">Read Full Article</a>
                    </div>
                </div>
        """
    
    # Close the HTML
    html_body += f"""
            </div>
            
            <div class="footer">
                <p>This is a test email for formatting review.</p>
            </div>
        </div>
    </body>
    </html>
    """
    
    # Create plain text version as fallback
    plain_body = f"""BREAKING NEWS ALERT - {len(new_articles)} New Articles - {datetime.now().strftime('%Y-%m-%d')}\n\nThis is a test email for formatting review."""
    
    # Attach both versions to the email
    msg.attach(MIMEText(plain_body, 'plain'))
    msg.attach(MIMEText(html_body, 'html'))
    
    try:
        # Connect to server
        print(f"Connecting to {SMTP_SERVER}:{SMTP_PORT}...")
        server = smtplib.SMTP(SMTP_SERVER, SMTP_PORT)
        server.set_debuglevel(1)  # Show all communication with the server
        
        # Start encryption
        print("Starting TLS...")
        server.starttls()
        
        # Login
        print(f"Logging in as {SENDER_EMAIL}...")
        server.login(SENDER_EMAIL, SENDER_PASSWORD)
        
        # Send email
        print("Sending email...")
        text = msg.as_string()
        server.sendmail(SENDER_EMAIL, RECIPIENT_EMAILS, text)
        
        # Close connection
        print("Closing connection...")
        server.quit()
        
        print("✅ Breaking news alert email sent successfully!")
        return True
        
    except Exception as e:
        print(f"❌ Error: {e}")
        traceback.print_exc()
        return False

if __name__ == "__main__":
    # Send both test emails
    print("\n=== SENDING WEEKLY REPORT EMAIL ===\n")
    weekly_success = send_weekly_report_email()
    
    print("\n=== SENDING BREAKING NEWS ALERT EMAIL ===\n")
    news_success = send_news_alert_email()
    
    if weekly_success and news_success:
        print("\n✅ Both test emails sent successfully!")
        sys.exit(0)
    else:
        print("\n❌ One or more emails failed to send.")
        sys.exit(1)
