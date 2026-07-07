import pandas as pd
import numpy as np
import os

print("--- STEP 1: UPGRADING PLAYERS DETAIL ---")
# 1. Load Data
players_path = r'e:\Project\tennis\csv\players_detail.csv'
atp_path = r'e:\Project\tml_data\ATP_Database.csv'
matches_master_path = r'e:\Project\tennis\csv\matches_master.csv'
matches_25_path = r'e:\Project\tml_data\2025.csv'
matches_26_path = r'e:\Project\tml_data\2026.csv'

df_master = pd.read_csv(players_path)
df_atp = pd.read_csv(atp_path, dtype=str) # Read as string to avoid ID mangling

# Preprocessing for matching
df_master['full_name'] = (df_master['name_first'].fillna('') + ' ' + df_master['name_last'].fillna('')).str.strip().str.lower()
df_master['clean_name'] = df_master['full_name'].str.replace(r'[^a-z ]', '', regex=True)
# Ensure dob is string YYYYMMDD
df_master['dob_str'] = df_master['dob'].fillna(0).astype(int).astype(str).replace('0', '')

df_atp['player_lower'] = df_atp['player'].str.lower().fillna('')
df_atp['clean_name'] = df_atp['player_lower'].str.replace(r'[^a-z ]', '', regex=True)
df_atp['dob_str'] = df_atp['birthdate'].fillna('').str.replace(r'\.0$', '', regex=True) 

print(f"Master players: {len(df_master)}, ATP players: {len(df_atp)}")

mapping = {}
atp_matched_ids = set()

atp_by_name_dob = {}
atp_by_name = {}
for idx, row in df_atp.iterrows():
    name = row['clean_name']
    dob = row['dob_str']
    if (name, dob) not in atp_by_name_dob:
        atp_by_name_dob[(name, dob)] = []
    atp_by_name_dob[(name, dob)].append(row)
    if name not in atp_by_name:
        atp_by_name[name] = []
    atp_by_name[name].append(row)

master_name_counts = df_master['clean_name'].value_counts().to_dict()

# Perform matching
for idx, row in df_master.iterrows():
    old_id = str(row['player_id'])
    name = row['clean_name']
    dob = row['dob_str']
    
    match = None
    
    # Try name + dob match
    if dob and dob != '0' and len(dob) == 8:
        potentials = atp_by_name_dob.get((name, dob), [])
        if len(potentials) == 1:
            match = potentials[0]
            
    # Try name only match if unique in both
    if match is None and name:
        potentials = atp_by_name.get(name, [])
        if len(potentials) == 1:
            if master_name_counts.get(name, 0) == 1:
                match = potentials[0]
                
    if match is not None:
        new_id = str(match['id'])
        mapping[old_id] = new_id
        if old_id.isdigit():
            mapping[int(old_id)] = new_id
        atp_matched_ids.add(new_id)

print(f"Successfully mapped {len(mapping)//2 if '123' in mapping and 123 in mapping else len(mapping)} players to new IDs.")

# Build new players dataframe
new_master_rows = []
for idx, row in df_master.iterrows():
    old_id = str(row['player_id'])
    new_row = row.to_dict()
    
    if old_id in mapping:
        new_id = mapping[old_id]
        new_row['player_id'] = new_id
        # fetch extra cols from ATP
        atp_match = df_atp[df_atp['id'] == new_id].iloc[0]
        new_row['weight'] = atp_match['weight']
        new_row['turnedpro'] = atp_match['turnedpro']
        new_row['birthplace'] = atp_match['birthplace']
        new_row['coaches'] = atp_match['coaches']
        new_row['backhand'] = atp_match['backhand']
        
        # Fill missing basic info if available in ATP
        if pd.isna(new_row.get('height')) or new_row.get('height') == '': 
            new_row['height'] = atp_match['height']
        if pd.isna(new_row.get('hand')) or new_row.get('hand') == '': 
            new_row['hand'] = atp_match['hand']
        if pd.isna(new_row.get('ioc')) or new_row.get('ioc') == '': 
            new_row['ioc'] = atp_match['ioc']
        if pd.isna(new_row.get('dob')) or new_row.get('dob') == '': 
            new_row['dob'] = atp_match['birthdate']
    else:
        new_row['weight'] = np.nan
        new_row['turnedpro'] = np.nan
        new_row['birthplace'] = np.nan
        new_row['coaches'] = np.nan
        new_row['backhand'] = np.nan
        
    new_master_rows.append(new_row)

df_updated_master = pd.DataFrame(new_master_rows)

