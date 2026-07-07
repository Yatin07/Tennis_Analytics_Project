import pandas as pd

file_atp_db = r'e:\Project\tml_data\ATP_Database.csv'
df_atp = pd.read_csv(file_atp_db)
print("ATP DB Columns:", df_atp.columns)
print("Sample rows:")
print(df_atp.head(10))

# Try to find a player from the new data
# 'CD85' = Pablo Carreno Busta
carreno = df_atp[df_atp['player'].str.contains('Carreno', na=False, case=False)]
print("\nCarreno in ATP DB:")
print(carreno[['id', 'player']])
