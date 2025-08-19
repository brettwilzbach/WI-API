import os
import sys
import traceback
from datetime import datetime
import smtplib
from email.mime.multipart import MIMEMultipart
from email.mime.text import MIMEText

# Add the current directory to the path
sys.path.append(os.path.dirname(os.path.abspath(__file__)))

# Email configuration - direct from environment variables
SMTP_SERVER = os.getenv("SMTP_SERVER", "smtp.office365.com")
SMTP_PORT = int(os.getenv("SMTP_PORT", "587"))
SENDER_EMAIL = "bwilzbach@cannaellc.com"  # Hardcoded for testing
SENDER_PASSWORD = "Welcome5!"  # Hardcoded for testing
RECIPIENT_EMAIL = "bwilzbach@cannaellc.com"  # Hardcoded for testing

def send_simple_test_email():
    """Send a very simple test email without using the main script functions."""
    try:
        print(f"Sending simple test email from {SENDER_EMAIL} to {RECIPIENT_EMAIL}")
        print(f"Using SMTP server: {SMTP_SERVER}:{SMTP_PORT}")
        
        # Create message
        msg = MIMEMultipart()
        msg['From'] = SENDER_EMAIL
        msg['To'] = RECIPIENT_EMAIL
        msg['Subject'] = "Test Email - Competitor Intelligence System"
        
        # Simple body
        body = f"""
        This is a test email from the Competitor Intelligence System.
        Generated at: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}
        
        If you received this email, the email functionality is working correctly.
        """
        
        msg.attach(MIMEText(body, 'plain'))
        
        # Connect to server
        print("Connecting to SMTP server...")
        server = smtplib.SMTP(SMTP_SERVER, SMTP_PORT)
        server.set_debuglevel(1)  # Enable debug output
        
        print("Starting TLS...")
        server.starttls()
        
        print("Logging in...")
        server.login(SENDER_EMAIL, SENDER_PASSWORD)
        
        print("Sending email...")
        text = msg.as_string()
        server.sendmail(SENDER_EMAIL, RECIPIENT_EMAIL, text)
        
        print("Quitting server...")
        server.quit()
        
        print("✅ Test email sent successfully!")
        return True
        
    except Exception as e:
        print(f"❌ Error sending test email: {e}")
        print("Detailed traceback:")
        traceback.print_exc()
        return False

if __name__ == "__main__":
    print("Starting email test...")
    success = send_simple_test_email()
    print(f"Email test {'succeeded' if success else 'failed'}")
