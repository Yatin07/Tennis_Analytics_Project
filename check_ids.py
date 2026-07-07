import pandas as pd

file_1968 = r'e:\Project\tml_data\1968.csv'
df_1968 = pd.read_csv(file_1968, nrows=5)
print("1968 IDs:", df_1968[['winner_id', 'loser_id']].head(2).values)

file_2025 = r'e:\Project\tml_data\2025.csv'
df_2025 = pd.read_csv(file_2025, nrows=5)
print("2025 IDs:", df_2025[['winner_id', 'loser_id']].head(2).values)

file_atp_db = r'e:\Project\tml_data\ATP_Database.csv'
df_atp = pd.read_csv(file_atp_db, nrows=5)
print("\nATP Database head:")
print(df_atp.head(2))

master_match = r'e:\Project\tennis\csv\matches_master.csv'
df_master = pd.read_csv(master_match, nrows=5)
print("\nMaster Matches 1968-ish? IDs:")
print(df_master[['winner_id', 'loser_id']].head(2).values)
