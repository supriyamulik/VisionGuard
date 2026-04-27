import cv2

print("Scanning for available cameras...")
print("=" * 50)

for i in range(10):
    cap = cv2.VideoCapture(i)
    if cap.isOpened():
        width = int(cap.get(cv2.CAP_PROP_FRAME_WIDTH))
        height = int(cap.get(cv2.CAP_PROP_FRAME_HEIGHT))
        print(f"Camera {i}: FOUND ({width}x{height})")
        cap.release()
    else:
        pass

print("=" * 50)
print("Use the camera index number in detect.py")
