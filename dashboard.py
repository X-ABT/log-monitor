"""
Simple Web Dashboard - Shows alert status in a browser.
Displays current monitoring stats and recent alerts.
Run with: python dashboard.py
Then open http://localhost:8080
"""

import http.server
import json
import os

ALERT_STATE_FILE = "logs/alert_state.json"
ALERTS_LOG_FILE = "logs/alerts.log"

HTML_TEMPLATE = """<!DOCTYPE html>
<html lang="en">
<head>
    <meta charset="UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1.0">
    <title>Log Monitor Dashboard</title>
    <style>
        * { margin: 0; padding: 0; box-sizing: border-box; }
        body {
            font-family: 'Segoe UI', system-ui, -apple-system, sans-serif;
            background: #0f172a;
            color: #e2e8f0;
            min-height: 100vh;
            padding: 2rem;
        }
        .container { max-width: 800px; margin: 0 auto; }
        h1 {
            font-size: 1.8rem;
            margin-bottom: 0.5rem;
            color: #f8fafc;
        }
        .subtitle { color: #94a3b8; margin-bottom: 2rem; font-size: 0.9rem; }
        .card {
            background: #1e293b;
            border-radius: 12px;
            padding: 1.5rem;
            margin-bottom: 1rem;
            border: 1px solid #334155;
        }
        .card h2 {
            font-size: 1.1rem;
            margin-bottom: 1rem;
            color: #94a3b8;
            text-transform: uppercase;
            letter-spacing: 0.05em;
        }
        .stats {
            display: grid;
            grid-template-columns: repeat(auto-fit, minmax(150px, 1fr));
            gap: 1rem;
        }
        .stat {
            background: #0f172a;
            padding: 1rem;
            border-radius: 8px;
            text-align: center;
        }
        .stat-value {
            font-size: 2rem;
            font-weight: 700;
            color: #38bdf8;
        }
        .stat-value.danger { color: #ef4444; }
        .stat-label { font-size: 0.8rem; color: #64748b; margin-top: 0.25rem; }
        .alert-badge {
            display: inline-block;
            padding: 0.25rem 0.75rem;
            border-radius: 20px;
            font-size: 0.85rem;
            font-weight: 600;
        }
        .alert-active { background: #7f1d1d; color: #fca5a5; }
        .alert-clear { background: #14532d; color: #86efac; }
        pre {
            background: #0f172a;
            padding: 1rem;
            border-radius: 8px;
            font-size: 0.85rem;
            overflow-x: auto;
            max-height: 300px;
            overflow-y: auto;
            line-height: 1.6;
        }
        .refresh { color: #64748b; font-size: 0.75rem; margin-top: 1rem; text-align: center; }
    </style>
    <script>
        function refresh() {
            fetch('/api/state')
                .then(r => r.json())
                .then(data => {
                    // Alert status
                    const badge = document.getElementById('alert-status');
                    if (data.active) {
                        badge.className = 'alert-badge alert-active';
                        badge.textContent = 'ALERT ACTIVE';
                        document.getElementById('alert-msg').textContent = data.message || 'N/A';
                    } else {
                        badge.className = 'alert-badge alert-clear';
                        badge.textContent = 'ALL CLEAR';
                        document.getElementById('alert-msg').textContent = 'No active alerts';
                    }
                    document.getElementById('last-alert').textContent = data.last_alert || 'None';
                    document.getElementById('error-count').textContent = data.error_count || 0;
                    document.getElementById('threshold').textContent = data.threshold || '-';
                    document.getElementById('window').textContent = data.window_seconds || '-';
                    document.getElementById('total-errors').textContent = data.total_errors || 0;
                    document.getElementById('total-warnings').textContent = data.total_warnings || 0;
                    document.getElementById('total-lines').textContent = data.total_lines || 0;

                    // Accumulative alert
                    if (data.accum_threshold && data.accum_threshold > 0) {
                        document.getElementById('accum-card').style.display = '';
                        document.getElementById('accum-current').textContent = data.total_errors || 0;
                        document.getElementById('accum-threshold-val').textContent = data.accum_threshold;
                        const accumBadge = document.getElementById('accum-status');
                        if (data.accum_alert_active) {
                            accumBadge.className = 'alert-badge alert-active';
                            accumBadge.textContent = 'ALERT ACTIVE';
                        } else {
                            accumBadge.className = 'alert-badge alert-clear';
                            accumBadge.textContent = 'INACTIVE';
                        }
                    }
                })
                .catch(err => {
                    document.getElementById('alert-status').textContent = 'Connecting...';
                });

            fetch('/api/alerts')
                .then(r => r.text())
                .then(text => {
                    document.getElementById('alerts-log').textContent = text || 'No alerts yet.';
                });
        }
        setInterval(refresh, 2000);
        window.onload = refresh;
    </script>
</head>
<body>
    <div class="container">
        <h1>Log Monitor Dashboard</h1>
        <p class="subtitle">Real-time IT operations monitoring</p>

        <div class="card">
            <h2>Alert Status</h2>
            <div style="margin-bottom: 1rem;">
                <span id="alert-status" class="alert-badge alert-clear">Connecting...</span>
            </div>
            <p style="margin-bottom: 0.5rem;">Last Alert: <strong id="last-alert">-</strong></p>
            <p>Message: <strong id="alert-msg">-</strong></p>
        </div>

        <div class="card">
            <h2>Current Window</h2>
            <div class="stats">
                <div class="stat">
                    <div class="stat-value" id="error-count">0</div>
                    <div class="stat-label">Recent Errors</div>
                </div>
                <div class="stat">
                    <div class="stat-value" id="threshold">-</div>
                    <div class="stat-label">Threshold</div>
                </div>
                <div class="stat">
                    <div class="stat-value" id="window">-</div>
                    <div class="stat-label">Window (seconds)</div>
                </div>
            </div>
        </div>

        <div class="card">
            <h2>Overall Stats</h2>
            <div class="stats">
                <div class="stat">
                    <div class="stat-value" id="total-lines">0</div>
                    <div class="stat-label">Total Lines</div>
                </div>
                <div class="stat">
                    <div class="stat-value danger" id="total-errors">0</div>
                    <div class="stat-label">Total Errors</div>
                </div>
                <div class="stat">
                    <div class="stat-value" style="color:#fbbf24" id="total-warnings">0</div>
                    <div class="stat-label">Total Warnings</div>
                </div>
            </div>
        </div>

        <div class="card" id="accum-card" style="display:none">
            <h2>Accumulative Alert (Low-Frequency)</h2>
            <div style="margin-bottom: 1rem;">
                <span id="accum-status" class="alert-badge alert-clear">INACTIVE</span>
            </div>
            <p>Total Errors: <strong id="accum-current">0</strong> / <strong id="accum-threshold-val">-</strong></p>
        </div>

        <div class="card">
            <h2>Alert History</h2>
            <pre id="alerts-log">Loading...</pre>
        </div>

        <p class="refresh">Auto-refreshes every 2 seconds</p>
    </div>
</body>
</html>"""


