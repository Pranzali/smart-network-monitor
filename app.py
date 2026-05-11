"""
app.py - The main brain of our Smart Network Monitor
This file starts the web server and connects everything together.

Think of it like a restaurant:
  - Flask is the building
  - Routes are the menu items
  - monitor.py is the kitchen doing the real work
  - templates/ are the plates (HTML pages we show the user)
"""

from flask import Flask, render_template, jsonify
from monitor import get_all_device_status, get_logs

# Create our Flask web app
# __name__ just tells Flask where to look for files
app = Flask(__name__)


# --- ROUTE 1: The main dashboard page ---
# When someone visits http://localhost:5000/ they see this
@app.route("/")
def index():
    # Render the HTML template (templates/index.html)
    return render_template("index.html")


# --- ROUTE 2: REST API endpoint - get current device status ---
# This is our ONE REST API endpoint
# It returns JSON data (like a mini database response)
# JavaScript on the frontend calls this every few seconds to refresh the dashboard
@app.route("/api/status")
def api_status():
    """
    Returns a JSON list of all devices and their ping status.
    Example response:
    [
      {"ip": "8.8.8.8", "name": "Google DNS", "status": "UP", "latency_ms": 12.3},
      {"ip": "192.168.1.1", "name": "Home Router", "status": "DOWN", "latency_ms": null}
    ]
    """
    devices = get_all_device_status()
    return jsonify(devices)


# --- ROUTE 3: Fetch recent logs ---
# Shows the last 50 log entries from our CSV file
@app.route("/api/logs")
def api_logs():
    logs = get_logs(limit=50)
    return jsonify(logs)


# --- Start the server ---
# debug=True means Flask will auto-reload when you save a file (super handy!)
# host="0.0.0.0" means anyone on your network can access it (not just you)
if __name__ == "__main__":
    print("Starting Smart Network Monitor...")
    print("Visit: http://localhost:5000")
    app.run(debug=True, host="0.0.0.0", port=5000)
