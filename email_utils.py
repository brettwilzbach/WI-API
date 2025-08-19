#!/usr/bin/env python3
"""
Email utility module for Competitor Fund Intelligence System.
Provides shared functionality for sending emails with consistent formatting.
"""
import os
import smtplib
import traceback
from email.mime.multipart import MIMEMultipart
from email.mime.text import MIMEText
from email.mime.base import MIMEBase
from email import encoders
from datetime import datetime
from dotenv import load_dotenv
from typing import List, Dict, Any, Optional, Union, Tuple

# Load environment variables
load_dotenv()

# Email configuration
SMTP_SERVER = os.getenv("SMTP_SERVER", "smtp.office365.com")
SMTP_PORT = int(os.getenv("SMTP_PORT", "587"))
SENDER_EMAIL = os.getenv("SENDER_EMAIL", "bwilzbach@cannaellc.com")
SENDER_PASSWORD = os.getenv("SENDER_PASSWORD", "Welcome5!")
RECIPIENT_EMAILS = os.getenv("RECIPIENT_EMAILS", "bwilzbach@cannaellc.com").split(",")

# CSS styles for emails
COMMON_CSS = """
    body { font-family: Arial, sans-serif; line-height: 1.6; color: #333; }
    .container { max-width: 800px; margin: 0 auto; padding: 20px; }
    h2 { margin-top: 20px; }
    .section { margin: 20px 0; padding: 15px; border-left: 4px solid #0056b3; background-color: #f8f9fa; }
    .highlight { background-color: #e8f4f8; padding: 3px 5px; border-radius: 3px; }
    .status-active { color: #28a745; font-weight: bold; }
    .status-inactive { color: #dc3545; font-weight: bold; }
    .footer { font-size: 12px; color: #6c757d; margin-top: 30px; }
    a { color: #0056b3; }
    table { border-collapse: collapse; width: 100%; }
    th, td { padding: 8px; text-align: left; border: 1px solid #ddd; }
    th { background-color: #f2f2f2; }
"""

WEEKLY_REPORT_CSS = COMMON_CSS + """
    h1 { color: #0056b3; }
    h2 { color: #0056b3; }
    .section { border-left: 4px solid #0056b3; }
"""

NEWS_ALERT_CSS = COMMON_CSS + """
    h1 { color: #d9534f; }
    h2 { color: #d9534f; }
    .section { border-left: 4px solid #d9534f; }
    .article { margin-bottom: 20px; padding-bottom: 15px; border-bottom: 1px solid #eee; }
    .article-title { font-weight: bold; color: #d9534f; }
    .article-meta { font-size: 0.9em; color: #777; margin: 5px 0; }
    .article-summary { margin-top: 10px; }
"""

def format_aum(aum: Union[int, float, str]) -> str:
    """Format AUM values consistently."""
    if isinstance(aum, (int, float)):
        return f"${aum:,.0f}M" if aum >= 1000000 else f"${aum:,.0f}"
    else:
        return str(aum)

def create_email_message(
    subject: str,
    html_content: str,
    plain_content: str,
    sender: str = SENDER_EMAIL,
    recipients: List[str] = RECIPIENT_EMAILS
) -> MIMEMultipart:
    """Create a multipart email message with HTML and plain text versions."""
    msg = MIMEMultipart()
    msg['Subject'] = subject
    msg['From'] = sender
    msg['To'] = ", ".join(recipients)
    
    # Attach plain text and HTML versions
    msg.attach(MIMEText(plain_content, 'plain'))
    msg.attach(MIMEText(html_content, 'html'))
    
    return msg

def attach_file(msg: MIMEMultipart, file_path: str) -> None:
    """Attach a file to an email message."""
    if not os.path.exists(file_path):
        raise FileNotFoundError(f"Attachment file not found: {file_path}")
        
    with open(file_path, 'rb') as attachment:
        part = MIMEBase('application', 'octet-stream')
        part.set_payload(attachment.read())
        
    encoders.encode_base64(part)
    part.add_header(
        'Content-Disposition',
        f'attachment; filename={os.path.basename(file_path)}'
    )
    msg.attach(part)

