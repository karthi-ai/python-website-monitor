
import requests
import time
import sys
import argparse
import json

parser = argparse.ArgumentParser(
    description="Python Website Uptime Monitor"
)

parser.add_argument(
    "--json",
    action="store_true",
    help="Display results in JSON format"
)

args = parser.parse_args()

results = []
any_down = False

# Read websites
with open("sites.txt", "r") as file:
    websites = file.readlines()

for website in websites:
    url = website.strip()

    if not url:
        continue

    try:
        start_time = time.perf_counter()

        response = requests.get(url, timeout=5)

        end_time = time.perf_counter()

        response_time = (end_time - start_time) * 1000

        if response.status_code < 400:
            status = "UP"
        else:
            status = "DOWN"
            any_down = True

        results.append({
            "website": url,
            "status": status,
            "status_code": response.status_code,
            "response_time_ms": round(response_time, 2)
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

# Display results
if args.json:

    print(json.dumps(results, indent=4))

else:

    print("-" * 85)
    print(f"{'WEBSITE':<45} {'STATUS':<10} {'CODE':<8} {'TIME (ms)':<10}")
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
