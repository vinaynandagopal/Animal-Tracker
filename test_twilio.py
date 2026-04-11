import time
from notifier import notify
from dotenv import load_dotenv
import os

load_dotenv()

print("====================================")
print("Twilio & Database Mock Testing Tool")
print("====================================")
print(f"TWILIO_SID check: {'Present' if os.getenv('TWILIO_SID') else 'Missing'}")
print(f"TWILIO_TOKEN check: {'Present' if os.getenv('TWILIO_TOKEN') else 'Missing'}")
print(f"TWILIO_NUMBER check: {'Present' if os.getenv('TWILIO_NUMBER') else 'Missing'}")
print("====================================\n")

print("Simulating a wildlife camera detection...")
log_msg = f"[{time.strftime('%Y-%m-%d %H:%M:%S')}] Detected mock_elephant (99.9% confidence) at 13.08,80.27 source=mock"

notify(log_msg)

print("Done! If you configured your .env correctly, your physical phone should be vibrating!")
