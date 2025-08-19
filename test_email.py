import smtplib
from email.mime.multipart import MIMEMultipart
from email.mime.text import MIMEText
from datetime import datetime

# Email configuration
SMTP_SERVER = "smtp.office365.com"
SMTP_PORT = 587
SENDER_EMAIL = "bwilzbach@cannaellc.com"
SENDER_PASSWORD = "Welcome5!"
RECIPIENT_EMAILS = ["bwilzbach@cannaellc.com"]

def test_email_connection():
    """Test email connection and sending."""
    print("=== Testing Email Configuration ===")
    print(f"SMTP Server: {SMTP_SERVER}:{SMTP_PORT}")
    print(f"Sender: {SENDER_EMAIL}")
    print(f"Recipients: {RECIPIENT_EMAILS}")
    print()
    
    try:
        print("Step 1: Connecting to SMTP server...")
        server = smtplib.SMTP(SMTP_SERVER, SMTP_PORT)
        print("✅ Connected to SMTP server")
        
        print("Step 2: Starting TLS encryption...")
        server.starttls()
        print("✅ TLS encryption started")
        
        print("Step 3: Attempting login...")
        server.login(SENDER_EMAIL, SENDER_PASSWORD)
        print("✅ Login successful!")
        
        print("Step 4: Creating test email...")
        msg = MIMEMultipart()
        msg['From'] = SENDER_EMAIL
        msg['To'] = ", ".join(RECIPIENT_EMAILS)
        msg['Subject'] = f"🧪 EMAIL TEST - Competitor Intelligence System - {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}"
        
        body = f"""
        This is a test email from your Competitor Intelligence System.
        
        If you're reading this, the email system is working correctly!
        
        System Details:
        - SMTP Server: {SMTP_SERVER}:{SMTP_PORT}
        - Sender: {SENDER_EMAIL}
        - Test Time: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}
        
        Next steps:
        1. Confirm you received this email
        2. Start the full monitoring system with: python CompetitorFundInvestors.py --schedule
        
        Best regards,
        Your Automated Intelligence System
        """
        
        msg.attach(MIMEText(body, 'plain'))
        
        print("Step 5: Sending test email...")
        text = msg.as_string()
        server.sendmail(SENDER_EMAIL, RECIPIENT_EMAILS, text)
        print("✅ Email sent successfully!")
        
        server.quit()
        print("✅ Connection closed")
        
        print(f"\n🎉 SUCCESS! Test email sent to {len(RECIPIENT_EMAILS)} recipients.")
        print("Check your inbox (and spam folder) for the test email.")
        
    except smtplib.SMTPAuthenticationError as e:
        print(f"❌ Authentication Error: {e}")
        print("Possible issues:")
        print("- Incorrect username/password")
        print("- Account requires app-specific password")
        print("- Multi-factor authentication enabled")
        print("- Account locked or disabled")
        
    except smtplib.SMTPRecipientsRefused as e:
        print(f"❌ Recipients Refused: {e}")
        print("Possible issues:")
        print("- Invalid recipient email addresses")
        print("- Recipient mailbox full")
        
    except smtplib.SMTPServerDisconnected as e:
        print(f"❌ Server Disconnected: {e}")
        print("Possible issues:")
        print("- Network connectivity problems")
        print("- SMTP server temporarily unavailable")
        
    except smtplib.SMTPConnectError as e:
        print(f"❌ Connection Error: {e}")
        print("Possible issues:")
        print("- Wrong SMTP server or port")
        print("- Firewall blocking connection")
        print("- Corporate network restrictions")
        
    except Exception as e:
        print(f"❌ Unexpected Error: {e}")
        print("This might be a corporate email policy issue.")
        
if __name__ == "__main__":
    test_email_connection()
