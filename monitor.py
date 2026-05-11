"""
monitor.py - The actual networking engine
This is where all the real work happens: pinging devices, measuring latency,
saving logs, and tracking status changes (UP → DOWN alerts).

In networking, "ping" uses ICMP protocol to check if a host is reachable.
We use Python's subprocess module to run the system's ping command.
"""

import subprocess   # lets us run system commands like ping
import platform     # tells us if we're on Windows or Linux/Mac
import csv          # for saving logs to a spreadsheet-like file
import os           # for checking if a file exists
from datetime import datetime  # for timestamps

# ----------------------------------------------------------------
# CONFIGURATION - Edit this list to monitor your own devices/IPs
# ----------------------------------------------------------------
DEVICES = [
    {"ip": "8.8.8.8",       "name": "Google DNS"},
    {"ip": "1.1.1.1",       "name": "Cloudflare DNS"},
    {"ip": "8.8.4.4",       "name": "Google DNS 2"},
    {"ip": "192.168.1.1",   "name": "Local Router"},
    {"ip": "10.0.0.1",      "name": "Alt Gateway"},
]

# Path where we save the log file
LOG_FILE = "logs/network_log.csv"

# We keep track of the "last known status" for each IP
# This lets us detect when a device goes DOWN (and trigger an alert)
_previous_status = {}


# ----------------------------------------------------------------
# FUNCTION 1: Ping a single device
# ----------------------------------------------------------------
def ping_device(ip):
    """
    Sends one ping to the given IP address.
    Returns: (status, latency_ms)
      - status is "UP" or "DOWN"
      - latency_ms is the round-trip time in milliseconds, or None if unreachable

    How ping works:
      Your computer sends a tiny packet to the target IP.
      The target (if it's alive) sends it back.
      We measure how long that round trip takes = latency.
    """

    # The ping command is slightly different on Windows vs Mac/Linux
    # -n 1 (Windows) or -c 1 (Linux/Mac) means "send only 1 ping"
    # -w 1000 (Windows) or -W 1 (Linux) means "wait max 1 second"
    if platform.system().lower() == "windows":
        cmd = ["ping", "-n", "1", "-w", "1000", ip]
    else:
        cmd = ["ping", "-c", "1", "-W", "1", ip]

    try:
        # Run the ping command and capture the output
        result = subprocess.run(
            cmd,
            stdout=subprocess.PIPE,   # capture what the command prints
            stderr=subprocess.PIPE,   # capture any errors too
            timeout=3                 # if it takes more than 3 seconds, give up
        )

        # If ping exits with code 0, it means it succeeded
        if result.returncode == 0:
            # Try to extract the latency number from the ping output
            latency = parse_latency(result.stdout.decode())
            return "UP", latency
        else:
            return "DOWN", None

    except subprocess.TimeoutExpired:
        # Ping took too long - device is unreachable
        return "DOWN", None
    except Exception as e:
        # Something went wrong (bad IP format, etc.)
        print(f"Error pinging {ip}: {e}")
        return "DOWN", None


# ----------------------------------------------------------------
# FUNCTION 2: Extract latency from ping output text
# ----------------------------------------------------------------
def parse_latency(output):
    """
    Ping prints something like:
      "64 bytes from 8.8.8.8: icmp_seq=1 ttl=118 time=12.3 ms"
    We want to extract that "12.3" number.

    This is basic text parsing - a very common task in automation scripts.
    """
    try:
        # Look for "time=" in the output and grab the number after it
        if "time=" in output:
            # Split on "time=" → take the part after it → split on " " → first chunk
            time_part = output.split("time=")[1].split(" ")[0]
            # Remove "ms" if it's attached (on some systems)
            time_part = time_part.replace("ms", "").strip()
            return round(float(time_part), 2)
    except Exception:
        pass  # If parsing fails, just return None - not a crisis
    return None


# ----------------------------------------------------------------
# FUNCTION 3: Check ALL devices and log the results
# ----------------------------------------------------------------
def get_all_device_status():
    """
    Loops through every device in our DEVICES list,
    pings each one, and returns a list of results.
    Also triggers alerts if something went DOWN.
    Also saves every result to the log file.
    """
    results = []

    for device in DEVICES:
        ip = device["ip"]
        name = device["name"]

        # Ping the device
        status, latency = ping_device(ip)

        # Build a result dictionary for this device
        result = {
            "ip": ip,
            "name": name,
            "status": status,
            "latency_ms": latency,
            "timestamp": datetime.now().strftime("%Y-%m-%d %H:%M:%S")
        }

        # Check if this device JUST went down (alert!)
        # _previous_status[ip] holds the last status we saw
        prev = _previous_status.get(ip)
        if prev == "UP" and status == "DOWN":
            result["alert"] = True   # frontend will show a red alert
            print(f"[ALERT] {name} ({ip}) just went UNREACHABLE!")
        else:
            result["alert"] = False

        # Remember this status for next time
        _previous_status[ip] = status

        results.append(result)

        # Save this to our log file
        save_log(result)

    return results


# ----------------------------------------------------------------
# FUNCTION 4: Save one result to our CSV log file
# ----------------------------------------------------------------
def save_log(result):
    """
    Appends one row to our CSV log file.
    CSV = Comma Separated Values - opens in Excel, easy to share.

    Log columns: timestamp, name, ip, status, latency_ms, alert
    """
    # Make sure the logs/ folder exists
    os.makedirs("logs", exist_ok=True)

    # Check if file already exists so we know whether to write headers
    file_exists = os.path.isfile(LOG_FILE)

    # Open the file in "append" mode (adds to the end, doesn't overwrite)
    with open(LOG_FILE, "a", newline="") as f:
        writer = csv.DictWriter(f, fieldnames=["timestamp", "name", "ip", "status", "latency_ms", "alert"])

        # Write the column headers only on the first time we create the file
        if not file_exists:
            writer.writeheader()

        # Write this device's status as a new row
        writer.writerow({
            "timestamp": result["timestamp"],
            "name": result["name"],
            "ip": result["ip"],
            "status": result["status"],
            "latency_ms": result["latency_ms"] if result["latency_ms"] is not None else "N/A",
            "alert": "YES" if result["alert"] else "NO"
        })


# ----------------------------------------------------------------
# FUNCTION 5: Read recent logs to display in the dashboard
# ----------------------------------------------------------------
def get_logs(limit=50):
    """
    Reads the last `limit` rows from our CSV log file.
    Returns them as a list of dictionaries for the frontend to display.
    """
    if not os.path.isfile(LOG_FILE):
        return []  # No logs yet - that's fine

    logs = []
    with open(LOG_FILE, "r") as f:
        reader = csv.DictReader(f)
        for row in reader:
            logs.append(row)

    # Return only the most recent `limit` entries (newest last)
    return logs[-limit:]
