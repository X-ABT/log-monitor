"""
Log Generator - Simulates server log output for testing the monitor.
Generates realistic-looking logs with occasional errors and warnings.
"""

import time
import random
import os
import argparse
from datetime import datetime

# Sample log patterns
IPS = [f"192.168.1.{i}" for i in range(1, 255)]
ENDPOINTS = ["/api/users", "/api/login", "/api/orders", "/api/products",
             "/api/health", "/api/settings", "/api/search", "/api/upload"]
METHODS = ["GET", "POST", "PUT", "DELETE"]
STATUS_CODES = {
    "OK": 200,
    "OK_POST": 201,
    "NOT_FOUND": 404,
    "ERROR": 500,
    "UNAUTHORIZED": 401,
    "FORBIDDEN": 403,
    "TIMEOUT": 504,
}
LOG_LEVELS = ["INFO", "WARN", "ERROR", "CRITICAL"]

# Weighted distribution: most logs are INFO, fewer errors
LEVEL_WEIGHTS = {"INFO": 70, "WARN": 15, "ERROR": 10, "CRITICAL": 5}

ERROR_MESSAGES = [
    "Database connection timeout after 30s",
    "Out of memory: Java heap space",
    "Disk I/O error on /dev/sda1",
    "Failed to authenticate user 'admin'",
    "Connection refused to upstream service",
    "SSL certificate verification failed",
    "NullPointerException in UserService.getUser()",
    "API rate limit exceeded for client",
    "File not found: /var/www/static/bundle.js",
    "Permission denied: cannot write to /etc/config.ini",
]

WARN_MESSAGES = [
    "High memory usage: 85%",
    "Slow query detected: 2.3s execution time",
    "Retry attempt 2/3 for external API call",
    "Disk space below 20% on /data partition",
    "Connection pool nearly exhausted: 95/100",
]

INFO_MESSAGES = [
    "Request completed successfully",
    "User login: user_id=1052",
    "Cache refreshed for products list",
    "Scheduled task 'cleanup' completed",
    "Health check passed",
    "New deployment version: v2.4.1",
    "Backup completed: db_dump_2024.sql",
]


def weighted_choice(choices, weights_dict):
    """Pick a random key based on weighted distribution."""
    keys = list(choices)
    weights = [weights_dict.get(k, 1) for k in keys]
    return random.choices(keys, weights=weights, k=1)[0]


def generate_log_line():
    """Generate a single realistic log line."""
    timestamp = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
    level = weighted_choice(LOG_LEVELS, LEVEL_WEIGHTS)
    ip = random.choice(IPS)
    method = random.choice(METHODS)
    endpoint = random.choice(ENDPOINTS)

    if level in ("ERROR", "CRITICAL"):
        message = random.choice(ERROR_MESSAGES)
        status = STATUS_CODES["ERROR"] if level == "ERROR" else STATUS_CODES["TIMEOUT"]
    elif level == "WARN":
        message = random.choice(WARN_MESSAGES)
        status = STATUS_CODES["NOT_FOUND"] if random.random() < 0.3 else 200
    else:
        message = random.choice(INFO_MESSAGES)
        status = random.choice([200, 200, 200, 201])  # mostly 200

    # Format: [timestamp] [LEVEL] IP - "METHOD /endpoint" status - message
    return f'[{timestamp}] [{level}] {ip} - "{method} {endpoint}" {status} - {message}'


def main():
    parser = argparse.ArgumentParser(description="Generate simulated server logs")
    parser.add_argument("--rate", type=float, default=2,
                        help="Log lines per second (default: 2)")
    parser.add_argument("--output", type=str, default="logs/server.log",
                        help="Output log file path (default: logs/server.log)")
    args = parser.parse_args()

    # Ensure logs directory exists
    os.makedirs(os.path.dirname(args.output), exist_ok=True)

    print(f"[Generator] Writing logs to {args.output} at {args.rate} lines/sec")
    print(f"[Generator] Press Ctrl+C to stop.")
    print()

    try:
        with open(args.output, "a", encoding="utf-8") as f:
            while True:
                line = generate_log_line()
                f.write(line + "\n")
                f.flush()
                print(f"  {line}")
                time.sleep(1.0 / args.rate)
    except KeyboardInterrupt:
        print(f"\n[Generator] Stopped. Log file saved to {args.output}")


if __name__ == "__main__":
    main()
