import requests
import time
import json

def fetch_with_retry(url, params, max_retries=5, timeout=60):
    for attempt in range(max_retries):
        try:
            r = requests.get(url, params=params, timeout=timeout)
            if r.status_code == 200 and r.text.strip():
                return r
            print(f"Attempt {attempt+1}: got status {r.status_code}, retrying...")
        except requests.exceptions.RequestException as e:
            print(f"Attempt {attempt+1} failed: {e}")
        time.sleep(5 * (attempt + 1))  # backoff: 5s, 10s, 15s...
    return None

url = "https://web.archive.org/cdx/search/cdx"  # https, not http
# Test if THIS specific ATP page (not the blocked rankings app) has Wayback coverage
params = {
    "url": "atptour.com/en/media/rankings-and-stats",
    "from": "20250101", "to": "20261231",
    "output": "json"
}

r = fetch_with_retry(url, params)

if r is None:
    print("All retries failed - archive.org may be under heavy load right now, try again in a few minutes")
else:
    data = json.loads(r.text)
    rows = data[1:]
    print(f"Total snapshots found: {len(rows)}\n")
    for row in rows:
        timestamp = row[1]
        date_str = f"{timestamp[:4]}-{timestamp[4:6]}-{timestamp[6:8]}"
        print(date_str)