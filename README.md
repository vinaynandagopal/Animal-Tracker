# Animal Tracker 🐾

A dynamic Python and Flask-based web application designed to automatically detect animals using computer vision, log their geographical locations, and send real-time alerts. This system is designed to be easily deployable on portable hardware like a Raspberry Pi.

## Features
- **Computer Vision:** Uses YOLOv8 artificial intelligence to recognize specific animals in real-time camera feeds.
- **Web Dashboard:** A dark-themed, modern web interface built with Flask, HTML, CSS, and JS to view recent detections and historical logs.
- **Geotagging:** Attaches GPS coordinates to every animal detection (with simulation support via `gps_sim.py`).
- **Real-Time Alerts:** Sends instant SMS notifications (via Twilio) and Email alerts when an animal is detected.
- **Database Logging:** Stores all sightings safely in a local SQLite database for future review.

## Project Structure
- `app.py`: The main Flask web server for the dashboard interface.
- `main.py`: The background tracker that coordinates the camera, detector, and notifications.
- `detector.py`: Handles the YOLOv8 image processing and inference.
- `notifier.py`: Manages Twilio SMS and SMTP Email alerts.
- `init_db.py` / `update_db.py`: Scripts to initialize and manage the SQLite database schema.
- `gps_sim.py`: Simulates GPS locations for detections when actual portable GPS hardware isn't attached.
- `templates/` & `static/`: Contains the frontend HTML, CSS, and JavaScript for the web dashboard.

## Setup Instructions

### 1. Prerequisites
Make sure you have Python 3.8+ installed on your system.

### 2. Install Dependencies
Install all required Python packages using pip:
```bash
pip install -r requirements.txt
```

### 3. Model Download
By default, the tracker uses the YOLOv8 Nano model (`yolov8n.pt`) for faster performance on portable hardware, or the Medium model (`yolov8m.pt`) for higher accuracy. Ensure you have the `.pt` weights file in the main directory.

### 4. Environment Variables
Create a file named `.env` in the main folder to securely store your API keys and passwords. **Never upload this file to GitHub!**

Your `.env` should look like this:
```txt
# Twilio Setup for SMS
TWILIO_ACCOUNT_SID=your_account_sid
TWILIO_AUTH_TOKEN=your_auth_token
TWILIO_PHONE_NUMBER=+1234567890
TARGET_PHONE_NUMBER=+0987654321

# Email Setup
SENDER_EMAIL=your_email@gmail.com
EMAIL_PASSWORD=your_app_password
RECEIVER_EMAIL=target_email@gmail.com
```

### 5. Running the Application
You can start the full system by executing the included batch script (on Windows):
```bash
setup_and_run.bat
```
Alternatively, you can run the web server and the tracker manually in two separate terminal windows:
```bash
python app.py
python main.py
```

### 6. Accessing the Dashboard
Once `app.py` is running, open your web browser and navigate to:
`http://localhost:5000`

---
*Note: The `.env`, `.venv` directories, Python cache files, and `.pt` model weights are strictly ignored in `.gitignore` to maintain security and keep repository sizes small.*
