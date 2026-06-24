import os
import smtplib
from email.mime.text import MIMEText
from email.mime.image import MIMEImage
from email.mime.multipart import MIMEMultipart
from datetime import datetime
from typing import Optional

RECEIVER_EMAIL = "adarshpendyala15@gmail.com"

def send_accident_alert(image_path: str, location: str = "CCTV Camera 1", subject: Optional[str] = None) -> bool:
    sender_email = "pendyalaadarsh05@gmail.com"
    password = "uxjeyyruqautiewp"
    smtp_server = "smtp.gmail.com"
    smtp_port = 587

    print(f"DEBUG: Using email: {sender_email}")
    
    if not sender_email or not password:
        print("send_accident_alert: sender credentials not set.")
        return False

    if subject is None:
        subject = f"ACCIDENT ALERT! - {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}"

    msg = MIMEMultipart()
    msg['Subject'] = subject
    msg['From'] = sender_email
    msg['To'] = RECEIVER_EMAIL

    body = f"Accident detected at {location} at {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}"
    msg.attach(MIMEText(body))

    try:
        with open(image_path, 'rb') as f:
            img = MIMEImage(f.read())
            img.add_header('Content-Disposition', 'attachment', filename=os.path.basename(image_path))
            msg.attach(img)
    except Exception as e:
        print(f"send_accident_alert: failed to attach image {image_path}: {e}")
        return False

    try:
        print(f"Connecting to {smtp_server}:{smtp_port}...")
        server = smtplib.SMTP(smtp_server, smtp_port, timeout=20)
        server.ehlo()
        if smtp_port == 587:
            server.starttls()
            server.ehlo()
        print("Logging in...")
        server.login(sender_email, password)
        print("Sending email...")
        server.send_message(msg)
        server.quit()
        print(f"✅ Email sent successfully to {RECEIVER_EMAIL}")
        return True
    except Exception as e:
        print(f"❌ Error sending email: {e}")
        return False
