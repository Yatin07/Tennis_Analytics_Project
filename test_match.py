import pandas as pd

# 1. Load Players Detail
players_path = r'e:\Project\tennis\csv\players_detail.csv'
df_master = pd.read_csv(players_path)
# Create a full name column for matching (very basic join)
df_master['full_name'] = df_master['name_first'].fillna('') + ' ' + df_master['name_last'].fillna('')
df_master['full_name'] = df_master['full_name'].str.strip().str.lower()
df_master['dob_str'] = pd.to_datetime(df_master['dob'], format='%Y%m%d', errors='coerce').dt.strftime('%Y-%m-%d')

# 2. Load 2025 and 2026 matches to get unique new players
df_25 = pd.read_csv(r'e:\Project\tml_data\2025.csv')
df_26 = pd.read_csv(r'e:\Project\tml_data\2026.csv')
df_recent = pd.concat([df_25, df_26])

# Get unique players from recent matches (both winners and losers)
winners = df_recent[['winner_id', 'winner_name']].rename(columns={'winner_id': 'id', 'winner_name': 'name'})
losers = df_recent[['loser_id', 'loser_name']].rename(columns={'loser_id': 'id', 'loser_name': 'name'})
unique_recent = pd.concat([winners, losers]).drop_duplicates(subset=['id'])

# 3. Match by name
unique_recent['name_lower'] = unique_recent['name'].str.lower()

merged = pd.merge(unique_recent, df_master, left_on='name_lower', right_on='full_name', how='left')

matched = merged[merged['player_id'].notnull()]
unmatched = merged[merged['player_id'].isnull()]

print(f"Total unique players in 25/26: {len(unique_recent)}")
print(f"Successfully matched by name: {len(matched)}")
print(f"Unmatched: {len(unmatched)}")
print("\nSample Unmatched:")
print(unmatched[['id', 'name']].head(10))

