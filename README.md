# Smart Hairpin Bend Traffic Monitoring & Collision Warning System

## Abstract

Road accidents frequently occur in blind curves, hairpin bends, and low-visibility road sections where drivers cannot see oncoming vehicles in time. Traditional traffic monitoring systems rely heavily on human observation or expensive infrastructure, which makes them difficult to deploy in remote or hilly regions. To address this problem, this project proposes an AI-based Smart Hairpin Bend Traffic Monitoring and Collision Warning System using IoT and Computer Vision.

The system integrates two sensing modules: an ESP32-CAM based vision system and an ultrasonic distance sensing unit. The ESP32 camera captures live video of the road and streams it to a computer where a YOLOv8 deep learning model performs real-time vehicle detection and classification. Vehicles are categorized into different classes such as heavy vehicles (buses and trucks), four-wheelers (cars), and two-wheelers (motorcycles and bicycles). At the same time, a separate ESP32 microcontroller connected to an ultrasonic sensor measures the distance of approaching vehicles from a predefined location placed approximately 10 meters before the camera.

Both the vision-based detection data and the ultrasonic sensor readings are transmitted to a Flask-based backend server, which combines the data and converts it into structured JSON format. This information is then sent to a web-based frontend application developed using Leaflet.js and OpenStreetMap, where the traffic conditions are visualized in real time on a map interface. Different vehicle categories are represented using color-coded indicators, while ultrasonic distance alerts are used to warn about potential collision risks.

The proposed system provides a low-cost, real-time traffic awareness and accident prevention solution for hazardous road segments such as hairpin bends, mountain roads, and blind curves. By combining IoT sensing, artificial intelligence, and geospatial visualization, the system enables drivers and authorities to monitor traffic conditions and receive early warnings of approaching vehicles, thereby improving road safety and reducing accident risks.

## Project Structure

- **`backend.py`**: A Flask server acting as the central hub. It receives collision warnings from the ultrasonic sensor, object detection data from the AI vision system, and live camera frames. It presents this data to the frontend.
- **`map.html`**: A responsive web frontend built with Leaflet.js that visualizes the hairpin bend on a map, showing live vehicle markers, counts, distance obstacle warnings, and a stream of the AI-processed live camera.
- **`yolov8n.pt`**: Pre-trained YOLOv8 Nano model for fast, real-time vehicle classification.
- **`ultrasonic/`**: Contains the Arduino/ESP code for taking distance measurements and uploading JSON POST requests to the Flask server.
- **`webcam/`**: Contains the ESP32-CAM code to stream raw video frames to the processing unit over the network.

## Next Development Steps
1. **AI Processing Node**: Develop the Python script that ingests the ESP32-CAM stream, processes it with YOLOv8 (`yolov8n.pt`), and sends structured data (vehicle categories and counts) plus annotated frames to `backend.py`.
2. **System Testing**: Validate connection endpoints and ensure the frontend accurately portrays the mock/live data visually.
