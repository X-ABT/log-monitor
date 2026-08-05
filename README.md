# Log Monitor - IT Operations Monitoring Tool

A lightweight Python-based log monitoring tool designed for IT support and operations scenarios. It monitors log files in real-time, detects critical errors, and sends alerts when thresholds are exceeded.

## Features

- Real-time log file monitoring (like `tail -f`)
- Pattern-based error detection (ERROR, CRITICAL, FAIL, etc.)
- Threshold-based alerting (alert when error count exceeds limit)
- Alert output to console, file, and optional web dashboard
- Configurable via command-line arguments
- Simulated log generator for testing/demo purposes

## Tech Stack

- **Python 3.8+** (standard library only, no external dependencies)
- `argparse`, `time`, `re`, `os`, `json`, `http.server`

## Quick Start

### 1. Generate test logs (for demo)

```bash
python log_generator.py --rate 5
```

This generates fake server logs at 5 lines per second.

### 2. Start monitoring

Open a new terminal:

```bash
python monitor.py --logfile logs/server.log --threshold 3 --window 10
```

This monitors `logs/server.log`, alerts when **3 or more errors** appear within **10 seconds**.

### 3. Start web dashboard (optional)

```bash
python dashboard.py
```

Open http://localhost:8080 to see the alert dashboard in your browser.

## Usage

```
python monitor.py [OPTIONS]

Options:
  --logfile PATH     Log file to monitor (default: logs/server.log)
  --threshold N      Alert when N errors in window (default: 3)
  --window SECONDS   Time window in seconds (default: 10)
  --alert-file PATH  File to write alerts to (default: logs/alerts.log)
```

## Project Structure

```
log-monitor/
├── README.md           # This file
├── monitor.py          # Main monitoring script
├── log_generator.py    # Simulated log generator (for demo)
├── dashboard.py        # Simple web dashboard for alerts
└── logs/
    ├── server.log      # Log file being monitored
    └── alerts.log      # Alert output file
```

## Why This Project?

This project demonstrates practical IT operations skills relevant to IT Support roles:
- Understanding of log analysis and monitoring workflows
- Ability to write automation scripts for operational tasks
- Familiarity with threshold-based alerting concepts
- Experience with command-line tool development

## Screenshots

*(Add screenshots of the tool running here after testing)*

## License

MIT
