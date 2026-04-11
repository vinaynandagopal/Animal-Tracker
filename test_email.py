import time
from notifier import notify
from dotenv import load_dotenv
import os

load_dotenv()

print("====================================")
print("SMTP Email & Database Mock Testing Tool")
print("====================================")
print(f"EMAIL_ADDRESS check: {'Present' if os.getenv('EMAIL_ADDRESS') else 'Missing'}")
print(f"EMAIL_PASSWORD check: {'Present' if os.getenv('EMAIL_PASSWORD') else 'Missing'}")
print("====================================\n")

print("Simulating a wildlife camera detection...")
log_msg = f"[{time.strftime('%Y-%m-%d %H:%M:%S')}] Detected mock_elephant (99.9% confidence) at 13.08,80.27 source=mock"

notify(log_msg)

print("Done! If you configured your .env with an App Password correctly, your phone should have received an email!")
