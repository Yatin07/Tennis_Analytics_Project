import pandas as pd

df_new = pd.read_csv(r'e:\Project\tennis\csv\players_detail_updated.csv')
dups = df_new[df_new['player_id'].duplicated(keep=False)].sort_values('player_id')
print("Duplicate player_ids in df_new:")
print(dups[['player_id', 'name_first', 'name_last', 'dob', 'image_url']])

df_atp = pd.read_csv(r'e:\Project\tml_data\ATP_Database.csv')
print("\nATP Database duplicated IDs:", df_atp['id'].duplicated().sum())

