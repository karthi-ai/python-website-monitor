
import argparse
import json
import os
import sys
import time
from datetime import datetime
from pathlib import Path

import requests

# Configuration from environment variables
TIMEOUT = int(os.getenv("TIMEOUT", "5"))
SITES_FILE = Path(os.getenv("SITES_FILE", "sites.txt"))
RESULTS_FILE = Path(os.getenv("RESULTS_FILE", "results/history.json"))


def check_site(url):
    """Check one website and return its monitoring result."""

    try:
        start_time = time.perf_counter()

        response = requests.get(url, timeout=TIMEOUT)

        end_time = time.perf_counter()

        response_time = round(
            (end_time - start_time) * 1000, 2
        )

        status = "UP" if response.status_code < 400 else "DOWN"

        return {
            "website": url,
            "status": status,
            "status_code": response.status_code,
            "response_time_ms": response_time
        }

    except requests.exceptions.RequestException as error:

        return {
            "website": url,
            "status": "DOWN",
            "status_code": None,
            "response_time_ms": None,
            "error": str(error)
        }


def read_sites(file_path=SITES_FILE):
    """Read website URLs and skip blank lines."""

    with open(file_path, "r", encoding="utf-8") as file:
        return [
            line.strip()
            for line in file
            if line.strip()
        ]


def load_history(file_path=RESULTS_FILE):
    """Load existing history or recover from missing/corrupted JSON."""

    if not file_path.exists():
        return []

    try:
        with open(file_path, "r", encoding="utf-8") as file:
            history = json.load(file)

        if not isinstance(history, list):
            raise TypeError("History must be a JSON list")

        return history

    except (json.JSONDecodeError, TypeError):
        print(
            "Warning: Results file is corrupted. Starting new history.",
            file=sys.stderr
        )
        return []


def save_history(results, file_path=RESULTS_FILE, checked_at=None):
    """Append monitoring results and save the complete history."""

    history = load_history(file_path)

    if checked_at is None:
        checked_at = datetime.now().astimezone().isoformat()

    for result in results:
        history.append({
            "checked_at": checked_at,
            **result
        })

    file_path.parent.mkdir(parents=True, exist_ok=True)

    with open(file_path, "w", encoding="utf-8") as file:
        json.dump(history, file, indent=4)

    print(f"History saved to: {file_path}")

    return history


def run_monitor(sites_file=SITES_FILE, results_file=RESULTS_FILE):
    """Run the website monitor and save all results."""

    websites = read_sites(sites_file)

    results = []

    for url in websites:
        result = check_site(url)
        results.append(result)

    checked_at = datetime.now().astimezone().isoformat()

    # Save history even when one or more websites are DOWN.
    save_history(results, results_file, checked_at)

    return results


def display_results(results, json_output=False):
    """Display monitoring results in table or JSON format."""

    if json_output:
        print(json.dumps(results, indent=4))
        return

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

    any_down = any(
        result["status"] == "DOWN"
        for result in results
    )

    if any_down:
        print("Monitoring completed: Some websites are DOWN.")
    else:
        print("Monitoring completed: All websites are UP.")


def main():
    """Command-line entry point."""

    parser = argparse.ArgumentParser(
        description="UptimeWatch - Python Website Uptime Monitor"
    )

    parser.add_argument(
        "--json",
        action="store_true",
        help="Display results in JSON format"
    )

    args = parser.parse_args()

    try:
        results = run_monitor()
    except OSError as error:
        print(f"Monitoring failed: {error}", file=sys.stderr)
        return 2

    display_results(results, args.json)

    any_down = any(
        result["status"] == "DOWN"
        for result in results
    )

    return 1 if any_down else 0


if __name__ == "__main__":
    sys.exit(main())
