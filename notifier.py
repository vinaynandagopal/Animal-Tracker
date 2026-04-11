# notifier.py
import os
import smtplib
from email.message import EmailMessage
import mysql.connector
from dotenv import load_dotenv

load_dotenv()

SMTP_SERVER = os.getenv("SMTP_SERVER", "smtp.gmail.com")
SMTP_PORT = int(os.getenv("SMTP_PORT", "465"))
EMAIL_ADDRESS = os.getenv("EMAIL_ADDRESS", "")
EMAIL_PASSWORD = os.getenv("EMAIL_PASSWORD", "")

DB_HOST = os.getenv("DB_HOST", "127.0.0.1")
DB_USER = os.getenv("DB_USER", "root")
DB_PASS = os.getenv("DB_PASS", "") 
DB_NAME = os.getenv("DB_NAME", "animal_tracker_db")

def get_alert_recipients():
    """Fetch email addresses of all users allowed to receive alerts."""
    try:
        conn = mysql.connector.connect(host=DB_HOST, user=DB_USER, password=DB_PASS, database=DB_NAME)
        cursor = conn.cursor(dictionary=True)
        # Roles that receive alerts based on matrix
        allowed_roles = ("System Administrator", "Forest Department Officer", "Farmer / Local Community")
        placeholders = ', '.join(['%s'] * len(allowed_roles))
        query = f"SELECT username, email FROM users WHERE role IN ({placeholders}) AND email IS NOT NULL AND email != ''"
        
        cursor.execute(query, allowed_roles)
        recipients = cursor.fetchall()
        cursor.close()
        conn.close()
        return recipients
    except Exception as e:
        print(f"[notifier] DB Error fetching recipients: {e}")
        return []

def send_email_alert(body: str, to_email: str) -> bool:
    if not (EMAIL_ADDRESS and EMAIL_PASSWORD and to_email):
        print(f"[notifier] Missing Sender Email credentials or Recipient Email. Skipping email to {to_email}.")
        return False

    try:
        msg = EmailMessage()
        msg.set_content(body)
        msg['Subject'] = '🐘 Wildlife Tracker Alert'
        msg['From'] = f"Wildlife Tracker <{EMAIL_ADDRESS}>"
        msg['To'] = to_email

        # Connect to Gmail SMTP (SSL)
        with smtplib.SMTP_SSL(SMTP_SERVER, SMTP_PORT) as server:
            server.login(EMAIL_ADDRESS, EMAIL_PASSWORD)
            server.send_message(msg)

        print(f"[notifier] Email Alert dispatched beautifully to {to_email}!")
        return True
    except Exception as e:
        print(f"[notifier] Email send failed for {to_email}:", e)
        return False

def notify(body: str):
    """
    Query database for authorized alert recipients and send Email alerts dynamically.
    """
    print(f"\n[ALERT INBOUND] Routing msg: {body}")
    recipients = get_alert_recipients()
    
    if not recipients:
        print("[NOTIFICATION] No valid email addresses found in DB for authorized roles.")
        return

    for recipient in recipients:
        email = recipient['email']
        username = recipient['username']
        print(f"[NOTIFICATION] Attempting to email {username} at {email}...")
        send_email_alert(body, email)
    print("\n")
