import pandas as pd
import os

print("Checking atp_rankings_current.csv...")
path = r'e:\Project\tennis\csv\atp_rankings_current.csv'
if os.path.exists(path):
    df = pd.read_csv(path, nrows=5)
    print("Columns:", list(df.columns))
    print(df.head())
    
    # Try to get max date
    try:
        if 'ranking_date' in df.columns:
            date_col = 'ranking_date'
        elif 'date' in df.columns:
            date_col = 'date'
        else:
            date_col = df.columns[0]
            
        df_all = pd.read_csv(path, usecols=[date_col])
        print(f"Max date: {df_all[date_col].max()}")
        print(f"Min date: {df_all[date_col].min()}")
    except Exception as e:
        print("Error getting date:", e)
else:
    print("File not found.")
