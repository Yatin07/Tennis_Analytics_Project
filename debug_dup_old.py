import pandas as pd
df_old = pd.read_csv(r'e:\Project\tennis\csv\players_detail.csv', dtype={'player_id': str})

print("Bruno Kuzuhara in old:")
print(df_old[(df_old['name_first'] == 'Bruno') & (df_old['name_last'] == 'Kuzuhara')][['player_id', 'dob', 'image_url']])

print("Jakub Mensik in old:")
print(df_old[(df_old['name_first'] == 'Jakub') & (df_old['name_last'] == 'Mensik')][['player_id', 'dob', 'image_url']])
