#!/usr/bin/env python3
"""
Test script to send a sample breaking news alert email for formatting review.
"""
import sys
from datetime import datetime

# Import from our email utility module
from email_utils import send_news_alert_email

def generate_sample_news():
    """Generate sample breaking news data"""
    return [
        {
            "fund_name": "Citadel Advisors",
            "article_title": "BREAKING: Citadel Advisors Acquires Quantum Fund for $3.2B",
            "article_date": "2025-08-19",
            "article_summary": "In a surprise move, Citadel Advisors announced today the acquisition of Quantum Fund for $3.2 billion. This acquisition represents one of the largest deals in the hedge fund industry this year and significantly expands Citadel's quantitative trading capabilities.",
            "article_url": "https://www.bloomberg.com/news/articles/2025-08-19/citadel-acquires-quantum-fund"
        },
        {
            "fund_name": "Two Sigma Investments",
            "article_title": "Two Sigma Launches Revolutionary AI-Driven Credit Fund",
            "article_date": "2025-08-19",
            "article_summary": "Two Sigma Investments announced today the launch of a new credit fund that leverages advanced artificial intelligence to identify opportunities in fixed income markets. The fund, called Two Sigma Credit Opportunities, will start with $1.5 billion in assets.",
            "article_url": "https://www.wsj.com/articles/two-sigma-ai-credit-fund-launch-12983745"
        },
        {
            "fund_name": "Renaissance Technologies",
            "article_title": "Renaissance Technologies Reports Record 45% Return in Medallion Fund",
            "article_date": "2025-08-18",
            "article_summary": "Renaissance Technologies' flagship Medallion Fund has reported a record 45% return year-to-date, according to sources familiar with the matter. The performance significantly outpaces industry benchmarks and reinforces Medallion's status as one of the most successful hedge funds in history.",
            "article_url": "https://www.ft.com/content/renaissance-medallion-record-return"
        },
        {
            "fund_name": "D.E. Shaw & Co",
            "article_title": "D.E. Shaw Expands into Private Credit with $5B Commitment",
            "article_date": "2025-08-18",
            "article_summary": "D.E. Shaw & Co announced a major expansion into private credit markets with a $5 billion commitment to the strategy. The move comes as traditional hedge funds increasingly seek opportunities in private markets amid volatility in public markets.",
            "article_url": "https://www.reuters.com/business/finance/de-shaw-private-credit-expansion"
        },
        {
            "fund_name": "Millennium Management",
            "article_title": "Millennium Management Opens New Office in Singapore, Plans Asia Expansion",
            "article_date": "2025-08-17",
            "article_summary": "Millennium Management has opened a new office in Singapore as part of its strategic expansion in Asia. The firm plans to hire up to 100 investment professionals in the region over the next two years, focusing on opportunities in emerging Asian markets.",
            "article_url": "https://www.bloomberg.com/news/articles/2025-08-17/millennium-singapore-asia-expansion"
        }
    ]

def main():
    """Send a test breaking news alert email"""
    print("Sending test breaking news alert email...")
    
    # Generate sample news articles
    new_articles = generate_sample_news()
    
    # Send the email using our utility function
    success, message = send_news_alert_email(
        new_articles=new_articles,
        debug=True
    )
    
    if success:
        print(f"✅ {message}")
    else:
        print(f"❌ {message}")

if __name__ == "__main__":
    main()
