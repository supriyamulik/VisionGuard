import cv2
import time
import os
from datetime import datetime
from inference_sdk import InferenceHTTPClient
import firebase_helper as firebase
import mqtt_helper as mqtt_h

# ── CONFIG ───────────────────────────────────────────────────
ROBOFLOW_API_KEY = "MtX3nSq0QqdqJc39gpy8"
ROBOFLOW_MODEL = "construction-site-safety/27"

SNAPSHOT_DIR = "D:/VisionGuard 2.0/snapshots"
GATE_COOLDOWN = 8
CONFIDENCE_THRESHOLD = 0.5
# ─────────────────────────────────────────────────────────────

os.makedirs(SNAPSHOT_DIR, exist_ok=True)

last_trigger = 0
detection_cooldown = 0

def init_roboflow():
    try:
        client = InferenceHTTPClient(
            api_url="https://detect.roboflow.com",
            api_key=ROBOFLOW_API_KEY
        )
        print("Roboflow API connected")
        return client
    except Exception as e:
        print(f"Roboflow error: {e}")
        return None

def analyze_prediction(predictions):
    if not predictions:
        return None, "No detection", 0.0

    classes = [p['class'].lower() for p in predictions]
    confidences = [p['confidence'] for p in predictions]
    avg_conf = sum(confidences) / len(confidences)

    helmet_classes = ['hardhat', 'helmet', 'hard hat', 'hard-hat']
    no_helmet_classes = ['no-hardhat', 'no hardhat', 'head', 'no-helmet']
    vest_classes = ['safety vest', 'safety-vest', 'vest']
    no_vest_classes = ['no-safety vest', 'no-vest', 'no vest']

    has_helmet = any(c in helmet_classes for c in classes)
    has_no_helmet = any(c in no_helmet_classes for c in classes)
    has_vest = any(c in vest_classes for c in classes)
    has_no_vest = any(c in no_vest_classes for c in classes)

    person_detected = len(classes) > 0

    if not person_detected:
        return None, "No person", 0.0

    if has_helmet and has_vest:
        return "PASS", "Full PPE detected", avg_conf
    elif has_helmet and not has_no_vest:
        return "PASS", "Helmet detected", avg_conf
    elif has_no_helmet and has_no_vest:
        return "FAIL", "No Helmet and No Vest", avg_conf
    elif has_no_helmet:
        return "FAIL", "No Helmet", avg_conf
    elif has_no_vest:
        return "FAIL", "No Safety Vest", avg_conf
    else:
        return None, "Uncertain", avg_conf

def save_snapshot(frame, result, violation_type):
    try:
        timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
        filename = f"{result}_{timestamp}.jpg"
        filepath = os.path.join(SNAPSHOT_DIR, filename)
        cv2.imwrite(filepath, frame)
        return filepath
    except:
        return None

def draw_overlay(frame, result, violation_type, 
                 confidence, total_scanned, total_violations):
    h, w = frame.shape[:2]

    cv2.rectangle(frame, (0, 0), (w, 65), (10, 10, 25), -1)

    color = (0, 255, 136) if result == "PASS" else \
            (0, 0, 255) if result == "FAIL" else (100, 100, 100)

    cv2.putText(frame, "VisionGuard",
                (10, 22), cv2.FONT_HERSHEY_SIMPLEX, 0.7, (0, 255, 136), 2)

    status_text = f"Status: {result or 'Scanning...'}"
    cv2.putText(frame, status_text,
                (10, 50), cv2.FONT_HERSHEY_SIMPLEX, 0.6, color, 2)

    cv2.putText(frame,
                f"Scanned: {total_scanned}  Violations: {total_violations}",
                (250, 22), cv2.FONT_HERSHEY_SIMPLEX, 0.55, (200, 200, 200), 1)

    if violation_type and violation_type not in ["No detection", "No person", "Uncertain"]:
        cv2.putText(frame, violation_type,
                    (250, 50), cv2.FONT_HERSHEY_SIMPLEX, 0.55, color, 1)

    if confidence > 0:
        cv2.putText(frame, f"Conf: {confidence:.0%}",
                    (w - 130, 22), cv2.FONT_HERSHEY_SIMPLEX, 0.55, (200, 200, 200), 1)

    return frame

def main():
    global last_trigger, detection_cooldown

    print("=" * 50)
    print("   VisionGuard — AI Safety System")
    print("=" * 50)

    firebase.init_firebase()
    mqtt_h.init_mqtt()
    rf_client = init_roboflow()

    if not rf_client:
        print("ERROR: Roboflow not connected. Check API key.")
        return

    cap = cv2.VideoCapture(1)
    if not cap.isOpened():
        print("ERROR: Cannot open webcam")
        return

    cap.set(cv2.CAP_PROP_FRAME_WIDTH, 640)
    cap.set(cv2.CAP_PROP_FRAME_HEIGHT, 480)

    print("Webcam ready")
    print("System live — Press Q to quit")
    print("=" * 50)

    frame_count = 0
    last_result = None
    last_violation = "Scanning..."
    last_confidence = 0.0

    while True:
        ret, frame = cap.read()
        if not ret:
            break

        frame_count += 1
        current_time = time.time()

        if frame_count % 5 == 0:
            try:
                temp_path = "D:/VisionGuard 2.0/temp_frame.jpg"
                cv2.imwrite(temp_path, frame)

                response = rf_client.infer(
                    temp_path,
                    model_id=ROBOFLOW_MODEL
                )

                predictions = response.get('predictions', [])
                result, violation_type, confidence = analyze_prediction(predictions)

                last_result = result
                last_violation = violation_type
                last_confidence = confidence

                time_since_last = current_time - last_trigger

                if (result in ["PASS", "FAIL"] and
                        time_since_last > GATE_COOLDOWN and
                        detection_cooldown == 0):

                    print(f"ACTION: {result} | {violation_type} | {confidence:.0%}")

                    mqtt_h.send_command(result)
                    save_snapshot(frame, result, violation_type)
                    firebase.log_event(result, violation_type, confidence)

                    last_trigger = current_time
                    detection_cooldown = 20

                for pred in predictions:
                    x = int(pred['x'] - pred['width'] / 2)
                    y = int(pred['y'] - pred['height'] / 2)
                    w = int(pred['width'])
                    h = int(pred['height'])
                    cls = pred['class']
                    conf = pred['confidence']

                    box_color = (0, 255, 136) if any(
                        c in cls.lower() for c in ['helmet', 'hardhat', 'vest']
                    ) else (0, 0, 255)

                    cv2.rectangle(frame, (x, y), (x + w, y + h), box_color, 2)
                    cv2.putText(frame, f"{cls} {conf:.0%}",
                                (x, y - 8), cv2.FONT_HERSHEY_SIMPLEX,
                                0.55, box_color, 2)

            except Exception as e:
                print(f"Detection error: {e}")

        if detection_cooldown > 0:
            detection_cooldown -= 1

        frame = draw_overlay(
            frame, last_result, last_violation,
            last_confidence, firebase.total_scanned,
            firebase.total_violations
        )

        cv2.imshow("VisionGuard — Live Detection", frame)

        if cv2.waitKey(1) & 0xFF == ord('q'):
            break

    cap.release()
    cv2.destroyAllWindows()
    mqtt_h.stop()
    print("VisionGuard stopped")

if __name__ == "__main__":
    main()