def send_email(
    msg: MIMEMultipart,
    smtp_server: str = SMTP_SERVER,
    smtp_port: int = SMTP_PORT,
    sender_email: str = SENDER_EMAIL,
    sender_password: str = SENDER_PASSWORD,
    debug: bool = False
) -> Tuple[bool, str]:
    """
    Send an email using SMTP with TLS.
    
    Returns:
        Tuple of (success, message)
    """
    try:
        # Connect to server
        server = smtplib.SMTP(smtp_server, smtp_port)
        if debug:
            server.set_debuglevel(1)
        
        # Start encryption
        server.starttls()
        
        # Login
        server.login(sender_email, sender_password)
        
        # Send email
        recipients = msg['To'].split(', ')
        text = msg.as_string()
        server.sendmail(sender_email, recipients, text)
        
        # Close connection
        server.quit()
        
        return True, f"Email sent successfully to {len(recipients)} recipients"
        
    except Exception as e:
        error_msg = f"Error sending email: {str(e)}"
        if debug:
            traceback.print_exc()
        return False, error_msg

def send_email_via_outlook(
    subject: str,
    body: str,
    recipients: List[str],
    attachment_path: Optional[str] = None
) -> Tuple[bool, str]:
    """
    Send email using Outlook via win32com (corporate-friendly).
    
    Returns:
        Tuple of (success, message)
    """
    try:
        import win32com.client
        
        # Create Outlook application object
        outlook = win32com.client.Dispatch("Outlook.Application")
        
        # Create a new mail item
        mail = outlook.CreateItem(0)  # 0: olMailItem
        
        # Set recipients
        mail.To = ";".join(recipients)
        
        # Set subject and body
        mail.Subject = subject
        mail.HTMLBody = body
        
        # Add attachment if provided
        if attachment_path and os.path.exists(attachment_path):
            mail.Attachments.Add(attachment_path)
            
        # Send the email
        mail.Send()
        
        return True, f"Email sent successfully via Outlook to {len(recipients)} recipients"
        
    except ImportError:
        return False, "win32com not available. Cannot use Outlook method."
    except Exception as e:
        error_msg = f"Error sending email via Outlook: {str(e)}"
        traceback.print_exc()
        return False, error_msg

