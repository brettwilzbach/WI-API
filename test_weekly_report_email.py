#!/usr/bin/env python3
"""
Test script to send a sample weekly report email for formatting review.
"""
import sys
import random
from datetime import datetime

# Import from our email utility module
from email_utils import send_weekly_report_email

def generate_sample_data():
    """Generate sample data for the test email"""
    
    # Sample fund changes
    changes = [
        "Citadel Advisors increased AUM by $2.3B (now $57.8B)",
        "Point72 Asset Management added 3 new positions in tech sector",
        "Renaissance Technologies reduced healthcare exposure by 12%",
        "Two Sigma Investments reported 18% YTD return (up from 14%)",
        "D.E. Shaw & Co added 5 new quant analysts to their team",
        "AQR Capital Management launched new ESG-focused fund",
        "Millennium Management increased fixed income allocation by 8%"
    ]
    
    # Sample fund highlights
    highlights = [
        "Bridgewater Associates: $124.7B AUM (largest in sample)",
        "Renaissance Technologies: 21.3% 5-year annualized return",
        "Two Sigma Investments: $67.5B AUM (up 15% YoY)",
        "Citadel Advisors: $57.8B AUM with 19.2% YTD performance",
        "D.E. Shaw & Co: $45.1B AUM with significant tech exposure",
        "Point72 Asset Management: $26.8B AUM (up 22% in 3 years)",
        "AQR Capital Management: $94.2B AUM with new quant strategies"
    ]
    
    # Sample news articles
    new_articles = [
        {
            "fund_name": "Citadel Advisors",
            "article_title": "Citadel's Griffin Says AI Investments Will Transform Finance",
            "article_date": "2025-08-15",
            "article_summary": "Ken Griffin, founder of Citadel, believes AI investments will fundamentally transform the financial industry over the next decade. Speaking at a conference in New York, Griffin outlined how machine learning is already changing their investment approach.",
            "article_url": "https://www.bloomberg.com/news/articles/2025-08-15/citadel-griffin-ai-investments"
        },
        {
            "fund_name": "Renaissance Technologies",
            "article_title": "Renaissance Technologies Founder Simons Donates $500M to AI Research",
            "article_date": "2025-08-12",
            "article_summary": "Jim Simons, the mathematician who founded Renaissance Technologies, has donated $500 million to fund artificial intelligence research at MIT and Cornell. The donation represents one of the largest ever made to academic AI research.",
            "article_url": "https://www.wsj.com/articles/renaissance-simons-donation-ai-research-12983745"
        }
    ]
    
    # Create sample investor data
    investor_data = [
        {"investor_name": "California Public Employees' Retirement System", "fund_name": "Bridgewater Associates", "investor_aum": 442500},
        {"investor_name": "Government Pension Investment Fund (Japan)", "fund_name": "Renaissance Technologies", "investor_aum": 1723600},
        {"investor_name": "Norway Government Pension Fund Global", "fund_name": "Two Sigma Investments", "investor_aum": 1345800},
        {"investor_name": "Abu Dhabi Investment Authority", "fund_name": "Citadel Advisors", "investor_aum": 829400},
        {"investor_name": "China Investment Corporation", "fund_name": "D.E. Shaw & Co", "investor_aum": 1222000}
    ]
    
    return changes, highlights, new_articles, investor_data

def main():
    """Send a test weekly report email"""
    print("Sending test weekly report email...")
    
    # Generate sample data
    changes, highlights, new_articles, investor_data = generate_sample_data()
    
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

if __name__ == "__main__":
    main()
