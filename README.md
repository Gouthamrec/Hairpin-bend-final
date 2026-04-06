# Smart Traffic & Obstacle Monitoring System (Hairpin Bend)

This project is a real-time smart traffic monitoring and obstacle detection system, specifically designed for challenging road conditions like hairpin bends. It combines AI-based vehicle detection with ultrasonic proximity sensors to provide a comprehensive safety and monitoring solution.

## 🚀 Key Features

*   **Real-time Vehicle Detection:** Uses YOLOv8 to detect and categorize vehicles (Bikes, Cars, Heavy Vehicles).
*   **Live AI Video Stream:** Provides a live annotated video feed with detection overlays.
*   **Obstacle Proximity Alerts:** Integrated ESP32 with ultrasonic sensors detects obstacles and provides distance-based warnings (Warning/Near).
*   **Interactive Map Interface:** A Leaflet-based dashboard displaying real-time traffic volume, obstacle locations, and user position via GPS.
*   **Bi-directional Communication:** Backend syncs AI detection data back to the ESP32 for local signaling/alerts.

## 🏗️ System Architecture

1.  **Backend (`backend.py`):** Flask-based server that acts as the hub for data collection from the AI Processor and ESP32. It serves the Map UI and provides data/video endpoints.
2.  **AI Processor (`ai_processor.py`):** Python script that processes video (Webcam or ESP32-CAM stream) using YOLOv8, categories vehicles, and pushes data/frames to the backend.
3.  **ESP32 (Hardware):** Captures ultrasonic sensor data and sends it to the backend. Receives traffic density feedback from the server.
4.  **Frontend (`map.html`):** Real-time dashboard using Leaflet.js for mapping and dynamic UI updates.

## 🛠️ Tech Stack

*   **Backend:** Python, Flask, Flask-CORS
*   **Computer Vision:** YOLOv8 (Ultralytics), OpenCV
*   **Frontend:** HTML5, CSS3, JavaScript, Leaflet.js
*   **Hardware:** ESP32, Ultrasonic Sensor (e.g., HC-SR04)

## 📥 Installation & Setup

### 1. Prerequisites
*   Python 3.8+
*   Install dependencies:
    ```bash
    pip install flask flask-cors opencv-python requests ultralytics
    ```

### 2. Run the Backend
```bash
python backend.py
```
The server will start on `http://127.0.0.1:5000`.

### 3. Run the AI Processor
Ensure the YOLOv8 weights (`yolov8n.pt`) are in the root directory.
```bash
python ai_processor.py
```
*Note: Adjust `VIDEO_SOURCE` in `ai_processor.py` (0 for local webcam, or a URL for ESP32-CAM).*

### 4. ESP32 Setup
*   Configure your ESP32 to `POST` JSON data to the `/ultrasonic` endpoint: `http://<YOUR_IP>:5000/ultrasonic`.
*   Example payload: `{"distance": 45.5}`.

### 5. Access the Dashboard
Open your browser and navigate to `http://127.0.0.1:5000/` or `http://127.0.0.1:5000/map`.

## 🌐 API Overview

*   `POST /update`: Receives traffic count JSON from AI Processor.
*   `POST /frame`: Receives binary image frames for the live feed.
*   `POST /ultrasonic`: Receives distance data from ESP32; returns traffic density data.
*   `GET /traffic`: Returns the combined system state (camera + ultrasonic).
*   `GET /video_feed`: Streams the live annotated video feed.

---
*Developed for Smart Navigation and Traffic Management.*
