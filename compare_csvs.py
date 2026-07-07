import pandas as pd

master_path = r'e:\Project\tennis\csv\matches_master.csv'
new_path = r'e:\Project\tml_data\2025.csv'

df_master = pd.read_csv(master_path, nrows=5)
df_new = pd.read_csv(new_path, nrows=5)

print("=== MASTER COLUMNS ===")
print(list(df_master.columns))
print("\n=== NEW 2025 COLUMNS ===")
print(list(df_new.columns))

print("\n=== IDs in MASTER ===")
print(df_master[['winner_id', 'winner_name', 'loser_id', 'loser_name']].head(2))

print("\n=== IDs in NEW ===")
print(df_new[['winner_id', 'winner_name', 'loser_id', 'loser_name']].head(2))
