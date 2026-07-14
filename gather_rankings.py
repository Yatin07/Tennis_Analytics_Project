import requests
import json
import time
import pandas as pd
from bs4 import BeautifulSoup
from requests.adapters import HTTPAdapter
from urllib3.util.retry import Retry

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
    print(f"Fetching CDX for {url_query}...")
    try:
        res = session.get(cdx_url, params=params, timeout=30)
        if res.status_code == 200:
            data = res.json()
            if len(data) > 1:
                return data[1:] # Skip header
    except Exception as e:
        print(f"Failed CDX fetch for {url_query}: {e}")
    return []

def extract_table_data(html, source_name, date_str):
    soup = BeautifulSoup(html, 'html.parser')
    rows = []
    
    # Generic table parser
    for table in soup.find_all('table'):
        headers = [th.text.strip().lower() for th in table.find_all('th')]
        
        rank_idx, player_idx, points_idx = -1, -1, -1
        for i, h in enumerate(headers):
            if 'rank' in h: rank_idx = i
            elif 'player' in h or 'name' in h: player_idx = i
            elif 'point' in h: points_idx = i
            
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
                break # Found the valid table
    return rows

def process_snapshots(snapshots, source_name):
    extracted_data = []
    unique_dates = set()
    
    for snap in snapshots:
        timestamp = snap[1]
        original = snap[2]
        date_str = f"{timestamp[:4]}-{timestamp[4:6]}-{timestamp[6:8]}"
        
        if date_str in unique_dates:
            continue
            
        snap_url = f"https://web.archive.org/web/{timestamp}/{original}"
        print(f"Fetching snapshot: {snap_url}")
        try:
            res = session.get(snap_url, timeout=30)
            if res.status_code == 200:
                rows = extract_table_data(res.text, source_name, date_str)
                if rows:
                    extracted_data.extend(rows)
                    unique_dates.add(date_str)
                    print(f"  -> Extracted {len(rows)} rankings for {date_str}")
        except Exception as e:
            print(f"  -> Failed to fetch {snap_url}: {e}")
        time.sleep(2) # Be respectful
        
    return extracted_data

def get_common_crawl():
    print("Fetching Common Crawl indices...")
    data = []
    try:
        collinfo = session.get("https://index.commoncrawl.org/collinfo.json", timeout=30).json()
        crawls = [c['cdx-api'] for c in collinfo if '2025' in c['id'] or '2026' in c['id']]
        for cc_url in crawls:
            try:
                params = {"url": "atptour.com/en/rankings/singles", "output": "json"}
                res = session.get(cc_url, params=params, timeout=30)
                if res.status_code == 200:
                    lines = res.text.strip().split('\n')
                    if len(lines) > 0:
                        print(f"Found CC hits in {cc_url}")
            except Exception:
                pass
    except Exception as e:
        print("CC fetch failed:", e)
    return data

def main():
    all_data = []
    
    # 1. ATP Media
    atp_snaps = fetch_cdx("atptour.com/en/media/rankings-and-stats")
    all_data.extend(process_snapshots(atp_snaps, "Wayback - ATP Media"))
    
    # 2. Tennis Abstract
    ta_snaps = fetch_cdx("tennisabstract.com/reports/atpRankings.html")
    all_data.extend(process_snapshots(ta_snaps, "Wayback - Tennis Abstract"))
    
    # 3. Common Crawl
    cc_data = get_common_crawl()
    all_data.extend(cc_data)
    
    # Deduplicate and save
    if all_data:
        df = pd.DataFrame(all_data)
        # Sort so we keep the most complete data per date (if dupes exist)
        df = df.sort_values(['ranking_date', 'rank_position'])
        df = df.drop_duplicates(subset=['ranking_date', 'player_name', 'rank_position'], keep='first')
        
        out_file = r'e:\Project\rankings_partial_2025_2026.csv'
        df.to_csv(out_file, index=False)
        
        dates = sorted(df['ranking_date'].unique())
        print(f"\n--- SUMMARY ---")
        print(f"Total Unique Dates Covered: {len(dates)}")
        print(f"Date Range: {dates[0]} to {dates[-1]}")
        print("Covered Dates:")
        for d in dates:
            print(f" - {d}")
        print(f"\nData successfully saved to {out_file}. Did not touch rankings_master.")
    else:
        print("\nFailed to extract any data due to connection timeouts or parsing failures.")

if __name__ == "__main__":
    main()
