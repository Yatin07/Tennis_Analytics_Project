import requests
import json

def fetch_snapshot():
    url = "https://web.archive.org/cdx/search/cdx"
    params = {
        "url": "tennisabstract.com/reports/atpRankings.html",
        "from": "20250101",
        "to": "20261231",
        "output": "json",
        "limit": 1
    }
    
    print("Querying CDX for tennisabstract...")
    try:
        res = requests.get(url, params=params, timeout=20)
        data = res.json()
        print("CDX Response:", data)
        if len(data) > 1:
            timestamp = data[1][1]
            original = data[1][2]
            snapshot_url = f"https://web.archive.org/web/{timestamp}/{original}"
            print(f"Fetching snapshot: {snapshot_url}")
            
            snap_res = requests.get(snapshot_url, timeout=20)
            print("Snapshot status:", snap_res.status_code)
            html = snap_res.text
            print("HTML length:", len(html))
            
            # Print a chunk of it that might have player names
            import re
            rows = re.findall(r'<tr.*?>.*?</tr>', html, re.DOTALL | re.IGNORECASE)
            print(f"Found {len(rows)} table rows.")
            if len(rows) > 5:
                for i in range(1, 6):
                    print(f"Row {i}:", rows[i][:200].replace('\n', ' '))
    except Exception as e:
        print("Error:", e)

fetch_snapshot()
