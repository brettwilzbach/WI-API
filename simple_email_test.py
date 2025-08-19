import smtplib
import traceback
from email.mime.multipart import MIMEMultipart
from email.mime.text import MIMEText
from datetime import datetime

def send_test_email():
    # Email configuration
    smtp_server = "smtp.office365.com"
    smtp_port = 587
    sender_email = "bwilzbach@cannaellc.com"
    password = "Welcome5!"
    recipient = "bwilzbach@cannaellc.com"
    
    try:
        print(f"Sending test email from {sender_email} to {recipient}")
        
        # Create message
        msg = MIMEMultipart()
        msg['From'] = sender_email
        msg['To'] = recipient
        msg['Subject'] = "Simple Test Email - Competitor Intelligence"
        
        # Create both plain text and HTML versions
        text = f"""
        SIMPLE TEST EMAIL
        
        This is a test email sent at {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}
        
        If you received this email, the email functionality is working correctly.
        """
        
        html = f"""
        <html>
        <head>
            <style>
                body {{ font-family: Arial, sans-serif; }}
                .header {{ background-color: #003366; color: white; padding: 10px; }}
                .content {{ padding: 15px; }}
            </style>
        </head>
        <body>
            <div class="header">
                <h1>SIMPLE TEST EMAIL</h1>
            </div>
            <div class="content">
                <p>This is a test email sent at {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}</p>
                <p><strong>If you received this email, the email functionality is working correctly.</strong></p>
            </div>
        </body>
        </html>
        """
        
        # Attach parts
        part1 = MIMEText(text, 'plain')
        part2 = MIMEText(html, 'html')
        msg.attach(part1)
        msg.attach(part2)
        
        # Connect and send
        print("Connecting to SMTP server...")
        with smtplib.SMTP(smtp_server, smtp_port) as server:
            server.set_debuglevel(1)  # Enable debugging
            print("Starting TLS...")
            server.starttls()
            print(f"Logging in as {sender_email}...")
            server.login(sender_email, password)
            print("Sending email...")
            server.send_message(msg)
            print("✅ Email sent successfully!")
            
    except Exception as e:
        print(f"❌ Error: {e}")
        traceback.print_exc()

if __name__ == "__main__":
    print("Starting simple email test...")
    send_test_email()
    print("Test complete.")
