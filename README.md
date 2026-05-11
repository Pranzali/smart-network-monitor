# Smart Network Monitor 🖧

A beginner-friendly Python + Flask web app that monitors network devices in real-time using ICMP ping checks. Built as a portfolio project for networking and automation roles (e.g. Cisco engineering trainee).

---

## What This Project Does

- Pings a list of IP addresses / devices every 10 seconds
- Shows each device's status: **UP** or **DOWN**
- Shows round-trip **latency in milliseconds**
- **Alerts** you when a device goes from UP → DOWN
- Saves every result to a **CSV log file**
- Exposes a **REST API** so the frontend can fetch live data
- Auto-refreshes the dashboard without you pressing F5

---

## Project Structure

```
smart-network-monitor/
│
├── app.py              # Flask web server — starts the app, defines routes
├── monitor.py          # Networking engine — does the pinging, saves logs
├── requirements.txt    # Python packages needed
├── README.md           # This file
│
├── templates/
│   └── index.html      # The dashboard webpage (HTML structure)
│
├── static/
│   ├── css/
│   │   └── style.css   # Styling — makes things look good
│   └── js/
│       └── dashboard.js # Frontend JavaScript — fetches API, updates table
│
└── logs/
    └── network_log.csv  # Created automatically — stores all ping results
```

---

## Why Each File Exists

| File | Purpose |
|------|---------|
| `app.py` | The "entry point" — runs Flask, defines what URLs do what |
| `monitor.py` | All the real networking logic lives here (ping, parse, log) |
| `index.html` | The visual dashboard the user sees in the browser |
| `style.css` | Makes the dashboard look professional (dark terminal theme) |
| `dashboard.js` | Fetches live data from the API and updates the table dynamically |
| `requirements.txt` | One-command install for all dependencies |
| `logs/` | Folder where CSV logs are automatically saved |

---

## Setup Instructions (Step by Step)

### Step 1: Make sure Python is installed
```bash
python --version
# Should show Python 3.8 or higher
```

### Step 2: Clone or download this project
```bash
git clone https://github.com/yourname/smart-network-monitor.git
cd smart-network-monitor
```

### Step 3: Create a virtual environment (optional but recommended)
```bash
# A virtual environment keeps this project's packages separate from others
python -m venv venv

# Activate it:
# On Mac/Linux:
source venv/bin/activate
# On Windows:
venv\Scripts\activate
```

### Step 4: Install dependencies
```bash
pip install -r requirements.txt
```

### Step 5: Configure your devices
Open `monitor.py` and edit the `DEVICES` list at the top:
```python
DEVICES = [
    {"ip": "8.8.8.8",     "name": "Google DNS"},
    {"ip": "1.1.1.1",     "name": "Cloudflare DNS"},
    {"ip": "192.168.1.1", "name": "My Router"},   # Change to your router's IP
]
```

### Step 6: Run the app
```bash
python app.py
```

### Step 7: Open the dashboard
Open your browser and go to:
```
http://localhost:5000
```

You should see the dashboard loading and pinging your devices!

---

## REST API Endpoints

| Method | URL | What it returns |
|--------|-----|-----------------|
| GET | `/` | The dashboard HTML page |
| GET | `/api/status` | JSON list of all devices with current status |
| GET | `/api/logs` | JSON list of last 50 log entries |

Example API response from `/api/status`:
```json
[
  {
    "ip": "8.8.8.8",
    "name": "Google DNS",
    "status": "UP",
    "latency_ms": 12.3,
    "timestamp": "2024-01-15 14:32:01",
    "alert": false
  }
]
```

---

## Technologies Used

| Technology | Why It's Used |
|-----------|---------------|
| Python 3 | Main programming language |
| Flask | Lightweight web framework for the backend server |
| ICMP Ping (subprocess) | Industry-standard way to check host reachability |
| CSV | Simple log storage — no database setup needed |
| HTML/CSS | Frontend structure and styling |
| JavaScript (fetch API) | Calls our REST endpoint to update the page live |

---

## How This Relates to Cisco & Networking Roles

| Project Feature | Real-World Equivalent |
|-----------------|----------------------|
| ICMP ping checks | Network reachability testing (used by NOC teams daily) |
| Latency monitoring | SLA compliance tracking, QoS baseline measurement |
| UP/DOWN status | Network Operations Center (NOC) dashboards |
| Alert on state change | Event-driven alerting (similar to Cisco DNA Center) |
| REST API | Cisco IOS-XE, RESTCONF, and Cisco DevNet all use REST APIs |
| Log to CSV | Audit trails, incident documentation |
| Python automation | Cisco's #1 recommended language for network automation |

---

## Optional Improvements (When You're Ready to Level Up)

These are NOT required — add them when you feel comfortable:

- [ ] **SQLite database** instead of CSV (more scalable, SQL practice)
- [ ] **SNMP polling** — read CPU/memory from real Cisco devices
- [ ] **Email alerts** with Python's `smtplib` module
- [ ] **Traceroute feature** — shows the network path to a device  
- [ ] **Historical latency chart** using Chart.js (pretty graphs!)
- [ ] **Add/remove devices** from the dashboard UI (no code editing needed)
- [ ] **Docker container** — learn containerization basics
- [ ] **Deploy to a Raspberry Pi** — run it 24/7 on your home network

---

## Resume Bullet Points

```
• Built a Python/Flask network monitoring dashboard that performs real-time ICMP
  ping checks on 5+ devices, displays latency metrics, and triggers alerts on
  state changes — simulating production NOC tooling.

• Designed and exposed a REST API endpoint consumed by a live-updating JavaScript
  frontend, demonstrating full-stack integration across Python backend and HTML/CSS/JS.

• Implemented automated CSV logging of all network events, enabling historical
  analysis of device uptime and latency trends.

• Applied Python's subprocess module for OS-level ping execution with cross-platform
  compatibility (Windows and Linux/macOS).
```

---

## Interview Talking Points

**"Why did you build this?"**
> "I was preparing for networking and automation roles and wanted a project that felt real, not just a tutorial. Network monitoring is something every NOC team does, so I built a simplified version to understand how tools like ping, latency measurement, and alerting actually work under the hood. It also gave me hands-on experience with Flask APIs and connecting a backend to a live frontend."

**"Walk me through the architecture."**
> "There are three layers. The backend is Flask in `app.py` which handles routes. The logic is in `monitor.py` which runs ping via Python's subprocess, parses the output, and saves logs to a CSV. The frontend is plain HTML/CSS with JavaScript that calls our `/api/status` endpoint every 10 seconds and updates the table without reloading the page."

**"How does the alerting work?"**
> "I track each device's previous status in a Python dictionary. When the current ping returns DOWN but the last known status was UP, I flag that as an alert. The frontend receives this flag in the JSON response and shows a red banner. It's a simple edge-detection pattern — same concept used in production monitoring systems."

---

## Author

Built for Cisco Engineering Trainee portfolio | Python + Networking + Automation
