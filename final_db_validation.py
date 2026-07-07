import pandas as pd
import numpy as np

def run_validation():
    print("--- STARTING FINAL DB VALIDATION ---")
    
    # 1. Load Data
    print("Loading players...")
    df_players = pd.read_csv(r'e:\Project\tennis\csv\players_detail_updated.csv', dtype=str)
    
    print("Loading matches...")
    df_matches = pd.read_csv(r'e:\Project\tennis\csv\matches_master_updated.csv', dtype=str)
    
    errors = 0
    
    # 2. Player Validation
    print("\n--- 1. PLAYERS VALIDATION ---")
    total_players = len(df_players)
    print(f"Total Players: {total_players}")
    
    null_ids = df_players['player_id'].isna().sum()
    if null_ids > 0:
        print(f"[ERROR]: Found {null_ids} players with NULL player_id.")
        errors += 1
    else:
        print("[OK] No NULL player_ids.")
        
    dup_ids = df_players['player_id'].duplicated().sum()
    if dup_ids > 0:
        print(f"[ERROR]: Found {dup_ids} duplicate player_ids!")
        errors += 1
    else:
        print("[OK] All player_ids are unique (Primary Key Ready).")
        
    # 3. Match Validation
    print("\n--- 2. MATCHES VALIDATION ---")
    total_matches = len(df_matches)
    print(f"Total Matches: {total_matches}")
    
    null_winners = df_matches['winner_id'].isna().sum()
    null_losers = df_matches['loser_id'].isna().sum()
    if null_winners > 0 or null_losers > 0:
        print(f"[ERROR]: Found matches with NULL winner_id ({null_winners}) or loser_id ({null_losers}).")
        errors += 1
    else:
        print("[OK] No NULL winner_id or loser_id.")
        
    # 4. Foreign Key Validation (The most critical one)
    print("\n--- 3. FOREIGN KEY VALIDATION (MATCHES -> PLAYERS) ---")
    player_id_set = set(df_players['player_id'].dropna())
    
    winner_ids = set(df_matches['winner_id'].dropna())
    loser_ids = set(df_matches['loser_id'].dropna())
    
    missing_winners = winner_ids - player_id_set
    missing_losers = loser_ids - player_id_set
    
    if len(missing_winners) > 0:
        print(f"[ERROR]: {len(missing_winners)} unique winner_ids in matches DO NOT exist in players table!")
        print(f"   Samples: {list(missing_winners)[:5]}")
        errors += 1
    else:
        print("[OK] All winner_ids exist in players table.")
        
    if len(missing_losers) > 0:
        print(f"[ERROR]: {len(missing_losers)} unique loser_ids in matches DO NOT exist in players table!")
        print(f"   Samples: {list(missing_losers)[:5]}")
        errors += 1
    else:
        print("[OK] All loser_ids exist in players table.")
        
    # 5. Conclusion
    print("\n--- FINAL VERDICT ---")
    if errors == 0:
        print("[SUCCESS]: The dataset is fully validated, referentially intact, and ready for Database insertion!")
    else:
        print(f"[FAILED]: Found {errors} validation errors. Fix these before moving to DB.")

if __name__ == '__main__':
    run_validation()
