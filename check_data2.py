import pandas as pd
import glob
import os

print("--- 1. MATCHES ROW COUNT CHECK ---")
master_path = r'e:\Project\tennis\csv\matches_master.csv'
df_master = pd.read_csv(master_path, usecols=['tourney_id'])
master_count = len(df_master)
print(f"Total rows in matches_master.csv (1968-2024): {master_count}")

new_data_dir = r'e:\Project\tml_data'
historical_csvs = glob.glob(os.path.join(new_data_dir, '19*.csv')) + [os.path.join(new_data_dir, f'{yr}.csv') for yr in range(2000, 2025)]
new_csvs_recent = [os.path.join(new_data_dir, '2025.csv'), os.path.join(new_data_dir, '2026.csv')]

historical_count = 0
for f in historical_csvs:
    if os.path.exists(f):
        df = pd.read_csv(f, usecols=['tourney_id'])
        historical_count += len(df)
print(f"Total rows in tml_data (1968-2024): {historical_count}")

recent_count = 0
for f in new_csvs_recent:
    if os.path.exists(f):
        df = pd.read_csv(f, usecols=['tourney_id'])
        recent_count += len(df)
print(f"Total rows in tml_data (2025-2026): {recent_count}")
print(f"Sum of historical + recent tml_data: {historical_count + recent_count}")

print("\n--- 2. PLAYERS DETAIL VS ATP DATABASE ---")
players_path = r'e:\Project\tennis\csv\players_detail.csv'
atp_db_path = r'e:\Project\tml_data\ATP_Database.csv'

df_players = pd.read_csv(players_path)
df_atp = pd.read_csv(atp_db_path)

print(f"players_detail.csv length: {len(df_players)}")
print(f"ATP_Database.csv length: {len(df_atp)}")

print("\nColumns in players_detail.csv:")
print(list(df_players.columns))

print("\nColumns in ATP_Database.csv:")
print(list(df_atp.columns))

print("\nSample IDs in players_detail.csv:")
print(df_players['player_id'].head(5).tolist())

print("\nSample IDs in ATP_Database.csv:")
print(df_atp['id'].head(5).tolist())
print(df_atp['id'].tail(5).tolist())
