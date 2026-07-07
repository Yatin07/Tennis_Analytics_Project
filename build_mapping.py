import pandas as pd
import difflib

print("Loading data...")
df_master = pd.read_csv(r'e:\Project\tennis\csv\players_detail.csv')
df_atp = pd.read_csv(r'e:\Project\tml_data\ATP_Database.csv')
df_25 = pd.read_csv(r'e:\Project\tml_data\2025.csv')
df_26 = pd.read_csv(r'e:\Project\tml_data\2026.csv')
df_recent = pd.concat([df_25, df_26])

# 1. Prepare Master Players
df_master['full_name'] = (df_master['name_first'].fillna('') + ' ' + df_master['name_last'].fillna('')).str.strip().str.lower()
# Clean master names: remove hyphens, punctuation
df_master['clean_name'] = df_master['full_name'].str.replace(r'[^a-z ]', '', regex=True)
# Master DOB as string YYYY-MM-DD
df_master['dob_dt'] = pd.to_datetime(df_master['dob'], format='%Y%m%d', errors='coerce')

# 2. Get unique new players from 25/26
winners = df_recent[['winner_id', 'winner_name']].rename(columns={'winner_id': 'id', 'winner_name': 'name'})
losers = df_recent[['loser_id', 'loser_name']].rename(columns={'loser_id': 'id', 'loser_name': 'name'})
unique_recent = pd.concat([winners, losers]).drop_duplicates(subset=['id']).reset_index(drop=True)

# Merge with ATP Database to get DOB for new players
df_atp['birthdate_dt'] = pd.to_datetime(df_atp['birthdate'], errors='coerce')
unique_recent = unique_recent.merge(df_atp[['id', 'birthdate_dt']], on='id', how='left')

unique_recent['clean_name'] = unique_recent['name'].str.lower().str.replace(r'[^a-z ]', '', regex=True)

mapping = {}
unmatched_new_players = []

print("Starting matching...")
for _, row in unique_recent.iterrows():
    new_id = row['id']
    name = row['clean_name']
    dob = row['birthdate_dt']
    
    # Attempt 1: Exact clean name match
    match_1 = df_master[df_master['clean_name'] == name]
    if len(match_1) == 1:
        mapping[new_id] = match_1.iloc[0]['player_id']
        continue
        
    # Attempt 2: Match by DOB and partial name (if DOB exists)
    if pd.notnull(dob):
        # Find master players with same DOB
        same_dob = df_master[df_master['dob_dt'] == dob]
        if not same_dob.empty:
            # check string similarity
            best_score = 0
            best_id = None
            for _, m_row in same_dob.iterrows():
                score = difflib.SequenceMatcher(None, name, m_row['clean_name']).ratio()
                if score > best_score:
                    best_score = score
                    best_id = m_row['player_id']
            if best_score > 0.6: # good enough for same DOB
                mapping[new_id] = best_id
                continue
                
    # Attempt 3: Difflib closest match on name alone (risky, requires high threshold)
    matches = difflib.get_close_matches(name, df_master['clean_name'].dropna(), n=1, cutoff=0.85)
    if matches:
        match_3 = df_master[df_master['clean_name'] == matches[0]]
        if len(match_3) == 1:
             mapping[new_id] = match_3.iloc[0]['player_id']
             continue

    # Unmatched
    unmatched_new_players.append(row)

print(f"Total to map: {len(unique_recent)}")
print(f"Successfully mapped: {len(mapping)}")
print(f"Completely new players to be added: {len(unmatched_new_players)}")

# Show a few unmatched completely new players
print("\nSample completely new players:")
for p in unmatched_new_players[:10]:
    print(f"{p['id']} - {p['name']} (DOB: {p['birthdate_dt']})")
