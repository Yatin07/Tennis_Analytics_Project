import requests
import json
import re
import zlib
import gzip
from io import BytesIO
from bs4 import BeautifulSoup

def test_tennis_abstract():
    print("--- Tennis Abstract Dates ---")
    cdx_url = "https://web.archive.org/cdx/search/cdx?url=tennisabstract.com/reports/atpRankings.html&from=20250101&to=20261231&output=json"
    try:
        res = requests.get(cdx_url, timeout=30)
        if res.status_code != 200:
            print("CDX Error:", res.status_code)
            return
        data = res.json()
        if len(data) <= 1:
            print("No captures found.")
            return
            
        unique_updates = set()
        for snap in data[1:]:
            timestamp, original = snap[1], snap[2]
            snap_url = f"https://web.archive.org/web/{timestamp}/{original}"
            try:
                html = requests.get(snap_url, timeout=20).text
                match = re.search(r'Last update:\s*(\d{4}-\d{2}-\d{2})', html)
                if match:
                    update_date = match.group(1)
                    print(f"Capture {timestamp} -> Last update: {update_date}")
                    unique_updates.add(update_date)
                else:
                    print(f"Capture {timestamp} -> No 'Last update' found.")
            except Exception as e:
                print(f"Failed to fetch {timestamp}: {e}")
                
        print(f"\nUnique True Dates ({len(unique_updates)}):", sorted(list(unique_updates)))
    except Exception as e:
        print("Exception:", e)

def test_common_crawl():
    print("\n--- Common Crawl Fetch ---")
    cc_api = "https://index.commoncrawl.org/CC-MAIN-2025-13-index"
    params = {"url": "atptour.com/en/rankings/singles", "output": "json"}
    
    try:
        res = requests.get(cc_api, params=params, timeout=20)
        if res.status_code != 200:
            print("CC Index Error:", res.status_code)
            return
            
        lines = res.text.strip().split('\n')
        if not lines or not lines[0]:
            print("No captures found in CC-MAIN-2025-13.")
            return
            
        record = json.loads(lines[0])
        print("Record:", record)
        
        filename = record.get("filename")
        offset = int(record.get("offset"))
        length = int(record.get("length"))
        
        s3_url = f"https://data.commoncrawl.org/{filename}"
        headers = {"Range": f"bytes={offset}-{offset+length-1}"}
        
        print(f"Fetching from S3: {s3_url}")
        s3_res = requests.get(s3_url, headers=headers, timeout=30)
        
        if s3_res.status_code not in (200, 206):
            print("S3 Error:", s3_res.status_code)
            return
            
        print("Downloaded bytes:", len(s3_res.content))
        
        # Decompress gzip
        try:
            with gzip.GzipFile(fileobj=BytesIO(s3_res.content)) as gz:
                warc_data = gz.read()
            print("Decompressed size:", len(warc_data))
            
            # WARC payload is separated from HTTP headers by \r\n\r\n
            parts = warc_data.split(b'\r\n\r\n', 2)
            if len(parts) >= 3:
                html_body = parts[2].decode('utf-8', errors='ignore')
            else:
                html_body = warc_data.decode('utf-8', errors='ignore')
                
            print("HTML Length:", len(html_body))
            
            # Search for Sinner
            sinner_idx = html_body.find('Sinner')
            if sinner_idx != -1:
                print("\nFound 'Sinner'! Context:")
                start = max(0, sinner_idx - 150)
                end = min(len(html_body), sinner_idx + 300)
                print(html_body[start:end])
                
                print("\nLooking for 'points' or 'rank' near Sinner...")
                start2 = max(0, sinner_idx - 500)
                end2 = min(len(html_body), sinner_idx + 800)
                print(html_body[start2:end2])
            else:
                print("Sinner not found in raw HTML. It might be a JS shell.")
                
            if 'class="table-rankings"' in html_body or '<table' in html_body:
                print("Table tag found in HTML!")
            else:
                print("No table tag found in HTML.")
                
        except Exception as decompress_e:
            print("Decompression error:", decompress_e)
            
    except Exception as e:
        print("CC Exception:", e)

if __name__ == '__main__':
    test_tennis_abstract()
    test_common_crawl()