# Weekly report email templates
def create_weekly_report_html(
    changes: List[str],
    highlights: List[str],
    new_articles: List[Dict[str, Any]],
    top_investors: Optional[List[Dict[str, Any]]] = None
) -> str:
    """Create HTML content for weekly report email."""
    html_body = f"""
    <html>
    <head>
        <style>
            {WEEKLY_REPORT_CSS}
        </style>
    </head>
    <body>
        <div class="container">
            <h1>📈 Weekly Competitor Intelligence Report</h1>
            
            <div class="section">
                <p>📅 <strong>Report Date:</strong> {datetime.now().strftime('%Y-%m-%d')}<br>
                🔍 <strong>Funds Monitored:</strong> 7<br>
                📰 <strong>New Articles:</strong> {len(new_articles)}</p>
            </div>
            
            <h2>🔄 FUND CHANGES</h2>
            <div class="section">
                <ul>
    """
    
    # Add fund changes
    for change in changes:
        html_body += f"<li>{change}</li>\n"
    
    html_body += f"""
                </ul>
            </div>
            
            <h2>🏆 FUND HIGHLIGHTS</h2>
            <div class="section">
                <ul>
    """
    
    # Add fund highlights
    for highlight in highlights:
        html_body += f"<li>{highlight}</li>\n"
    
    html_body += f"""
                </ul>
            </div>
            
            <h2>📰 LATEST NEWS</h2>
            <div class="section">
    """
    
    # Add news articles
    if new_articles:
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
    else:
        html_body += "<p>No new articles found.</p>\n"
    
    html_body += f"""
            </div>
            
            <h2>🔍 KEY INVESTOR INSIGHTS</h2>
            <div class="section">
                <p>Top investors in competitor funds:</p>
                <table style="width:100%; border-collapse: collapse;">
                    <tr style="background-color: #f2f2f2;">
                        <th style="padding: 8px; text-align: left; border: 1px solid #ddd;">Investor Name</th>
                        <th style="padding: 8px; text-align: left; border: 1px solid #ddd;">Fund</th>
                        <th style="padding: 8px; text-align: right; border: 1px solid #ddd;">AUM</th>
                    </tr>
    """
    
    # Add investor rows dynamically
    if top_investors:
        for investor in top_investors:
            investor_name = investor.get('investor_name', 'Unknown')
            fund_name = investor.get('fund_name', 'Unknown')
            aum = investor.get('investor_aum', 'N/A')
            aum_formatted = format_aum(aum)
            
            html_body += f"""
                    <tr>
                        <td style="padding: 8px; text-align: left; border: 1px solid #ddd;">{investor_name}</td>
                        <td style="padding: 8px; text-align: left; border: 1px solid #ddd;">{fund_name}</td>
                        <td style="padding: 8px; text-align: right; border: 1px solid #ddd;">{aum_formatted}</td>
                    </tr>
            """
    else:
        html_body += f"""
                    <tr>
                        <td colspan="3" style="padding: 8px; text-align: center; border: 1px solid #ddd;">No investor data available</td>
                    </tr>
        """
    
    html_body += f"""
                </table>
                <p><em>Note: For complete investor details, please refer to the Investor Analysis report.</em></p>
            </div>
            
            <h2>📊 ATTACHED REPORTS</h2>
            <div class="section">
                <p>The following reports have been generated and are available on the shared drive:</p>
                <ul>
                    <li><strong>Fund Data Report:</strong> <code>\\shared\competitor_intelligence\fund_data_{datetime.now().strftime('%Y%m%d')}.csv</code></li>
                    <li><strong>Weekly Summary Report:</strong> <code>\\shared\competitor_intelligence\weekly_report_{datetime.now().strftime('%Y%m%d')}.csv</code></li>
                    <li><strong>Investor Analysis:</strong> <code>\\shared\competitor_intelligence\investor_analysis_{datetime.now().strftime('%Y%m%d')}.xlsx</code></li>
                </ul>
            </div>
            
            <h2>📊 MONITORING STATUS</h2>
            <div class="section">
                <ul>
                    <li><span class="status-active">Active</span> - News monitoring (checking every 4 hours)</li>
                    <li><span class="status-active">Active</span> - Fund data tracking (weekly updates)</li>
                    <li><span class="status-active">Active</span> - Investor data (tracking competitor fund investors)</li>
                </ul>
            </div>
            
            <div class="footer">
                <p>This is an automated report from the Competitor Intelligence System.<br>
                Please do not reply to this email.</p>
            </div>
        </div>
    </body>
    </html>
    """
    
    return html_body

