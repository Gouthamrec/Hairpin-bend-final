import cv2
import requests
import time
from ultralytics import YOLO

# configuration
BACKEND_URL = "http://127.0.0.1:5000"
UPDATE_ENDPOINT = f"{BACKEND_URL}/update"
FRAME_ENDPOINT = f"{BACKEND_URL}/frame"

# For testing with local webcam, use 0
# For ESP32-CAM, use the stream URL e.g., "http://192.168.1.100:81/stream"
VIDEO_SOURCE = 0 
CAMERA_LAT = 13.009280751078123
CAMERA_LNG = 80.00390052795412

# load model
print("Loading YOLOv8 model...")
model = YOLO("yolov8n.pt")
print("Model loaded.")

# mapping COCO classes to project categories
# COCO: 1=bicycle, 2=car, 3=motorcycle, 5=bus, 7=truck
def categorize_vehicle(class_id):
    if class_id in [5, 7]:
        return "heavy"
    elif class_id == 2:
        return "car"
    elif class_id in [1, 3]:
        return "bike"
    return None

cap = cv2.VideoCapture(VIDEO_SOURCE)

print("Starting AI video processing...")

while cap.isOpened():
    ret, frame = cap.read()
    if not ret:
        print("Failed to grab frame. Retrying...")
        time.sleep(1)
        continue

    # inference
    results = model(frame, stream=True, verbose=False)
    
    counts = {"heavy": 0, "car": 0, "bike": 0}
    
    for r in results:
        boxes = r.boxes
        for box in boxes:
            cls_id = int(box.cls[0])
            category = categorize_vehicle(cls_id)
            if category:
                counts[category] += 1
                
        # the model automatically annotates if ploted
        annotated_frame = r.plot()
    
    # payload for the map
    traffic_data = {
        "lat": CAMERA_LAT,
        "lng": CAMERA_LNG,
        "heavy": counts["heavy"],
        "car": counts["car"],
        "bike": counts["bike"]
    }
    
    # send data
    try:
        requests.post(UPDATE_ENDPOINT, json=traffic_data, timeout=1)
    except Exception as e:
        print(f"Warning: Could not send traffic data to backend ({e})")

    # encode and send frame
    success, buffer = cv2.imencode('.jpg', annotated_frame, [int(cv2.IMWRITE_JPEG_QUALITY), 80])
    if success:
        frame_bytes = buffer.tobytes()
        try:
            requests.post(FRAME_ENDPOINT, data=frame_bytes, headers={'Content-Type': 'application/octet-stream'}, timeout=1)
        except Exception as e:
            print(f"Warning: Could not send frame to backend ({e})")

    
    # display locally for debugging
    cv2.imshow("AI Vision Stream", annotated_frame)
    if cv2.waitKey(1) & 0xFF == ord('q'):
        break

cap.release()
cv2.destroyAllWindows()
