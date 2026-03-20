const urlParams = new URLSearchParams(window.location.search);
const dynamicUrl = urlParams.get('backend') || localStorage.getItem('backendUrl') || 'http://127.0.0.1:5000';
if (urlParams.has('backend')) {
    localStorage.setItem('backendUrl', dynamicUrl);
}

const backendBaseUrl = dynamicUrl.replace(/\/$/, '');

// DOM Elements
const elements = {
    heavyCount: document.getElementById('count-heavy'),
    carCount: document.getElementById('count-car'),
    bikeCount: document.getElementById('count-bike'),
    heavyBar: document.getElementById('bar-heavy'),
    carBar: document.getElementById('bar-car'),
    bikeBar: document.getElementById('bar-bike'),
    connIndicator: document.getElementById('conn-indicator'),
    connStatus: document.getElementById('conn-status'),
    heavyAlert: document.getElementById('heavy-alert'),
    alertBg: document.getElementById('alert-bg'),
    videoFeed: document.getElementById('videoFeed'),
    videoStatus: document.getElementById('videoStatus')
};

// --- MAP SETUP ---
var camLat = 13.009280751078123;
var camLng = 80.00390052795412;

var map = L.map('map', { zoomControl: false }).setView([camLat, camLng], 14);

L.tileLayer('https://{s}.basemaps.cartocdn.com/dark_all/{z}/{x}/{y}{r}.png', {
    maxZoom: 20,
    attribution: '&copy; OpenStreetMap'
}).addTo(map);

// Markers and Layers
var cameraIcon = L.divIcon({
    html: '<div style="background: white; border: 2px solid #3b82f6; border-radius: 50%; width: 14px; height: 14px; box-shadow: 0 0 10px #3b82f6;"></div>',
    className: '',
    iconSize: [14, 14],
    iconAnchor: [7, 7]
});
var camMarker = L.marker([camLat, camLng], { icon: cameraIcon }).addTo(map);

var vehicleIcon = L.icon({
    iconUrl: 'https://cdn-icons-png.flaticon.com/512/61/61168.png',
    iconSize: [30, 30],
    iconAnchor: [15, 30]
});
var userMarker = L.marker([camLat, camLng], { icon: vehicleIcon }).addTo(map);
var currentLocation = [camLat, camLng];

var trafficLayer = L.layerGroup().addTo(map);
var obstacleLayer = L.layerGroup().addTo(map);

// GPS Tracking
if (navigator.geolocation) {
    navigator.geolocation.watchPosition(
        function(pos) {
            var lat = pos.coords.latitude;
            var lng = pos.coords.longitude;
            currentLocation = [lat, lng];
            userMarker.setLatLng(currentLocation);
            map.setView(currentLocation, 17);
        },
        function(e) { console.warn("GPS Tracking Warning:", e); },
        { enableHighAccuracy: true }
    );
}

// --- VIDEO FEED SETUP ---
elements.videoFeed.src = backendBaseUrl + "/video_feed";
elements.videoFeed.addEventListener("load", function() {
    elements.videoStatus.textContent = "Live feed connected";
});
elements.videoFeed.addEventListener("error", function() {
    elements.videoStatus.textContent = "Waiting for AI frame upload...";
});

// --- DATA FETCHING & UI UPDATING ---
async function fetchData() {
    try {
        const response = await fetch(`${backendBaseUrl}/traffic`, {
            headers: {
                'bypass-tunnel-reminder': 'true',
                'ngrok-skip-browser-warning': 'true'
            }
        });
        const data = await response.json();
        
        elements.connIndicator.style.backgroundColor = "var(--bike-color)";
        elements.connStatus.textContent = "SYSTEM ONLINE";
        
        updateSystem(data);
    } catch (error) {
        elements.connIndicator.style.backgroundColor = "var(--heavy-color)";
        elements.connStatus.textContent = "BACKEND DISCONNECTED";
    }
}

function updateSystem(data) {
    trafficLayer.clearLayers();
    obstacleLayer.clearLayers();

    var camera = data.camera;
    var ultrasonic = data.ultrasonic;

    // Traffic Parsing
    if (camera) {
        var lat = camera.lat || camLat;
        var lng = camera.lng || camLng;

        var heavy = camera.heavy || 0;
        var car = camera.car || 0;
        var bike = camera.bike || 0;

        if (camera.lat && camera.lng) {
            camMarker.setLatLng([lat, lng]);
        }

        // Data Cards
        elements.heavyCount.textContent = heavy;
        elements.carCount.textContent = car;
        elements.bikeCount.textContent = bike;

        // Progress bars (max assumed around 20 for full width)
        elements.heavyBar.style.width = Math.min(heavy * 5, 100) + '%';
        elements.carBar.style.width = Math.min(car * 5, 100) + '%';
        elements.bikeBar.style.width = Math.min(bike * 5, 100) + '%';

        // Draw circles on map for traffic volumes
        for(let i=0; i<heavy; i++) {
            L.circleMarker([lat + (Math.random()-0.5)*0.0005, lng + (Math.random()-0.5)*0.0005], {
                radius: 10, color: "var(--heavy-color)", fillColor: "var(--heavy-color)", fillOpacity: 0.8
            }).addTo(trafficLayer);
        }
        for(let i=0; i<car; i++) {
            L.circleMarker([lat + (Math.random()-0.5)*0.0004, lng + (Math.random()-0.5)*0.0004], {
                radius: 8, color: "var(--car-color)", fillColor: "var(--car-color)", fillOpacity: 0.8
            }).addTo(trafficLayer);
        }
        for(let i=0; i<bike; i++) {
            L.circleMarker([lat + (Math.random()-0.5)*0.0003, lng + (Math.random()-0.5)*0.0003], {
                radius: 6, color: "var(--bike-color)", fillColor: "var(--bike-color)", fillOpacity: 0.8
            }).addTo(trafficLayer);
        }
    } else {
        elements.heavyCount.textContent = "0";
        elements.carCount.textContent = "0";
        elements.bikeCount.textContent = "0";
        elements.heavyBar.style.width = "0%";
        elements.carBar.style.width = "0%";
        elements.bikeBar.style.width = "0%";
    }

    // Ultrasonic Alerts
    if (ultrasonic) {
        if (ultrasonic.near || ultrasonic.warning) {
            elements.heavyAlert.style.display = 'block';
            elements.alertBg.classList.add('alert-active');
            
            if (ultrasonic.near) {
                elements.heavyAlert.textContent = `⚠️ OBSTACLE VERY NEAR: ${ultrasonic.distance} cm ⚠️`;
                elements.heavyAlert.style.background = 'var(--heavy-color)';
                
                L.circle(currentLocation, {
                    radius: 12, color: "var(--heavy-color)", fillColor: "var(--heavy-color)", fillOpacity: 0.5
                }).addTo(obstacleLayer);
            } else {
                elements.heavyAlert.textContent = `⚠️ OBSTACLE WARNING: ${ultrasonic.distance} cm ⚠️`;
                elements.heavyAlert.style.background = 'var(--car-color)';
                
                L.circle(currentLocation, {
                    radius: 10, color: "var(--car-color)", fillColor: "var(--car-color)", fillOpacity: 0.4
                }).addTo(obstacleLayer);
            }
        } else {
            elements.heavyAlert.style.display = 'none';
            elements.alertBg.classList.remove('alert-active');
        }
    } else {
        elements.heavyAlert.style.display = 'none';
        elements.alertBg.classList.remove('alert-active');
    }
}

// Start tracking loop
setInterval(fetchData, 1000);
fetchData();
