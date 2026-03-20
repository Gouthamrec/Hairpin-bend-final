# import cv2
# from ultralytics import YOLO

# # Load YOLO model
# model = YOLO("yolov8n.pt")

# # Open video
# cap = cv2.VideoCapture("http://10.15.190.228",cv2.CAP_FFMPEG)

# light = ["car", "motorcycle", "bicycle"]
# heavy = ["bus", "truck"]

# while True:

#     ret, frame = cap.read()

#     if not ret:
#         break

#     height, width, _ = frame.shape

#     # Counters
#     left_light = 0
#     left_heavy = 0
#     right_light = 0
#     right_heavy = 0

#     results = model(frame)

#     for r in results:

#         boxes = r.boxes

#         for box in boxes:

#             cls = int(box.cls)
#             label = model.names[cls]

#             x1, y1, x2, y2 = map(int, box.xyxy[0])

#             center_x = (x1 + x2) // 2

#             # Direction detection
#             if center_x < width // 2:
#                 direction = "LEFT SIDE"
#             else:
#                 direction = "RIGHT SIDE"

#             # Vehicle classification
#             if label in heavy:
#                 vehicle_type = "HEAVY"
#                 color = (0, 0, 255)

#                 if direction == "LEFT SIDE":
#                     left_heavy += 1
#                 else:
#                     right_heavy += 1

#             elif label in light:
#                 vehicle_type = "LIGHT"
#                 color = (0, 255, 0)

#                 if direction == "LEFT SIDE":
#                     left_light += 1
#                 else:
#                     right_light += 1

#             else:
#                 continue

#             text = f"{label} | {vehicle_type} | {direction}"

#             cv2.rectangle(frame, (x1, y1), (x2, y2), color, 2)

#             cv2.putText(frame, text,
#                         (x1, y1 - 10),
#                         cv2.FONT_HERSHEY_SIMPLEX,
#                         0.6, color, 2)

#     # Print neat traffic summary
#     print("\n===== HAIRPIN BEND TRAFFIC STATUS =====")
#     print(f"LEFT SIDE  : {left_light} Light | {left_heavy} Heavy")
#     print(f"RIGHT SIDE : {right_light} Light | {right_heavy} Heavy")
#     print("=======================================\n")

#     cv2.imshow("Hairpin Bend Vehicle Detection", frame)

#     if cv2.waitKey(1) == 27:
#         break

# cap.release()
# cv2.destroyAllWindows()


import cv2
import requests
from ultralytics import YOLO

model = YOLO("yolov8n.pt")

cap = cv2.VideoCapture("http://10.15.190.228", cv2.CAP_FFMPEG)

while True:

    ret, frame = cap.read()

    if not ret:
        break

    heavy = 0
    car = 0
    bike = 0

    results = model(frame)

    for r in results:

        boxes = r.boxes

        for box in boxes:

            cls = int(box.cls)
            label = model.names[cls]

            x1,y1,x2,y2 = map(int,box.xyxy[0])

            if label in ["bus","truck"]:
                heavy += 1
                color = (0,0,255)

            elif label in ["car"]:
                car += 1
                color = (0,255,255)

            elif label in ["motorcycle","bicycle"]:
                bike += 1
                color = (0,255,0)

            else:
                continue

            cv2.rectangle(frame,(x1,y1),(x2,y2),color,2)

            cv2.putText(frame,label,(x1,y1-10),
                        cv2.FONT_HERSHEY_SIMPLEX,
                        0.6,color,2)

    data = {

    "lat": 12.908337474549658,
    "lng": 80.15191680447298,
    "heavy": heavy,
    "car": car,
    "bike": bike

}
    try:
        requests.post("http://127.0.0.1:5000/update", json=data)
    except:
        pass

    cv2.imshow("Vehicle Detection",frame)

    if cv2.waitKey(1)==27:
        break

cap.release()
cv2.destroyAllWindows()