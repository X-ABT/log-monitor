"""
Log Monitor - Real-time log file monitoring with threshold-based alerting.
Monitors a log file for ERROR/CRITICAL patterns and triggers alerts
when the number of errors exceeds a threshold within a time window.
"""

import time
import os
import re
import argparse
import json
from datetime import datetime, timedelta
from collections import deque


# Patterns to detect in log lines
ERROR_PATTERNS = [
    re.compile(r"\[ERROR\]", re.IGNORECASE),
    re.compile(r"\[CRITICAL\]", re.IGNORECASE),
    re.compile(r"\[FATAL\]", re.IGNORECASE),
    re.compile(r"Exception", re.IGNORECASE),
    re.compile(r"Traceback", re.IGNORECASE),
]

# Alert state file (shared with dashboard)
ALERT_STATE_FILE = "logs/alert_state.json"


class LogMonitor:
    """Monitors a log file and raises alerts on error thresholds."""

    def __init__(self, logfile, threshold=3, window_seconds=10, alert_file="logs/alerts.log",
                 accum_threshold=0):
        self.logfile = logfile
        self.threshold = threshold
        self.window_seconds = window_seconds
        self.alert_file = alert_file
        self.error_times = deque()  # timestamps of recent errors
        self.alert_active = False
        self.accum_threshold = accum_threshold  # 0 = disabled
        self.accum_alert_active = False
        self.total_errors = 0
        self.total_warnings = 0
        self.total_lines = 0

        # Ensure directories exist
        os.makedirs(os.path.dirname(logfile) if os.path.dirname(logfile) else "logs", exist_ok=True)
        os.makedirs(os.path.dirname(alert_file) if os.path.dirname(alert_file) else "logs", exist_ok=True)

    def is_error(self, line):
        """Check if a log line contains error patterns."""
        for pattern in ERROR_PATTERNS:
            if pattern.search(line):
                return True
        return False

    def is_warning(self, line):
        """Check if a log line contains warning patterns."""
        return bool(re.search(r"\[WARN\]", line, re.IGNORECASE))

    def prune_old_errors(self, now):
        """Remove error timestamps older than the window."""
        cutoff = now - timedelta(seconds=self.window_seconds)
        while self.error_times and self.error_times[0] < cutoff:
            self.error_times.popleft()

    def write_alert(self, message, now):
        """Write an alert to the alert file and console."""
        timestamp = now.strftime("%Y-%m-%d %H:%M:%S")
        alert_line = f"[ALERT] {timestamp} - {message}"

        # Console output with visual emphasis
        print()
        print("=" * 60)
        print(f"  ⚠  ALERT TRIGGERED")
        print(f"  Time:     {timestamp}")
        print(f"  Reason:   {message}")
        print(f"  Errors in last {self.window_seconds}s: {len(self.error_times)}")
        print(f"  Threshold: {self.threshold}")
        print("=" * 60)
        print()

        # Write to alert file
        with open(self.alert_file, "a", encoding="utf-8") as f:
            f.write(alert_line + "\n")

        # Write state for dashboard
        self.write_alert_state(message, now)

    def write_alert_state(self, message, now):
        """Update alert state file for dashboard consumption."""
        state = {
            "active": True,
            "last_alert": now.strftime("%Y-%m-%d %H:%M:%S"),
            "message": message,
            "error_count": len(self.error_times),
            "threshold": self.threshold,
            "window_seconds": self.window_seconds,
            "total_errors": self.total_errors,
            "total_warnings": self.total_warnings,
            "total_lines": self.total_lines,
            "accum_threshold": self.accum_threshold,
            "accum_alert_active": self.accum_alert_active,
        }
        with open(ALERT_STATE_FILE, "w", encoding="utf-8") as f:
            json.dump(state, f, indent=2)

    def clear_alert_state(self):
        """Clear alert state when things calm down."""
        state = {
            "active": False,
            "last_alert": None,
            "message": "All clear",
            "error_count": 0,
            "threshold": self.threshold,
            "window_seconds": self.window_seconds,
            "total_errors": self.total_errors,
            "total_warnings": self.total_warnings,
            "total_lines": self.total_lines,
            "accum_threshold": self.accum_threshold,
            "accum_alert_active": self.accum_alert_active,
        }
        with open(ALERT_STATE_FILE, "w", encoding="utf-8") as f:
            json.dump(state, f, indent=2)

    def print_stats(self):
        """Print current monitoring statistics."""
        print(f"[Stats] Lines: {self.total_lines} | "
              f"Errors: {self.total_errors} | "
              f"Warnings: {self.total_warnings} | "
              f"Recent errors: {len(self.error_times)}/{self.threshold}")

    def monitor(self):
        """Main monitoring loop - tails the log file."""
        print(f"[Monitor] Watching: {self.logfile}")
        print(f"[Monitor] Threshold: {self.threshold} errors in {self.window_seconds}s")
        print(f"[Monitor] Alerts go to: {self.alert_file}")
        print(f"[Monitor] Press Ctrl+C to stop.")
        print()

        # Initialize alert state
        self.clear_alert_state()

        # Wait for log file to exist
        while not os.path.exists(self.logfile):
            print(f"[Monitor] Waiting for {self.logfile} to be created...")
            time.sleep(2)

        try:
            with open(self.logfile, "r", encoding="utf-8", errors="ignore") as f:
                # Go to end of file (tail -f behavior)
                f.seek(0, 2)

                while True:
                    line = f.readline()
                    if line:
                        self.total_lines += 1
                        now = datetime.now()

                        # Print the line (lightweight display)
                        line_stripped = line.strip()
                        if "[ERROR]" in line_stripped or "[CRITICAL]" in line_stripped:
                            print(f"  🔴 {line_stripped}")
                        elif "[WARN]" in line_stripped:
                            print(f"  🟡 {line_stripped}")
                        else:
                            print(f"  ⚪ {line_stripped}")

                        # Check for errors
                        if self.is_error(line):
                            self.total_errors += 1
                            self.error_times.append(now)
                            self.prune_old_errors(now)

                            # Check burst threshold (sliding window)
                            if len(self.error_times) >= self.threshold and not self.alert_active:
                                self.alert_active = True
                                self.write_alert(
                                    f"Error threshold exceeded: "
                                    f"{len(self.error_times)} errors detected within "
                                    f"{self.window_seconds} seconds!",
                                    now,
                                )

                            # Check accumulative threshold (low-frequency detection)
                            if (self.accum_threshold > 0 and
                                    self.total_errors >= self.accum_threshold and
                                    not self.accum_alert_active):
                                self.accum_alert_active = True
                                self.write_alert(
                                    f"Accumulative error threshold exceeded: "
                                    f"{self.total_errors} total errors detected!",
                                    now,
                                )

                        elif self.is_warning(line):
                            self.total_warnings += 1

                        # Reset alert if error count drops below threshold
                        if self.alert_active:
                            self.prune_old_errors(now)
                            if len(self.error_times) < self.threshold:
                                self.alert_active = False
                                print(f"[Monitor] Alert cleared - errors back below threshold.")
                                self.clear_alert_state()

                    else:
                        # No new lines, wait and update state
                        time.sleep(0.5)
                        now = datetime.now()
                        if self.alert_active:
                            self.prune_old_errors(now)
                            if len(self.error_times) < self.threshold:
                                self.alert_active = False
                                print(f"[Monitor] Alert cleared - errors back below threshold.")
                                self.clear_alert_state()

        except KeyboardInterrupt:
            print(f"\n[Monitor] Stopped.")
            self.print_stats()
            self.clear_alert_state()


def main():
    parser = argparse.ArgumentParser(
        description="Monitor log files and alert on error thresholds"
    )
    parser.add_argument(
        "--logfile", type=str, default="logs/server.log",
        help="Path to log file to monitor (default: logs/server.log)"
    )
    parser.add_argument(
        "--threshold", type=int, default=3,
        help="Number of errors to trigger alert (default: 3)"
    )
    parser.add_argument(
        "--window", type=int, default=10,
        help="Time window in seconds (default: 10)"
    )
    parser.add_argument(
        "--alert-file", type=str, default="logs/alerts.log",
        help="File to write alerts to (default: logs/alerts.log)"
    )
    parser.add_argument(
        "--accum-threshold", type=int, default=0,
        help="Total error count threshold for accumulative alert (0 = disabled, default: 0)"
    )
    args = parser.parse_args()

    monitor = LogMonitor(
        logfile=args.logfile,
        threshold=args.threshold,
        window_seconds=args.window,
        alert_file=args.alert_file,
        accum_threshold=args.accum_threshold,
    )
    monitor.monitor()


if __name__ == "__main__":
    main()
