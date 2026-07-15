import pandas as pd
import io
import traceback
from sqlalchemy import create_engine, text

def read_local_csv(filepath):
    # Read the markdown file, skip the header lines added by read_url_content
    with open(filepath, 'r', encoding='utf-8') as f:
        lines = f.readlines()
        
    # Find the line that starts with 'date,rank,name,id,points'
    csv_start = 0
    for i, line in enumerate(lines):
        if line.strip().startswith('date,rank'):
            csv_start = i
            break
            
    csv_str = "".join(lines[csv_start:])
    return pd.read_csv(io.StringIO(csv_str), low_memory=False)

def main():
    print("--- 1 & 2. Loading TML Rankings ---")
    file_2025 = r"C:\Users\yatin\.gemini\antigravity-ide\brain\a0c5fce5-3643-4537-9d1e-574966be6e98\.system_generated\steps\1196\content.md"
    file_2026 = r"C:\Users\yatin\.gemini\antigravity-ide\brain\a0c5fce5-3643-4537-9d1e-574966be6e98\.system_generated\steps\1189\content.md"
    
    dfs = {
        "2025": read_local_csv(file_2025),
        "2026": read_local_csv(file_2026)
    }
    
    for year, df in dfs.items():
        print(f"[{year}] Original rows: {len(df)}")
        print(f"[{year}] Columns: {list(df.columns)}")

    # 3. CRITICAL DATA CLEANING
    print("\n--- 3. Cleaning Stray Headers ---")
    for year, df in dfs.items():
        initial_count = len(df)
        stray_mask = df['date'] == 'date'
        stray_count = stray_mask.sum()
        df = df[~stray_mask].copy()
        
        final_count = len(df)
        print(f"[{year}] Removed {stray_count} stray header rows. Row count dropped from {initial_count} to {final_count}.")
        dfs[year] = df

    # 4. Parse columns
    print("\n--- 4. Parsing Columns ---")
    combined_df = pd.DataFrame()
    for year, df in dfs.items():
        df.columns = [c.strip().lower() for c in df.columns]
        
        col_map = {
            'date': 'ranking_date',
            'rank': 'rank_position',
            'name': 'name',
            'id': 'player_id_tml',
            'points': 'ranking_points'
        }
        
        df = df.rename(columns=col_map)
        
        # Convert types
        df['ranking_date'] = pd.to_datetime(df['ranking_date'], format='%Y%m%d', errors='coerce')
        df['rank_position'] = pd.to_numeric(df['rank_position'], errors='coerce')
        df['ranking_points'] = pd.to_numeric(df['ranking_points'], errors='coerce')
        
        combined_df = pd.concat([combined_df, df], ignore_index=True)

    # 5. Validate unique dates
    print("\n--- 5. Validate Dates ---")
    for year, df in dfs.items():
        dates = pd.to_datetime(df['date'], format='%Y%m%d', errors='coerce').dropna().unique()
        dates = sorted(dates)
        if len(dates) > 0:
            print(f"[{year}] Unique dates: {len(dates)}")
            print(f"[{year}] Date range: {pd.to_datetime(dates[0]).strftime('%Y-%m-%d')} to {pd.to_datetime(dates[-1]).strftime('%Y-%m-%d')}")
        else:
            print(f"[{year}] No valid dates found.")

    # 6. Cross-check tie behavior
    print("\n--- 6. Cross-check Tie Behavior ---")
    test_date = combined_df['ranking_date'].dropna().iloc[0]
    df_date = combined_df[combined_df['ranking_date'] == test_date]
    dup_ranks = df_date[df_date.duplicated(subset=['rank_position'], keep=False)]
    
    if not dup_ranks.empty:
        pts_variance = dup_ranks.groupby('rank_position')['ranking_points'].nunique()
        inconsistent = pts_variance[pts_variance > 1]
        if not inconsistent.empty:
            print(f"BROKEN TIES DETECTED on {test_date.strftime('%Y-%m-%d')}:")
            print(inconsistent)
        else:
            print(f"Tie check passed on {test_date.strftime('%Y-%m-%d')} (Tied ranks have identical points).")
    else:
        print(f"No ties found on {test_date.strftime('%Y-%m-%d')}.")

    # 7. Match player identity
    print("\n--- 7. Match Player Identity ---")
    try:
        engine = create_engine("postgresql://postgres:admin@localhost:5432/tennis_db")
        with engine.connect() as conn:
            players_db = pd.read_sql("SELECT player_id as db_id, name_first, name_last FROM players", conn)
            
            # Normalize names to match TML names (First Last)
            # TML names might be "Carlos Alcaraz", existing DB might have "Carlos", "Alcaraz"
            # Note: Sackmann's names are often "First Last", sometimes with suffixes or dashes.
            players_db['full_name'] = players_db['name_first'] + ' ' + players_db['name_last']
            
            # Normalize: lowercase, strip, remove accents (optional, we'll try direct match first)
            unique_tml_players = pd.DataFrame(combined_df['name'].unique(), columns=['name'])
            
            # Basic Left Join
            merged = pd.merge(unique_tml_players, players_db, left_on='name', right_on='full_name', how='left')
            
            missing = merged[merged['db_id'].isna()]
            print(f"Total unique TML players: {len(unique_tml_players)}")
            print(f"Players matched by exact full name: {len(unique_tml_players) - len(missing)}")
            print(f"Players failing to match: {len(missing)}")
            
            if not missing.empty:
                print("\nSample of missing players (needs manual reconciliation):")
                print(missing['name'].head(10).tolist())
    except Exception as e:
        print(f"Database connection or query failed: {e}")
        traceback.print_exc()

if __name__ == "__main__":
    main()
