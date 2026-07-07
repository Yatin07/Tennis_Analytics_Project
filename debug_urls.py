import pandas as pd

df_old = pd.read_csv(r'e:\Project\tennis\csv\players_detail.csv', dtype={'player_id': str})
df_new = pd.read_csv(r'e:\Project\tennis\csv\players_detail_updated.csv', dtype={'player_id': str})

print("Duplicate IDs in new:")
print(df_new[df_new['player_id'].duplicated(keep=False)][['player_id', 'name_first', 'name_last', 'image_url']].sort_values('player_id'))

old_urls = set(df_old['image_url'].dropna())
new_urls = set(df_new['image_url'].dropna())
diff = old_urls - new_urls
print("Lost URLs:")
print(diff)

# Find the old players with these URLs
lost_players = df_old[df_old['image_url'].isin(diff)]
print("\nOld players who lost URLs:")
print(lost_players[['player_id', 'name_first', 'name_last', 'image_url']])

# See what happened to them in df_new
for idx, row in lost_players.iterrows():
    print("\nLooking for:", row['name_first'], row['name_last'])
    print(df_new[(df_new['name_first'] == row['name_first']) & (df_new['name_last'] == row['name_last'])][['player_id', 'name_first', 'name_last', 'image_url']])

