import os
import sys
import smtplib
from email.mime.multipart import MIMEMultipart
from email.mime.text import MIMEText
from datetime import datetime

# Email configuration
SMTP_SERVER = "smtp.office365.com"
SMTP_PORT = 587
SENDER_EMAIL = "bwilzbach@cannaellc.com"
SENDER_PASSWORD = "Welcome5!"
RECIPIENT_EMAIL = "bwilzbach@cannaellc.com"

def test_email_connection():
    """Test basic email connectivity and authentication"""
    print(f"Testing email connection to {SMTP_SERVER}:{SMTP_PORT}")
    try:
        # Connect to server
        server = smtplib.SMTP(SMTP_SERVER, SMTP_PORT)
        server.set_debuglevel(1)  # Enable debugging
        
        # Start TLS encryption
        print("Starting TLS...")
        server.starttls()
        
        # Login
        print(f"Logging in as {SENDER_EMAIL}...")
        server.login(SENDER_EMAIL, SENDER_PASSWORD)
        print("✅ Login successful!")
        
        # Close connection
        server.quit()
        print("✅ Email connection test successful!")
        return True
    
    except Exception as e:
        print(f"❌ Email connection test failed: {e}")
        import traceback
        traceback.print_exc()
        return False

def send_basic_test_email():
    """Send a very basic test email"""
    if not test_email_connection():
        print("❌ Skipping email send because connection test failed")
        return False
    
    try:
        print(f"Sending basic test email from {SENDER_EMAIL} to {RECIPIENT_EMAIL}")
        
        # Create message
        msg = MIMEMultipart()
        msg['From'] = SENDER_EMAIL
        msg['To'] = RECIPIENT_EMAIL
        msg['Subject'] = "Basic Test Email - Competitor Intelligence"
        
        # Simple body
        body = f"""
        BASIC TEST EMAIL
        
        This is a test email sent at {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}
        
        If you received this email, the email functionality is working correctly.
        """
        
        msg.attach(MIMEText(body, 'plain'))
        
        # Connect to server
        with smtplib.SMTP(SMTP_SERVER, SMTP_PORT) as server:
            server.starttls()
            server.login(SENDER_EMAIL, SENDER_PASSWORD)
            text = msg.as_string()
            server.sendmail(SENDER_EMAIL, RECIPIENT_EMAIL, text)
        
        print("✅ Basic test email sent successfully!")
        return True
        
    except Exception as e:
        print(f"❌ Error sending basic test email: {e}")
        import traceback
        traceback.print_exc()
        return False

if __name__ == "__main__":
    print("Starting email tests...")
    send_basic_test_email()
    print("Email tests complete")