def create_weekly_report_plain(
    changes: List[str],
    highlights: List[str],
    new_articles: List[Dict[str, Any]],
    top_investors: Optional[List[Dict[str, Any]]] = None
) -> str:
    """Create plain text content for weekly report email."""
    plain_body = f"""WEEKLY COMPETITOR INTELLIGENCE REPORT - {datetime.now().strftime('%Y-%m-%d')}

Report Date: {datetime.now().strftime('%Y-%m-%d')}
Funds Monitored: 7
New Articles: {len(new_articles)}

FUND CHANGES:
"""
    
    # Add fund changes to plain text
    for change in changes:
        plain_body += f"• {change}\n"
    
    plain_body += "\nFUND HIGHLIGHTS:\n"
    
    # Add fund highlights to plain text
    for highlight in highlights:
        plain_body += f"• {highlight}\n"
    
    plain_body += "\nLATEST NEWS:\n"
    
    # Add news articles to plain text
    if new_articles:
        for article in new_articles:
            plain_body += f"""• {article['fund_name']}: {article['article_title']}
  Date: {article['article_date']}
  Summary: {article['article_summary']}
  URL: {article['article_url']}\n"""
    else:
        plain_body += "No new articles found.\n"
    
    plain_body += "\nKEY INVESTOR INSIGHTS:\n"
    
    # Add investor data to plain text
    if top_investors:
        for investor in top_investors:
            investor_name = investor.get('investor_name', 'Unknown')
            fund_name = investor.get('fund_name', 'Unknown')
            aum = investor.get('investor_aum', 'N/A')
            aum_formatted = format_aum(aum)
            plain_body += f"• {investor_name} - {fund_name} - {aum_formatted}\n"
    else:
        plain_body += "No investor data available.\n"
    
    plain_body += """
MONITORING STATUS:
• Active - News monitoring (checking every 4 hours)
• Active - Fund data tracking (weekly updates)
• Active - Investor data (tracking competitor fund investors)

This is an automated report from the Competitor Intelligence System.
Please do not reply to this email.
"""
    
    return plain_body

# News alert email templates
def create_news_alert_html(new_articles: List[Dict[str, Any]]) -> str:
    """Create HTML content for news alert email."""
    html_body = f"""
    <html>
    <head>
        <style>
            {NEWS_ALERT_CSS}
        </style>
    </head>
    <body>
        <div class="container">
            <h1>🚨 BREAKING NEWS ALERT</h1>
            
            <div class="section">
                <p>📅 <strong>Alert Time:</strong> {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}<br>
                📰 <strong>New Articles:</strong> {len(new_articles)}</p>
            </div>
            
            <h2>BREAKING NEWS</h2>
            <div class="section">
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
                <p>This is an automated alert from the Competitor Intelligence System.<br>
                Please do not reply to this email.</p>
            </div>
        </div>
    </body>
    </html>
    """
    
    return html_body

def create_news_alert_plain(new_articles: List[Dict[str, Any]]) -> str:
    """Create plain text content for news alert email."""
    plain_body = f"""BREAKING NEWS ALERT - {len(new_articles)} New Articles

Alert Time: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}
New Articles: {len(new_articles)}

BREAKING NEWS:
"""
    
    # Add each article to plain text
    for article in new_articles:
        plain_body += f"""
• {article['fund_name']}: {article['article_title']}
  Date: {article['article_date']}
  Summary: {article['article_summary']}
  URL: {article['article_url']}
"""
    
    plain_body += """
This is an automated alert from the Competitor Intelligence System.
Please do not reply to this email.
"""
    
    return plain_body

# Convenience functions for sending specific types of emails
def send_weekly_report_email(
    changes: List[str],
    highlights: List[str],
    new_articles: List[Dict[str, Any]],
    top_investors: Optional[List[Dict[str, Any]]] = None,
    debug: bool = False
) -> Tuple[bool, str]:
    """Send a weekly report email with the provided data."""
    subject = f"📈 Weekly Competitor Intelligence Report - {datetime.now().strftime('%Y-%m-%d')}"
    html_content = create_weekly_report_html(changes, highlights, new_articles, top_investors)
    plain_content = create_weekly_report_plain(changes, highlights, new_articles, top_investors)
    
    msg = create_email_message(subject, html_content, plain_content)
    return send_email(msg, debug=debug)

def send_news_alert_email(
    new_articles: List[Dict[str, Any]],
    debug: bool = False
) -> Tuple[bool, str]:
    """Send a breaking news alert email with the provided articles."""
    subject = f"🚨 BREAKING NEWS ALERT - {len(new_articles)} New Articles - {datetime.now().strftime('%Y-%m-%d')}"
    html_content = create_news_alert_html(new_articles)
    plain_content = create_news_alert_plain(new_articles)
    
    msg = create_email_message(subject, html_content, plain_content)
    return send_email(msg, debug=debug)
