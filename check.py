
import requests
import time
import sys
import argparse
import json
import os

from pathlib import Path
from datetime import datetime


# Configuration from environment variables
TIMEOUT = int(os.getenv("TIMEOUT", "5"))
SITES_FILE = Path(os.getenv("SITES_FILE", "sites.txt"))
RESULTS_FILE = Path(os.getenv("RESULTS_FILE", "results/history.json"))


# Command-line arguments
parser = argparse.ArgumentParser(
    description="UptimeWatch - Python Website Uptime Monitor"
)

parser.add_argument(
    "--json",
    action="store_true",
    help="Display results in JSON format"
)

args = parser.parse_args()


# Read websites
with open(SITES_FILE, "r") as file:
    websites = file.readlines()


results = []
any_down = False

# Timestamp for this monitoring run
checked_at = datetime.now().astimezone().isoformat()


# Check each website
for website in websites:

    url = website.strip()

    if not url:
        continue

    try:
        start_time = time.perf_counter()

        response = requests.get(url, timeout=TIMEOUT)

        end_time = time.perf_counter()

        response_time = round(
            (end_time - start_time) * 1000, 2
        )

        if response.status_code < 400:
            status = "UP"
        else:
            status = "DOWN"
            any_down = True

        results.append({
            "website": url,
            "status": status,
            "status_code": response.status_code,
            "response_time_ms": response_time
        })

    except requests.exceptions.RequestException as error:

        any_down = True

        results.append({
            "website": url,
            "status": "DOWN",
            "status_code": None,
            "response_time_ms": None,
            "error": str(error)
        })


# Save monitoring history
history = []

try:
    if RESULTS_FILE.exists():
        with open(RESULTS_FILE, "r") as file:
            history = json.load(file)

        if not isinstance(history, list):
            raise ValueError("History must be a JSON list")

except (json.JSONDecodeError, ValueError):
    print(
        "Warning: Results file is corrupted. Starting new history.",
        file=sys.stderr
    )
    history = []


# Add every website check to history
for result in results:
    history.append({
        "checked_at": checked_at,
        **result
    })


# Create results directory and save history
try:
    RESULTS_FILE.parent.mkdir(parents=True, exist_ok=True)

    with open(RESULTS_FILE, "w") as file:
        json.dump(history, file, indent=4)

    print(f"History saved to: {RESULTS_FILE}")

except OSError as error:
    print(f"Could not save history: {error}", file=sys.stderr)


# Display results
if args.json:

    print(json.dumps(results, indent=4))

else:

    print("-" * 85)
    print(
        f"{'WEBSITE':<45} {'STATUS':<10} "
        f"{'CODE':<8} {'TIME (ms)':<10}"
    )
    print("-" * 85)

    for result in results:

        code = result["status_code"]
        response_time = result["response_time_ms"]

        print(
            f"{result['website']:<45} "
            f"{result['status']:<10} "
            f"{code if code is not None else 'ERROR':<8} "
            f"{f'{response_time:.2f}' if response_time is not None else 'N/A':<10}"
        )

    print("-" * 85)

    if any_down:
        print("Monitoring completed: Some websites are DOWN.")
    else:
        print("Monitoring completed: All websites are UP.")


# Exit code
sys.exit(1 if any_down else 0)
