import pandas as pd
from sqlalchemy import create_engine
import os

def main():
    file_2025 = r"TML-Rankings-Database\TML Rankings\2025.csv"
    file_2026 = r"TML-Rankings-Database\TML Rankings\2026.csv"
    
    df25 = pd.read_csv(file_2025, low_memory=False)
    df26 = pd.read_csv(file_2026, low_memory=False)
    
    df25 = df25[df25[df25.columns[0]] != df25.columns[0]]
    df26 = df26[df26[df26.columns[0]] != df26.columns[0]]
    
    combined = pd.concat([df25, df26], ignore_index=True)
    combined.columns = [c.strip().lower() for c in combined.columns]
    
    # We also want to know their highest rank to see if they are important
    combined['rank'] = pd.to_numeric(combined['rank'], errors='coerce')
    player_stats = combined.groupby('name').agg(
        highest_rank=('rank', 'min'),
        appearances=('date', 'count')
    ).reset_index()
    
    engine = create_engine("postgresql://postgres:admin@localhost:5432/tennis_db")
    with engine.connect() as conn:
        players_db = pd.read_sql("SELECT player_id, name_first, name_last FROM players", conn)
        players_db['full_name'] = players_db['name_first'] + ' ' + players_db['name_last']
        
        merged = pd.merge(player_stats, players_db, left_on='name', right_on='full_name', how='left')
        missing = merged[merged['player_id'].isna()].copy()
        
        missing = missing.sort_values('highest_rank')
        missing.to_csv("missing_players_report.csv", index=False)
        print("Generated 'missing_players_report.csv'")
        
        print("\nTop 20 missing players by highest rank:")
        print(missing[['name', 'highest_rank', 'appearances']].head(20))

if __name__ == "__main__":
    main()
