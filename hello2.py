import requests
import json
import socket
import time

def resolve_host():
    try:
        ip = socket.gethostbyname("index.commoncrawl.org")
        print(f"DNS resolved: {ip}")
        return True
    except Exception as e:
        print(f"DNS resolution failed: {e}")
        return False

def fetch(url, params=None, max_retries=4, timeout=45):
    """Returns: ('ok', response) | ('no_data', None) | ('failed', None)"""
    for attempt in range(max_retries):
        try:
            r = requests.get(
                url, params=params,
                timeout=(15, timeout),
                headers={"User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64)"}
            )
            if r.status_code == 200 and r.text.strip():
                return ('ok', r)
            if r.status_code == 404:
                return ('no_data', None)  # legit "nothing found", not an error
            print(f"  attempt {attempt+1}: status {r.status_code}, retrying...")
        except requests.exceptions.RequestException as e:
            print(f"  attempt {attempt+1} failed: {type(e).__name__}, retrying...")
        time.sleep(6 * (attempt + 1))
    return ('failed', None)

if not resolve_host():
    print("Cannot resolve host - aborting")
else:
    status, r = fetch("https://index.commoncrawl.org/collinfo.json")
    if status != 'ok':
        print("Could not fetch collinfo.json - aborting")
    else:
        collinfo = r.json()
        recent_crawls = [c['id'] for c in collinfo if '2025' in c['id'] or '2026' in c['id']]
        print(f"Testing {len(recent_crawls)} monthly crawls\n")

        all_hits = []
        unreachable = []
        for crawl_id in recent_crawls:
            idx_url = f"https://index.commoncrawl.org/{crawl_id}-index"
            params = {"url": "atptour.com/en/rankings/singles", "output": "json"}
            status, idx_r = fetch(idx_url, params, max_retries=3, timeout=30)
            if status == 'ok':
                lines = idx_r.text.strip().split('\n')
                print(f"{crawl_id}: {len(lines)} hit(s)")
                all_hits.extend(lines)
            elif status == 'no_data':
                print(f"{crawl_id}: 0 hits (confirmed no snapshot)")
            else:
                print(f"{crawl_id}: UNREACHABLE - result unknown, needs retry later")
                unreachable.append(crawl_id)
            time.sleep(2)

        print(f"\nTotal confirmed snapshots: {len(all_hits)}")
        print(f"Months that timed out (unknown, not zero): {unreachable}")