# Append completely new players from ATP_Database
unmatched_atp = df_atp[~df_atp['id'].isin(atp_matched_ids)]
print(f"Appending {len(unmatched_atp)} new players from ATP Database...")
new_atp_rows = []
for idx, row in unmatched_atp.iterrows():
    parts = str(row['player']).split(' ', 1)
    name_first = parts[0] if len(parts) > 0 else ''
    name_last = parts[1] if len(parts) > 1 else ''
    
    new_row = {
        'player_id': row['id'],
        'name_first': name_first,
        'name_last': name_last,
        'hand': row['hand'],
        'dob': row['birthdate'],
        'ioc': row['ioc'],
        'height': row['height'],
        'wikidata_id': np.nan,
        'image_url': np.nan,
        'image_source': np.nan,
        'weight': row['weight'],
        'turnedpro': row['turnedpro'],
        'birthplace': row['birthplace'],
        'coaches': row['coaches'],
        'backhand': row['backhand']
    }
    new_atp_rows.append(new_row)

if new_atp_rows:
    df_updated_master = pd.concat([df_updated_master, pd.DataFrame(new_atp_rows)], ignore_index=True)

df_updated_master = df_updated_master.drop(columns=['full_name', 'clean_name', 'dob_str'], errors='ignore')

# Force player_id to string to avoid type collisions
df_updated_master['player_id'] = df_updated_master['player_id'].astype(str)

# Sort so that rows WITH an image_url come first
df_updated_master = df_updated_master.sort_values(by=['player_id', 'image_url'], na_position='last')

# Drop any duplicates by player_id to avoid ID collisions, keeping the first occurrence (which now has the image if available)
df_updated_master = df_updated_master.drop_duplicates(subset=['player_id'], keep='first').reset_index(drop=True)

# Save updated players
out_players = r'e:\Project\tennis\csv\players_detail_updated.csv'
df_updated_master.to_csv(out_players, index=False)
print(f"Saved updated players to {out_players}")

print("\n--- STEP 2: UPGRADING MATCHES MASTER ---")
print("Loading matches_master.csv...")
df_matches = pd.read_csv(matches_master_path)

# Apply ID mapping to historical matches
# Convert winner_id and loser_id to string/int for mapping, but keep original type for unmapped
print("Replacing historical IDs (this might take a moment)...")

# mapping dict has both int and string keys for safety
df_matches['winner_id'] = df_matches['winner_id'].map(lambda x: mapping.get(str(x), mapping.get(x, x)))
df_matches['loser_id'] = df_matches['loser_id'].map(lambda x: mapping.get(str(x), mapping.get(x, x)))

# Load 2025 and 2026 matches
print("Loading 25/26 matches...")
df_25 = pd.read_csv(matches_25_path)
df_26 = pd.read_csv(matches_26_path)

# Extract year from tourney_date for new files
def get_year(date_val):
    try:
        return int(str(date_val)[:4])
    except:
        return np.nan

df_25['year'] = df_25['tourney_date'].apply(get_year)
df_26['year'] = df_26['tourney_date'].apply(get_year)

# Drop indoor column as it's not in master
if 'indoor' in df_25.columns: df_25.drop(columns=['indoor'], inplace=True)
if 'indoor' in df_26.columns: df_26.drop(columns=['indoor'], inplace=True)

# Rename stat columns to match master (lowercase)
stat_renames = {
    'w_1stIn': 'w_1stin', 'w_1stWon': 'w_1stwon', 'w_2ndWon': 'w_2ndwon',
    'w_SvGms': 'w_svgms', 'w_bpSaved': 'w_bpsaved', 'w_bpFaced': 'w_bpfaced',
    'l_1stIn': 'l_1stin', 'l_1stWon': 'l_1stwon', 'l_2ndWon': 'l_2ndwon',
    'l_SvGms': 'l_svgms', 'l_bpSaved': 'l_bpsaved', 'l_bpFaced': 'l_bpfaced'
}
df_25.rename(columns=stat_renames, inplace=True)
df_26.rename(columns=stat_renames, inplace=True)

# Combine 25 and 26
df_recent = pd.concat([df_25, df_26], ignore_index=True)

# Ensure columns align perfectly with master
master_cols = list(df_matches.columns)

# Add any missing columns to df_recent and fill with NaN
for col in master_cols:
    if col not in df_recent.columns:
        df_recent[col] = np.nan

# Drop any columns in df_recent that are not in master
df_recent = df_recent[master_cols]

# Append to master
print(f"Appending {len(df_recent)} new matches to master...")
df_matches_updated = pd.concat([df_matches, df_recent], ignore_index=True)

# Save updated matches master
out_matches = r'e:\Project\tennis\csv\matches_master_updated.csv'
print("Saving updated matches master...")
df_matches_updated.to_csv(out_matches, index=False)
print(f"Saved updated matches to {out_matches}")
print("\n--- ALL DONE SUCCESSFULLY ---")