class DashboardHandler(http.server.BaseHTTPRequestHandler):
    def do_GET(self):
        if self.path == "/" or self.path == "/index.html":
            self.send_response(200)
            self.send_header("Content-Type", "text/html; charset=utf-8")
            self.end_headers()
            _ = self.wfile.write(HTML_TEMPLATE.encode("utf-8"))

        elif self.path == "/api/state":
            self.send_response(200)
            self.send_header("Content-Type", "application/json")
            self.send_header("Access-Control-Allow-Origin", "*")
            self.end_headers()
            if os.path.exists(ALERT_STATE_FILE):
                with open(ALERT_STATE_FILE, "r", encoding="utf-8") as f:
                    _ = self.wfile.write(f.read().encode("utf-8"))
            else:
                _ = self.wfile.write(json.dumps({
                    "active": False,
                    "message": "Monitor not started yet",
                    "total_errors": 0,
                    "total_warnings": 0,
                    "total_lines": 0,
                }).encode("utf-8"))

        elif self.path == "/api/alerts":
            self.send_response(200)
            self.send_header("Content-Type", "text/plain; charset=utf-8")
            self.send_header("Access-Control-Allow-Origin", "*")
            self.end_headers()
            if os.path.exists(ALERTS_LOG_FILE):
                with open(ALERTS_LOG_FILE, "r", encoding="utf-8") as f:
                    lines = f.readlines()
                    # Show last 20 alerts
                    recent = "".join(lines[-20:]) if lines else "No alerts yet."
                    _ = self.wfile.write(recent.encode("utf-8"))
            else:
                _ = self.wfile.write(b"No alerts yet.")

        else:
            self.send_response(404)
            self.end_headers()


def main():
    port = 8080
    server = http.server.HTTPServer(("0.0.0.0", port), DashboardHandler)
    print(f"[Dashboard] Server running at http://localhost:{port}")
    print(f"[Dashboard] Press Ctrl+C to stop.")
    try:
        server.serve_forever()
    except KeyboardInterrupt:
        print(f"\n[Dashboard] Stopped.")
        server.shutdown()


if __name__ == "__main__":
    main()
