import os
import sys
from datetime import datetime

# Add the current directory to the path so we can import from CompetitorFundInvestors
sys.path.append(os.path.dirname(os.path.abspath(__file__)))

# Import the necessary functions
from CompetitorFundInvestors import send_email_report_smtp_enhanced

print("Sending test email...")
send_email_report_smtp_enhanced(
    changes=["Test change 1", "Test change 2"],
    highlights=["Test highlight 1", "Test highlight 2"],
    new_articles=[
        {
            "fund_name": "Test Fund",
            "article_title": "Test Article",
            "article_date": datetime.now().strftime("%Y-%m-%d"),
            "article_summary": "This is a test article summary for email testing purposes.",
            "article_url": "https://example.com/test-article"
        }
    ]
)
print("Test email sent!")
