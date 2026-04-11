from flask import Flask, render_template, jsonify, request, redirect, url_for, session, flash
import os
import subprocess
import mysql.connector
from werkzeug.security import check_password_hash
from functools import wraps
from dotenv import load_dotenv

load_dotenv()

app = Flask(__name__)
app.secret_key = os.getenv("SECRET_KEY", "super_secret_local_key")
LOG_FILE = "detections.log"

DB_HOST = os.getenv("DB_HOST", "127.0.0.1")
DB_USER = os.getenv("DB_USER", "root")
DB_PASS = os.getenv("DB_PASS", "") 
DB_NAME = "animal_tracker_db"

def get_db():
    return mysql.connector.connect(host=DB_HOST, user=DB_USER, password=DB_PASS, database=DB_NAME)

def login_required(f):
    @wraps(f)
    def decorated_function(*args, **kwargs):
        if 'user_id' not in session:
            return redirect(url_for('login'))
        return f(*args, **kwargs)
    return decorated_function

def role_required(roles):
    def decorator(f):
        @wraps(f)
        def decorated_function(*args, **kwargs):
            if 'role' not in session or session['role'] not in roles:
                return jsonify({"status": "error", "message": "Access Denied via Authorization Matrix"}), 403
            return f(*args, **kwargs)
        return decorated_function
    return decorator


@app.route("/login", methods=["GET", "POST"])
def login():
    if request.method == "POST":
        username = request.form.get("username")
        password = request.form.get("password")
        
        try:
            conn = get_db()
            cursor = conn.cursor(dictionary=True)
            cursor.execute("SELECT * FROM users WHERE username = %s", (username,))
            user = cursor.fetchone()
            cursor.close()
            conn.close()
            
            if user and check_password_hash(user['password_hash'], password):
                session['user_id'] = user['id']
                session['username'] = user['username']
                session['role'] = user['role']
                return redirect(url_for('index'))
            else:
                flash("Invalid username or password.")
        except Exception as e:
            flash(f"Database error: Make sure you ran python init_db.py! {e}")
            
    return render_template("login.html")

@app.route("/logout")
def logout():
    session.clear()
    return redirect(url_for('login'))


@app.route("/")
@login_required
def index():
    return render_template("index.html", role=session.get('role'), username=session.get('username'))

@app.route("/logs")
@login_required
@role_required(["System Administrator", "Forest Department Officer", "Wildlife Researcher"])
def get_logs():
    if not os.path.exists(LOG_FILE):
        return jsonify({"logs": []})
    try:
        with open(LOG_FILE, "r", encoding="utf-8") as f:
            lines = f.readlines()
        return jsonify({"logs": lines[-100:]})  # return the last 100 lines
    except Exception as e:
        return jsonify({"logs": [f"Error reading logs: {e}"]})

@app.route("/past_logs")
@login_required
@role_required(["System Administrator", "Forest Department Officer", "Wildlife Researcher"])
def past_logs():
    try:
        conn = get_db()
        cursor = conn.cursor(dictionary=True)
        cursor.execute("SELECT * FROM detection_logs ORDER BY detected_at DESC")
        logs = cursor.fetchall()
        cursor.close()
        conn.close()
    except Exception as e:
        flash(f"Error fetching past logs: {e}")
        logs = []
    return render_template("past_logs.html", logs=logs, role=session.get('role'), username=session.get('username'))

tracker_process = None

@app.route("/api/start", methods=["POST"])
@login_required
@role_required(["System Administrator"])
def start_tracker():
    global tracker_process
    if tracker_process is not None and tracker_process.poll() is None:
        return jsonify({"status": "already_running"}), 400
    try:
        tracker_process = subprocess.Popen([r".venv\Scripts\python.exe", "main.py"], cwd=os.getcwd())
        return jsonify({"status": "started"}), 200
    except Exception as e:
        return jsonify({"status": "error", "message": str(e)}), 500

@app.route("/api/stop", methods=["POST"])
@login_required
@role_required(["System Administrator"])
def stop_tracker():
    global tracker_process
    if tracker_process is None or tracker_process.poll() is not None:
        return jsonify({"status": "not_running"}), 400
    try:
        tracker_process.terminate()
        tracker_process.wait(timeout=5)
        tracker_process = None
        return jsonify({"status": "stopped"}), 200
    except Exception as e:
        try:
            tracker_process.kill()
            tracker_process = None
            return jsonify({"status": "killed"}), 200
        except Exception as kill_e:
            return jsonify({"status": "error", "message": str(kill_e)}), 500

@app.route("/api/clear_logs", methods=["POST"])
@login_required
@role_required(["System Administrator"])
def clear_logs():
    try:
        open(LOG_FILE, 'w', encoding='utf-8').close()
        return jsonify({"status": "cleared"}), 200
    except Exception as e:
        return jsonify({"status": "error", "message": str(e)}), 500

@app.route("/api/status", methods=["GET"])
@login_required
def check_status():
    global tracker_process
    is_running = tracker_process is not None and tracker_process.poll() is None
    return jsonify({"running": is_running})

if __name__ == "__main__":
    if not os.path.exists(LOG_FILE):
        open(LOG_FILE, 'a').close()
    app.run(port=5050, host='127.0.0.1')
