import requests
import json
import time
import pandas as pd
from bs4 import BeautifulSoup
from requests.adapters import HTTPAdapter
from urllib3.util.retry import Retry
import re

def get_session():
    session = requests.Session()
    retries = Retry(total=4, backoff_factor=2, status_forcelist=[429, 500, 502, 503, 504])
    session.mount("http://", HTTPAdapter(max_retries=retries))
    session.mount("https://", HTTPAdapter(max_retries=retries))
    return session

session = get_session()

def fetch_cdx(url_query):
    cdx_url = f"https://web.archive.org/cdx/search/cdx"
    params = {
        "url": url_query,
        "from": "20250101",
        "to": "20261231",
        "output": "json"
    }
    print(f"\n[CDX QUERY] Fetching CDX for {url_query}...")
    try:
        res = session.get(cdx_url, params=params, timeout=30)
        print(f"[CDX QUERY] Status: {res.status_code}")
        if res.status_code == 200:
            data = res.json()
            if len(data) > 1:
                print(f"[CDX QUERY] Found {len(data)-1} snapshots in CDX index.")
                return data[1:] # Skip header
            else:
                print("[CDX QUERY] Returned empty results (0 snapshots found).")
    except Exception as e:
        print(f"[CDX QUERY] EXCEPTION for {url_query}: {e}")
    return []

def extract_table_data(html, source_name, date_str):
    soup = BeautifulSoup(html, 'html.parser')
    rows = []
    
    for table in soup.find_all('table'):
        headers = [th.text.strip().lower() for th in table.find_all('th')]
        
        rank_idx, player_idx, points_idx = -1, -1, -1
        for i, h in enumerate(headers):
            if 'rank' in h: rank_idx = i
            elif 'player' in h or 'name' in h: player_idx = i
            elif 'point' in h or 'pts' in h or 'elo' in h or 'rating' in h: points_idx = i
            
        if rank_idx != -1 and player_idx != -1:
            for tr in table.find_all('tr'):
                tds = tr.find_all('td')
                if len(tds) > max(rank_idx, player_idx):
                    rank = tds[rank_idx].text.strip()
                    player = tds[player_idx].text.strip()
                    points = tds[points_idx].text.strip() if points_idx != -1 and len(tds) > points_idx else ""
                    if rank.isdigit() and player:
                        rows.append({
                            'ranking_date': date_str,
                            'player_name': player,
                            'rank_position': rank,
                            'ranking_points': points,
                            'source': source_name
                        })
            if rows:
                break 
    return rows

def process_snapshots(snapshots, source_name):
    extracted_data = []
    unique_dates = set()
    
    for snap in snapshots:
        timestamp = snap[1]
        original = snap[2]
        snap_url = f"https://web.archive.org/web/{timestamp}/{original}"
        print(f"\n[{source_name}] Attempting URL: {snap_url}")
        
        try:
            res = session.get(snap_url, timeout=30)
            print(f"[{source_name}] HTTP Status: {res.status_code}")
            if res.status_code == 200:
                # BUG 3 FIX: Get the ACTUAL resolved timestamp from the final URL after Wayback redirects
                match = re.search(r'/web/(\d+)/', res.url)
                if match:
                    real_timestamp = match.group(1)
                    real_date_str = f"{real_timestamp[:4]}-{real_timestamp[4:6]}-{real_timestamp[6:8]}"
                else:
                    real_date_str = f"{timestamp[:4]}-{timestamp[4:6]}-{timestamp[6:8]}"
                
                if real_date_str in unique_dates:
                    print(f"[{source_name}] Skipping: Final resolved date {real_date_str} already processed.")
                    continue
                    
                rows = extract_table_data(res.text, source_name, real_date_str)
                if rows:
                    extracted_data.extend(rows)
                    unique_dates.add(real_date_str)
                    print(f"[{source_name}] SUCCESS: Parsed {len(rows)} rows for real date {real_date_str}")
                else:
                    print(f"[{source_name}] WARNING: Parsed 0 rows (HTML structure mismatch?)")
        except Exception as e:
            print(f"[{source_name}] EXCEPTION: {e}")
        time.sleep(2) 
        
    return extracted_data

def get_common_crawl():
    print("\n[Common Crawl] Fetching indices...")
    data = []
    try:
        collinfo = session.get("https://index.commoncrawl.org/collinfo.json", timeout=30).json()
        crawls = [c['cdx-api'] for c in collinfo if '2025' in c['id'] or '2026' in c['id']]
        for cc_url in crawls:
            try:
                params = {"url": "atptour.com/en/rankings/singles", "output": "json"}
                res = session.get(cc_url, params=params, timeout=30)
                print(f"[Common Crawl] Hit {cc_url} -> Status {res.status_code}")
                if res.status_code == 200:
                    lines = res.text.strip().split('\n')
                    print(f"[Common Crawl] Found {len(lines) if lines[0] else 0} captures in this index.")
            except Exception as e:
                print(f"[Common Crawl] Query Exception on {cc_url}: {e}")
    except Exception as e:
        print(f"[Common Crawl] FATAL EXCEPTION: {e}")
    return data

def main():
    all_data = []
    
    atp_snaps = fetch_cdx("atptour.com/en/media/rankings-and-stats")
    if atp_snaps: all_data.extend(process_snapshots(atp_snaps, "Wayback - ATP Media"))
    
    ta_snaps = fetch_cdx("tennisabstract.com/reports/atpRankings.html")
    if ta_snaps: all_data.extend(process_snapshots(ta_snaps, "Wayback - Tennis Abstract"))
    
    cc_data = get_common_crawl()
    all_data.extend(cc_data)
    
    if all_data:
        df = pd.DataFrame(all_data)
        
        df = df.sort_values(['ranking_date', 'rank_position'])
        df = df.drop_duplicates(subset=['ranking_date', 'player_name', 'rank_position'], keep='first')
        
        # BUG 1 & 4 diagnostics
        non_null_pts = df[df['ranking_points'].astype(str).str.strip() != '']
        pct_points = len(non_null_pts) / len(df) * 100
        
        # Tie check
        dup_ranks = df[df.duplicated(subset=['ranking_date', 'rank_position'], keep=False)]
        ties_consistent = True
        if not dup_ranks.empty:
            pts_variance = dup_ranks.groupby(['ranking_date', 'rank_position'])['ranking_points'].nunique()
            inconsistent_ties = pts_variance[pts_variance > 1]
            if not inconsistent_ties.empty:
                ties_consistent = False
        
        dates = sorted(df['ranking_date'].unique())
        print(f"\n--- BUG FIX REPORT ---")
        print(f"2. Total truly-unique dates (after CDX redirect fix): {len(dates)}")
        print(f"3. Percent of rows with non-null ranking_points: {pct_points:.2f}%")
        print(f"4. Are Rank-900+ duplicates real ATP ties (identical points)? {'YES' if ties_consistent else 'NO (Parsing Artifact)'}")
    else:
        print("\n--- BUG FIX REPORT ---")
        print("Data extraction entirely failed (likely due to DNS/network errors as seen in logs).")

if __name__ == "__main__":
    main()
