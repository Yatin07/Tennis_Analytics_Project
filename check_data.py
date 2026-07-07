import pandas as pd

rank_path = r'e:\Project\tennis\csv\rankings_master.csv'
df_rank = pd.read_csv(rank_path, nrows=5)
print("Rankings columns:")
print(df_rank.columns)
print("Rankings head:")
print(df_rank.head())

# Let's get the max date correctly
# Since it might be an int or a string
df_rank_date = pd.read_csv(rank_path, usecols=['ranking_date'])
print("Raw max date:", df_rank_date['ranking_date'].max())
print("Raw min date:", df_rank_date['ranking_date'].min())
