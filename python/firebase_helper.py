import firebase_admin
from firebase_admin import credentials, db
from datetime import datetime

FIREBASE_CRED = "D:/VisionGuard 2.0/python/serviceAccountKey.json"
FIREBASE_URL = "https://visionguard-13914-default-rtdb.firebaseio.com"

total_scanned = 0
total_violations = 0

def init_firebase():
    try:
        cred = credentials.Certificate(FIREBASE_CRED)
        firebase_admin.initialize_app(cred, {
            'databaseURL': FIREBASE_URL
        })
        print("Firebase connected")
        return True
    except Exception as e:
        print(f"Firebase error: {e}")
        return False

def log_event(result, violation_type, confidence):
    global total_scanned, total_violations
    try:
        total_scanned += 1
        if result == "FAIL":
            total_violations += 1

        passed = total_scanned - total_violations
        compliance = round((passed / total_scanned) * 100) if total_scanned > 0 else 100

        timestamp = datetime.now().strftime("%Y-%m-%d %H:%M:%S")

        db.reference("events").push({
            "result": result,
            "violation_type": violation_type,
            "confidence": round(float(confidence), 2),
            "timestamp": timestamp
        })

        db.reference("stats").set({
            "total_scanned": total_scanned,
            "total_violations": total_violations,
            "total_passed": passed,
            "compliance_rate": compliance,
            "gate_status": "OPEN" if result == "PASS" else "CLOSED",
            "last_updated": timestamp
        })

        print(f"Firebase logged — {result} | {violation_type} | Compliance: {compliance}%")

    except Exception as e:
        print(f"Firebase log error: {e}")
