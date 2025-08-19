import smtplib
from email.message import EmailMessage
import traceback
import sys

def send_direct_email():
    print("Starting direct email test...")
    
    # Email configuration
    smtp_server = "smtp.office365.com"
    smtp_port = 587
    sender = "bwilzbach@cannaellc.com"
    password = "Welcome5!"
    recipient = "bwilzbach@cannaellc.com"
    
    # Create message
    msg = EmailMessage()
    msg['Subject'] = 'Direct Email Test'
    msg['From'] = sender
    msg['To'] = recipient
    msg.set_content('This is a direct test email using Python\'s built-in email library.')
    
    try:
        # Connect to server with debug output
        print(f"Connecting to {smtp_server}:{smtp_port}...")
        server = smtplib.SMTP(smtp_server, smtp_port)
        server.set_debuglevel(1)  # Show all communication with the server
        
        # Start encryption
        print("Starting TLS...")
        server.starttls()
        
        # Login
        print(f"Logging in as {sender}...")
        server.login(sender, password)
        
        # Send email
        print("Sending email...")
        server.send_message(msg)
        
        # Close connection
        print("Closing connection...")
        server.quit()
        
        print("✅ Email sent successfully!")
        return True
        
    except Exception as e:
        print(f"❌ Error: {e}")
        traceback.print_exc()
        return False

if __name__ == "__main__":
    success = send_direct_email()
    sys.exit(0 if success else 1)
