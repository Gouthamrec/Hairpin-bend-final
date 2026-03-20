from pathlib import Path
import socket
import time

from flask import Flask, Response, jsonify, request, send_file
from flask_cors import CORS

app = Flask(__name__)
CORS(app)
BASE_DIR = Path(__file__).resolve().parent

# store data
traffic_data = {}
ultrasonic_data = {}
latest_frame = None
latest_frame_id = 0

OBSTACLE_NEAR_CM = 30
OBSTACLE_WARNING_CM = 60


def get_local_ip():

    probe = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)

    try:
        probe.connect(("8.8.8.8", 80))
        return probe.getsockname()[0]
    except OSError:
        return "127.0.0.1"
    finally:
        probe.close()


@app.route('/', methods=['GET'])
@app.route('/map', methods=['GET'])
def frontend():

    return send_file(BASE_DIR / 'map.html')


# CAMERA DATA
@app.route('/update', methods=['POST'])
def update():

    global traffic_data

    traffic_data = request.get_json()

    print("\n===== CAMERA AI DATA RECEIVED =====")
    print(traffic_data)
    print("===================================\n")

    return jsonify({"status": "camera ok"})


@app.route('/frame', methods=['POST'])
def frame():

    global latest_frame, latest_frame_id

    frame_bytes = request.get_data()

    if not frame_bytes:
        return jsonify({"status": "empty frame"}), 400

    latest_frame = frame_bytes
    latest_frame_id += 1

    return jsonify({"status": "frame ok"})


# ESP32 ULTRASONIC DATA
@app.route('/ultrasonic', methods=['POST'])
def ultrasonic():

    global ultrasonic_data

    data = request.get_json()

    distance = float(data.get("distance", 0))

    ultrasonic_data = {
        "distance": distance,
        "warning": distance <= OBSTACLE_WARNING_CM,
        "near": distance <= OBSTACLE_NEAR_CM
    }

    print("\n===== ESP32 DATA RECEIVED =====")
    print("Distance:", distance, "cm")
    print("Warning:", ultrasonic_data["warning"])
    print("Near:", ultrasonic_data["near"])
    print("================================\n")

    # UPDATE: Send the AI traffic_data back to the ESP32!
    return jsonify({
        "status": "received",
        "ai_data": traffic_data
    })


# FRONTEND DATA
@app.route('/traffic', methods=['GET'])
def traffic():

    return jsonify({
        "camera": traffic_data,
        "ultrasonic": ultrasonic_data
    })


def generate_video_feed():

    last_sent_frame_id = -1

    while True:

        if latest_frame is None:
            time.sleep(0.1)
            continue

        if latest_frame_id == last_sent_frame_id:
            time.sleep(0.03)
            continue

        last_sent_frame_id = latest_frame_id

        yield (
            b'--frame\r\n'
            b'Content-Type: image/jpeg\r\n\r\n' +
            latest_frame +
            b'\r\n'
        )


@app.route('/video_feed', methods=['GET'])
def video_feed():

    return Response(
        generate_video_feed(),
        mimetype='multipart/x-mixed-replace; boundary=frame'
    )


# SERVER START
if __name__ == "__main__":

    local_ip = get_local_ip()

    print("\n======================================")
    print(" Flask Server Running ")
    print("======================================")
    print("Server Address:")
    print("http://127.0.0.1:5000")
    print(f"http://{local_ip}:5000")
    print("")
    print("ESP32 Endpoint:")
    print("http://127.0.0.1:5000/ultrasonic")
    print(f"http://{local_ip}:5000/ultrasonic")
    print("")
    print("Camera Endpoint:")
    print("http://127.0.0.1:5000/update")
    print(f"http://{local_ip}:5000/update")
    print("")
    print("Frame Endpoint:")
    print("http://127.0.0.1:5000/frame")
    print(f"http://{local_ip}:5000/frame")
    print("")
    print("Frontend Data:")
    print("http://127.0.0.1:5000/traffic")
    print(f"http://{local_ip}:5000/traffic")
    print("")
    print("Map UI:")
    print("http://127.0.0.1:5000/")
    print(f"http://{local_ip}:5000/")
    print("======================================\n")

    app.run(host="0.0.0.0", port=5000)