import os
from dotenv import load_dotenv
load_dotenv()

import requests
import pandas as pd

url = "https://tennis-api-atp-wta-itf.p.rapidapi.com/tennis/v2/atp/ranking/singles"
headers = {
    "X-RapidAPI-Key": os.environ.get('RAPIDAPI_KEY'),
    "X-RapidAPI-Host": "tennis-api-atp-wta-itf.p.rapidapi.com"
}

print("Fetching data from RapidAPI...")
response = requests.get(url, headers=headers)

if response.status_code == 200:
    data = response.json()
    # Let's inspect the data structure first
    print("Keys in response:", data.keys())
    
    # Usually it's in a list under some key like 'data', 'rankings', 'results', or just a list directly
    if isinstance(data, list):
        df = pd.DataFrame(data)
    elif 'data' in data:
        df = pd.DataFrame(data['data'])
    elif 'rankings' in data:
         df = pd.DataFrame(data['rankings'])
    else:
         print("Unknown structure:", data)
         df = pd.DataFrame()

    if not df.empty:
        # Keep top 100
        # Check column names
        print("Columns:", df.columns)
        
        # we might need to sort by rank, or maybe it's already sorted
        
        out_path = r'e:\Project\tennis\csv\rapidapi_atp_current_rankings.csv'
        df.head(100).to_csv(out_path, index=False)
        print(f"Saved {len(df.head(100))} players to {out_path}")
    else:
        print("Data frame is empty")
else:
    print(f"Error {response.status_code}: {response.text}")
