/*
  dashboard.js - Frontend JavaScript for the Network Monitor
  
  This file is responsible for:
  1. Fetching data from our Flask REST API (/api/status and /api/logs)
  2. Updating the HTML table dynamically without reloading the page
  3. Showing/hiding the alert banner when devices go down
  4. Auto-refreshing every 10 seconds
  
  Key concept: fetch() is like asking a waiter for food.
  You ask (send request), wait a moment, then get your food (response).
  In JS this is "asynchronous" - the page doesn't freeze while waiting.
*/


// ----------------------------------------------------------------
// FUNCTION 1: Fetch device status from our API and update the table
// ----------------------------------------------------------------
async function fetchStatus() {
    // "async" means this function can "await" (wait) for things without freezing
    try {
        // Call our Flask API endpoint - GET /api/status
        const response = await fetch("/api/status");
        
        // Convert the response from raw text to a JavaScript object
        const devices = await response.json();
        
        // Now update the HTML table with the fresh data
        renderDeviceTable(devices);
        
        // Update the summary stat cards at the top
        updateStats(devices);
        
        // Check for alerts (devices that just went down)
        checkAlerts(devices);
        
        // Update the "last updated" timestamp in the header
        const now = new Date().toLocaleTimeString();
        document.getElementById("last-updated").textContent = "Updated: " + now;
        
    } catch (error) {
        // If the fetch fails (server down?), show an error in the header
        console.error("Failed to fetch status:", error);
        document.getElementById("last-updated").textContent = "Connection error";
    }
}


// ----------------------------------------------------------------
// FUNCTION 2: Render the device table rows from data
// ----------------------------------------------------------------
function renderDeviceTable(devices) {
    // Get the <tbody> element where we put our table rows
    const tbody = document.getElementById("device-tbody");
    
    // If no devices returned, show a message
    if (!devices || devices.length === 0) {
        tbody.innerHTML = '<tr><td colspan="5" class="loading-row">No devices configured.</td></tr>';
        return;
    }
    
    // Build all the table rows as HTML string
    let html = "";
    
    for (const device of devices) {
        // Choose badge class based on UP or DOWN status
        const badgeClass = device.status === "UP" ? "badge-up" : "badge-down";
        const statusText = device.status === "UP" ? "UP" : "DOWN";
        
        // Format latency: show in ms with color coding, or "Timeout" if unreachable
        let latencyHtml;
        if (device.latency_ms !== null && device.latency_ms !== undefined) {
            // Color the latency: green < 50ms, yellow < 150ms, red = slow
            let latencyClass = "latency-fast";
            if (device.latency_ms > 150) latencyClass = "latency-slow";
            else if (device.latency_ms > 50)  latencyClass = "latency-medium";
            
            latencyHtml = `<span class="${latencyClass}">${device.latency_ms} ms</span>`;
        } else {
            latencyHtml = '<span class="latency-none">Timeout</span>';
        }
        
        // Build one table row
        html += `
            <tr>
                <td>
                    <div class="device-name">${escapeHtml(device.name)}</div>
                </td>
                <td class="device-ip">${escapeHtml(device.ip)}</td>
                <td><span class="badge ${badgeClass}">${statusText}</span></td>
                <td>${latencyHtml}</td>
                <td class="timestamp">${escapeHtml(device.timestamp || "-")}</td>
            </tr>
        `;
    }
    
    // Replace the table content with our new rows
    tbody.innerHTML = html;
}


// ----------------------------------------------------------------
// FUNCTION 3: Update the summary stat cards
// ----------------------------------------------------------------
function updateStats(devices) {
    const total = devices.length;
    const upCount   = devices.filter(d => d.status === "UP").length;
    const downCount = devices.filter(d => d.status === "DOWN").length;
    
    // Calculate average latency across only devices that are UP
    const latencies = devices
        .filter(d => d.latency_ms !== null && d.latency_ms !== undefined)
        .map(d => d.latency_ms);
    
    let avgLatency = "-";
    if (latencies.length > 0) {
        const sum = latencies.reduce((a, b) => a + b, 0);
        avgLatency = (sum / latencies.length).toFixed(1) + " ms";
    }
    
    // Update the HTML elements with new values
    document.getElementById("stat-total").textContent   = total;
    document.getElementById("stat-up").textContent      = upCount;
    document.getElementById("stat-down").textContent    = downCount;
    document.getElementById("stat-latency").textContent = avgLatency;
}


// ----------------------------------------------------------------
// FUNCTION 4: Show alert banner if any device has alert=true
// ----------------------------------------------------------------
function checkAlerts(devices) {
    const alertBanner  = document.getElementById("alert-banner");
    const alertMessage = document.getElementById("alert-message");
    
    // Find all devices that just triggered an alert
    const alertDevices = devices.filter(d => d.alert === true);
    
    if (alertDevices.length > 0) {
        // Build alert message text
        const names = alertDevices.map(d => d.name).join(", ");
        alertMessage.textContent = `ALERT: Device(s) unreachable — ${names}`;
        
        // Show the banner by removing the "hidden" CSS class
        alertBanner.classList.remove("hidden");
        
        // Auto-hide the alert after 15 seconds
        setTimeout(() => alertBanner.classList.add("hidden"), 15000);
    }
}


// ----------------------------------------------------------------
// FUNCTION 5: Fetch and render the activity log
// ----------------------------------------------------------------
async function fetchLogs() {
    try {
        const response = await fetch("/api/logs");
        const logs = await response.json();
        renderLogs(logs);
    } catch (error) {
        console.error("Failed to fetch logs:", error);
    }
}

function renderLogs(logs) {
    const container = document.getElementById("log-container");
    
    if (!logs || logs.length === 0) {
        container.innerHTML = '<p class="loading-row">No logs yet. Wait for first scan.</p>';
        return;
    }
    
    // Show newest entries first (reverse the array)
    const recent = [...logs].reverse().slice(0, 20);
    
    let html = "";
    for (const entry of recent) {
        const statusClass = entry.status === "UP" ? "badge-up" : "badge-down";
        const alertNote   = entry.alert === "YES" ? '<span class="log-alert">&#9888; ALERT</span>' : "";
        
        html += `
            <div class="log-entry">
                <span class="log-time">${escapeHtml(entry.timestamp || "")}</span>
                <span class="log-name">${escapeHtml(entry.name || "")}</span>
                <span class="log-ip">${escapeHtml(entry.ip || "")}</span>
                <span class="badge ${statusClass}">${escapeHtml(entry.status || "")}</span>
                ${alertNote}
            </div>
        `;
    }
    
    container.innerHTML = html;
}


// ----------------------------------------------------------------
// HELPER: Prevent XSS - always escape user-like data before inserting HTML
// (This is a basic security practice - never trust raw data)
// ----------------------------------------------------------------
function escapeHtml(str) {
    if (typeof str !== "string") return String(str ?? "");
    return str
        .replace(/&/g, "&amp;")
        .replace(/</g, "&lt;")
        .replace(/>/g, "&gt;")
        .replace(/"/g, "&quot;");
}


// ----------------------------------------------------------------
// AUTO-REFRESH: fetch both status and logs every 10 seconds
// ----------------------------------------------------------------
function startAutoRefresh() {
    // Fetch immediately when page loads
    fetchStatus();
    fetchLogs();
    
    // Then repeat every 10,000 ms = 10 seconds
    setInterval(() => {
        fetchStatus();
        fetchLogs();
    }, 10000);
}

// Start everything when the page finishes loading
window.addEventListener("DOMContentLoaded", startAutoRefresh);
