import requests
import time
import sys
from datetime import datetime

SITES_FILE = "websites.txt"
REPORT_FILE = "report.txt"
LOG_FILE = "monitor.log"
RETRIES = 3
TIMEOUT = 5
INTERVAL = 60  # seconds between rounds; set to 0 to run once


def load_sites():
    sites = []
    with open(SITES_FILE) as f:
        for line in f:
            line = line.strip()
            if line and not line.startswith("#"):
                sites.append(line)
    return sites


def check_site(url):
    for attempt in range(1, RETRIES + 1):
        try:
            start = time.time()
            r = requests.get(url, timeout=TIMEOUT)
            elapsed = round((time.time() - start) * 1000)
            status = "UP" if r.status_code < 400 else "DOWN"
            return status, r.status_code, elapsed, attempt
        except requests.RequestException:
            time.sleep(1)
    return "DOWN", "no response", 0, RETRIES


def run_round():
    sites = load_sites()
    results = []
    now = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
    for url in sites:
        status, code, ms, attempts = check_site(url)
        results.append((url, status, code, ms, attempts))
        with open(LOG_FILE, "a") as log:
            log.write(f"{now} | {url} | {status} | {code} | {ms} ms\n")
        print(f"{url}: {status} ({code}) {ms} ms")

    up = sum(1 for r in results if r[1] == "UP")
    down = len(results) - up

    with open(REPORT_FILE, "w") as rep:
        rep.write(f"Website monitor report - {now}\n")
        rep.write("=" * 60 + "\n")
        rep.write(f"Total sites: {len(results)} | Up: {up} | Down: {down}\n\n")
        for url, status, code, ms, attempts in results:
            rep.write(f"Site: {url}\n")
            rep.write(f"  Status: {status}\n")
            rep.write(f"  HTTP code: {code}\n")
            rep.write(f"  Response time: {ms} ms\n")
            rep.write(f"  Attempts needed: {attempts}\n")
            rep.write(f"  Checked at: {now}\n\n")
    print(f"\nSummary: {up} up, {down} down. Report saved to {REPORT_FILE}\n")


if __name__ == "__main__":
    while True:
        run_round()
        if INTERVAL == 0:
            break
        time.sleep(INTERVAL)