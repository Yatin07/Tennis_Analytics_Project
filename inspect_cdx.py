import requests
import json
import time

def get_cdx(url, name):
    cdx_url = f"https://web.archive.org/cdx/search/cdx?url={url}&from=20250101&to=20261231&output=json"
    print(f"Fetching CDX: {cdx_url}")
    for attempt in range(3):
        try:
            res = requests.get(cdx_url, timeout=60)
            if res.status_code == 200:
                data = res.json()
                print(f"[{name}] Found {len(data)-1 if len(data)>0 else 0} snapshots.")
                with open(f"{name}_cdx.json", "w") as f:
                    json.dump(data, f)
                return
            else:
                print(f"Error {res.status_code}. Retrying...")
                time.sleep(5)
        except Exception as e:
            print(f"Attempt {attempt+1} Exception: {e}")
            time.sleep(5)

get_cdx("atptour.com/en/media/rankings-and-stats", "atp_media")
get_cdx("tennisabstract.com/reports/atpRankings.html", "tennisabstract")

# For Common Crawl
def get_cc():
    print("Fetching Common Crawl info...")
    try:
        collinfo = requests.get("https://index.commoncrawl.org/collinfo.json", timeout=60).json()
        crawls = [c['cdx-api'] for c in collinfo if '2025' in c['id'] or '2026' in c['id']]
        print(f"Found {len(crawls)} Common Crawl index endpoints.")
        # Just grab the first one to test
        if crawls:
            cc_url = crawls[0] + "?url=atptour.com/en/rankings/singles&output=json"
            print("Trying first CC:", cc_url)
            res = requests.get(cc_url, timeout=60)
            print("Status:", res.status_code)
            with open("cc_cdx.txt", "w") as f:
                f.write(res.text)
    except Exception as e:
        print("CC Exception:", e)

get_cc()
