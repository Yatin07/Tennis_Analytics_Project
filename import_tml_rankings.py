import pandas as pd
from sqlalchemy import create_engine, text
import os

def main():
    print("--- 1 & 2. Loading TML Rankings ---")
    
    # Check if files exist
    file_2025 = r"TML-Rankings-Database\TML Rankings\2025.csv"
    file_2026 = r"TML-Rankings-Database\TML Rankings\2026.csv"
    
    if not os.path.exists(file_2025):
        print(f"ERROR: Cannot find {file_2025}.")
        print("IMPORTANT: Make sure you run:")
        print("git clone https://github.com/Tennismylife/TML-Rankings-Database.git")
        return
        
    dfs = {
        "2025": pd.read_csv(file_2025, low_memory=False),
        "2026": pd.read_csv(file_2026, low_memory=False)
    }
    
    for year, df in dfs.items():
        print(f"[{year}] Original rows: {len(df)}")

    # 3. CRITICAL DATA CLEANING
    print("\n--- 3. Cleaning Stray Headers ---")
    for year, df in dfs.items():
        initial_count = len(df)
        
        # The stray header row mid-file will literally have the column name as its value
        date_col = df.columns[0] 
        stray_mask = df[date_col] == date_col
        stray_count = stray_mask.sum()
        df = df[~stray_mask].copy()
        
        print(f"[{year}] Removed {stray_count} stray header rows. Row count dropped from {initial_count} to {len(df)}.")
        dfs[year] = df

    # 4. Parse columns
    print("\n--- 4. Parsing Columns ---")
    combined_df = pd.DataFrame()
    for year, df in dfs.items():
        df.columns = [c.strip().lower() for c in df.columns]
        
        # Expected TML columns: date, rank, name, id, points
        col_map = {
            'date': 'ranking_date',
            'rank': 'ranking',
            'name': 'name',
            'id': 'player_id_tml',
            'points': 'ranking_points'
        }
        df = df.rename(columns=col_map)
        
        # Convert types safely
        df['ranking_date'] = pd.to_datetime(df['ranking_date'], format='%Y%m%d', errors='coerce')
        df['ranking'] = pd.to_numeric(df['ranking'], errors='coerce')
        df['ranking_points'] = pd.to_numeric(df['ranking_points'], errors='coerce')
        
        combined_df = pd.concat([combined_df, df], ignore_index=True)

    combined_df = combined_df.dropna(subset=['ranking_date'])

    # 5. Validate unique dates
    print("\n--- 5. Validate Dates ---")
    for year in ["2025", "2026"]:
        df_year = combined_df[combined_df['ranking_date'].dt.year == int(year)]
        dates = sorted(df_year['ranking_date'].unique())
        if len(dates) > 0:
            print(f"[{year}] Unique dates: {len(dates)}")
            print(f"[{year}] Date range: {pd.to_datetime(dates[0]).strftime('%Y-%m-%d')} to {pd.to_datetime(dates[-1]).strftime('%Y-%m-%d')}")
        else:
            print(f"[{year}] No valid dates found.")

    # 6. Cross-check tie behavior
    print("\n--- 6. Cross-check Tie Behavior ---")
    test_date = combined_df['ranking_date'].iloc[0]
    df_date = combined_df[combined_df['ranking_date'] == test_date]
    dup_ranks = df_date[df_date.duplicated(subset=['ranking'], keep=False)]
    
    if not dup_ranks.empty:
        pts_variance = dup_ranks.groupby('ranking')['ranking_points'].nunique()
        inconsistent = pts_variance[pts_variance > 1]
        if not inconsistent.empty:
            print(f"BROKEN TIES DETECTED on {test_date.strftime('%Y-%m-%d')}:")
            print(inconsistent)
        else:
            print(f"Tie check passed on {test_date.strftime('%Y-%m-%d')} (Tied ranks have identical points).")
    else:
        print(f"No ties found on {test_date.strftime('%Y-%m-%d')}.")

    # 7. Match player identity
    print("\n--- 7. Match Player Identity & DB Insert ---")
    try:
        engine = create_engine("postgresql://postgres:admin@localhost:5432/tennis_db")
        with engine.connect() as conn:
            players_db = pd.read_sql("SELECT player_id, name_first, name_last FROM players", conn)
            # Combine to match TML "First Last" format
            players_db['full_name'] = players_db['name_first'] + ' ' + players_db['name_last']
            
            # Create a normalized name for robust matching (lowercase, no apostrophes, no hyphens)
            combined_df['match_name'] = combined_df['name'].str.lower().str.replace("'", "", regex=False).str.replace("-", " ", regex=False)
            players_db['match_name'] = players_db['full_name'].str.lower().str.replace("'", "", regex=False).str.replace("-", " ", regex=False)
            
            merged = pd.merge(combined_df, players_db, on='match_name', how='left')
            
            missing = merged[merged['player_id'].isna()]
            missing_names = missing['name'].unique()
            print(f"Total rows to process: {len(combined_df)}")
            print(f"Rows matched to DB players: {len(merged) - len(missing)}")
            print(f"Unique players failing to match: {len(missing_names)}")
            
            if len(missing_names) > 0:
                print("\nSample of missing players (these rows will be skipped for now):")
                print(list(missing_names)[:10])
                
            # 8. Insert into rankings_master
            valid_inserts = merged[merged['player_id'].notna()].copy()
            
            insert_df = pd.DataFrame({
                'ranking_date': valid_inserts['ranking_date'].dt.strftime('%Y%m%d'),
                'player_id': valid_inserts['player_id'],
                'ranking': valid_inserts['ranking'],
                'ranking_points': valid_inserts['ranking_points']
            })
            
            try:
                conn.execute(text("ALTER TABLE rankings_master ADD COLUMN IF NOT EXISTS source VARCHAR"))
                conn.commit()
            except Exception:
                conn.rollback()
                pass
                
            insert_df['source'] = 'tennismylife_official'
            
            dates_tuple = tuple(insert_df['ranking_date'].unique())
            if dates_tuple:
                if len(dates_tuple) == 1:
                    dates_str = f"('{dates_tuple[0]}')"
                else:
                    dates_str = str(dates_tuple)
                
                # Delete existing rows with the exact same dates and source to prevent duplicates if re-run
                conn.execute(text(f"DELETE FROM rankings_master WHERE ranking_date IN {dates_str} AND source = 'tennismylife_official'"))
                conn.commit()
            
            print(f"\nInserting {len(insert_df)} rows into rankings_master...")
            insert_df.to_sql('rankings_master', engine, if_exists='append', index=False)
            
            # 9. Final report
            all_dates = pd.read_sql("SELECT ranking_date FROM rankings_master", conn)
            all_dates['ranking_date'] = pd.to_datetime(all_dates['ranking_date'], format='%Y%m%d', errors='coerce')
            max_date = all_dates['ranking_date'].max()
            
            print("\n--- 9. Final Report ---")
            print(f"Total new weekly snapshots added: {len(dates_tuple)}")
            print(f"Real date range now covered ends at: {max_date.strftime('%Y-%m-%d')}")
            
    except Exception as e:
        print(f"Database connection or query failed: {e}")

if __name__ == "__main__":
    main()
