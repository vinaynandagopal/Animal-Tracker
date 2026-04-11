import time, os, cv2
import mysql.connector
from dotenv import load_dotenv
load_dotenv()
from detector import detect_frame
from gps_sim import get_location_ip
from notifier import notify

CONF = float(os.getenv("CONF_THRESHOLD", 0.65))
COOLDOWN = int(os.getenv("COOLDOWN_SECONDS", 300))

ANIMAL_KEYWORDS = {"dog","cat","bird","cow","sheep","horse","elephant","bear","zebra","giraffe","person"}

DB_HOST = os.getenv("DB_HOST", "127.0.0.1")
DB_USER = os.getenv("DB_USER", "root")
DB_PASS = os.getenv("DB_PASS", "") 
DB_NAME = os.getenv("DB_NAME", "animal_tracker_db")

def log_to_db(name, conf_pct, lat, lon, src, timestamp):
    try:
        conn = mysql.connector.connect(host=DB_HOST, user=DB_USER, password=DB_PASS, database=DB_NAME)
        cursor = conn.cursor()
        cursor.execute(
            "INSERT INTO detection_logs (animal_name, confidence, latitude, longitude, source, detected_at) VALUES (%s, %s, %s, %s, %s, %s)",
            (name, conf_pct, lat, lon, src, timestamp)
        )
        conn.commit()
        cursor.close()
        conn.close()
    except Exception as e:
        print("DB Log Error:", e)

def is_wildlife_detection(det):
    name = det.get("name","").lower()
    return any(k in name for k in ANIMAL_KEYWORDS)

def main():
    cap = cv2.VideoCapture(1, cv2.CAP_DSHOW)
    if not cap.isOpened():
        print("Error: webcam not found.")
        return
    last_notified = {}

    while True:
        ret, frame = cap.read()
        if not ret:
            break

        dets = detect_frame(frame)
        
        # Define filtered detections to draw and log based on CONF threshold and keyword target
        filtered_dets = [d for d in dets if d["conf"] >= CONF and is_wildlife_detection(d)]

        for d in filtered_dets:
            x1,y1,x2,y2 = map(int, d['xyxy'])
            label = f"{d['name']} {d['conf']:.2f}"
            cv2.rectangle(frame, (x1,y1),(x2,y2),(0,255,0),2)
            cv2.putText(frame, label, (x1, max(10,y1-5)), cv2.FONT_HERSHEY_SIMPLEX, 0.5, (0,255,0), 1)

        cv2.imshow("Animal Tracker", frame)

        for d in filtered_dets:

            name = d["name"]
            conf_pct = d["conf"] * 100
            now = time.time()
            if now - last_notified.get(name, 0) < COOLDOWN:
                continue

            lat, lon, src = get_location_ip()
            timestamp = time.strftime("%Y-%m-%d %H:%M:%S", time.localtime(now))
            log_msg = f"[{timestamp}] Detected {name} ({conf_pct:.1f}% confidence) at {lat},{lon} source={src}"
            with open("detections.log", "a", encoding="utf-8") as f:
                f.write(log_msg + "\n")
            log_to_db(name, conf_pct, lat, lon, src, timestamp)
            notify(log_msg)
            last_notified[name] = now

        if cv2.waitKey(1) & 0xFF == ord('q'):
            break

    cap.release()
    cv2.destroyAllWindows()

if __name__ == "__main__":
    main()



