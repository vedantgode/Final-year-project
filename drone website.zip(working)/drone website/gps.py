import time
from flask import Flask, jsonify, send_from_directory
from flask_cors import CORS
from pymavlink import mavutil
from threading import Thread

# ---------------------- GLOBAL GPS STORAGE ----------------------
gps_data = {
    "lat": 0,
    "lon": 0,
    "alt": 0,
    "speed": 0,
    "battery": 52
}

# ---------------------- MAVLINK CONNECTION ----------------------
connection = mavutil.mavlink_connection('COM8', baud=115200)

def read_gps():
    global gps_data
    while True:
        msg = connection.recv_match(type='GPS_RAW_INT', blocking=True)
        if msg:
            gps_data["lat"] = msg.lat / 1e7
            gps_data["lon"] = msg.lon / 1e7
            gps_data["alt"] = msg.alt / 1000.0
            gps_data["speed"] = msg.vel / 100.0
        time.sleep(1)

# Start GPS thread
Thread(target=read_gps, daemon=True).start()

# ---------------------- FLASK APP ----------------------
app = Flask(__name__, static_folder="")
CORS(app)   # Fix CORS so HTML can call /gps

# ---------------------------------------------------------
# Route to load your HTML page
# ---------------------------------------------------------
@app.route("/")
def home():
    return send_from_directory("", "index.html")

# ---------------------------------------------------------
# Serve static files (CSS, JS, images)
# ---------------------------------------------------------
@app.route("/<path:filename>")
def base(filename):
    return send_from_directory("", filename)

# ---------------------------------------------------------
# Route for live GPS API
# ---------------------------------------------------------
@app.route("/gps")
def get_gps():
    return jsonify(gps_data)

# ---------------------------------------------------------
# Run server
# ---------------------------------------------------------
app.run(host="0.0.0.0", port=5000)
