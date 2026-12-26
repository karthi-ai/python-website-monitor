
import requests
import time
import sys

# Track whether any website is down
any_down = False

# Read website URLs
with open("sites.txt", "r") as file:
    websites = file.readlines()

print("-" * 85)
print(f"{'WEBSITE':<45} {'STATUS':<10} {'CODE':<8} {'TIME (ms)':<10}")
print("-" * 85)

for website in websites:
    url = website.strip()

    if not url:
        continue

    try:
        start_time = time.time()

        response = requests.get(url, timeout=5)

        end_time = time.time()

        response_time = (end_time - start_time) * 1000

        if response.status_code < 400:
            status = "UP"
        else:
            status = "DOWN"
            any_down = True

        print(f"{url:<45} {status:<10} {response.status_code:<8} {response_time:.2f}")

    except requests.exceptions.RequestException:
        print(f"{url:<45} {'DOWN':<10} {'ERROR':<8} {'N/A':<10}")
        any_down = True

print("-" * 85)

# Return exit code
if any_down:
    print("Monitoring completed: Some websites are DOWN.")
    sys.exit(1)
else:
    print("Monitoring completed: All websites are UP.")
    sys.exit(0)
