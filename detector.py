from ultralytics import YOLO
import torch

# ---------------- CONFIG ----------------
MODEL_PATH = "yolov8m.pt"   # upgraded to medium pretrained model for deep accuracy
CONF_DEFAULT = 0.65

_model = None


def load_model():
    global _model
    if _model is None:
        _model = YOLO(MODEL_PATH)
    return _model


def detect_frame(frame, conf_thresh: float = CONF_DEFAULT):
    """
    frame: OpenCV BGR image (numpy array)
    returns: list of detections
             [{ "class_id", "name", "conf", "xyxy" }]
    """
    model = load_model()

    results = model.predict(
        source=frame,
        conf=conf_thresh,
        verbose=False
    )

    detections = []
    r = results[0]

    if r.boxes is None:
        return detections

    for box in r.boxes:
        cls_id = int(box.cls[0])
        conf = float(box.conf[0])
        x1, y1, x2, y2 = map(int, box.xyxy[0])

        detections.append({
            "class_id": cls_id,
            "name": model.names[cls_id],
            "conf": conf,
            "xyxy": (x1, y1, x2, y2)
        })

    return detections
