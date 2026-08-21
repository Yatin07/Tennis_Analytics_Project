import pandas as pd
from sqlalchemy import create_engine
import numpy as np
import warnings
warnings.filterwarnings('ignore')

engine = create_engine('postgresql://postgres:admin@localhost:5432/tennis_db')

def run():
    print("--- STEP 1: SHIFT THE WINDOW & CONFIRM COUNTS ---")
    
    # 1. Fetch clean matches from 2010 to 2025
    query_matches = """
    SELECT 
        tourney_date, 
        winner_id, winner_rank, 
        loser_id, loser_rank
    FROM matches
    WHERE tourney_date >= '20100101' AND tourney_date < '20260101'
      AND score NOT ILIKE '%%RET%%' 
      AND score NOT ILIKE '%%W/O%%' 
      AND score NOT ILIKE '%%DEF%%'
      AND score NOT ILIKE '%%Def.%%'
    """
    df = pd.read_sql(query_matches, engine)
    df['year'] = df['tourney_date'].astype(str).str[:4].astype(int)
    
    train_df = df[df['year'] <= 2023]
    val_df = df[df['year'] == 2024]
    test_df = df[df['year'] == 2025]
    
    print(f"Train Set (2010-2023) Row Count: {len(train_df)}")
    print(f"Validation Set (2024) Row Count: {len(val_df)}")
    print(f"Test Set (2025) Row Count:       {len(test_df)}")
    
    print("\n--- STEP 1b: CONFIRM RANK SOURCE INTEGRITY FOR 2025 TEST SET ---")
    # Verify sources for 2025 matches
    query_ranks = """
    SELECT m.tourney_date,
           r1.source as winner_rank_source, 
           r2.source as loser_rank_source
    FROM matches m
    LEFT JOIN rankings_master r1 
      ON m.winner_id = r1.player_id AND m.tourney_date = r1.ranking_date
    LEFT JOIN rankings_master r2
      ON m.loser_id = r2.player_id AND m.tourney_date = r2.ranking_date
    WHERE m.tourney_date >= '20250101' AND m.tourney_date < '20260101'
      AND m.score NOT ILIKE '%%RET%%' 
      AND m.score NOT ILIKE '%%W/O%%' 
      AND m.score NOT ILIKE '%%DEF%%'
      AND m.score NOT ILIKE '%%Def.%%'
    """
    df_ranks = pd.read_sql(query_ranks, engine)
    
    # We want to confirm ZERO rows rely on reconstructed_from_matches
    leak_w = (df_ranks['winner_rank_source'] == 'reconstructed_from_matches').sum()
    leak_l = (df_ranks['loser_rank_source'] == 'reconstructed_from_matches').sum()
    
    print(f"Number of 2025 Test Set winner ranks from reconstructed source: {leak_w}")
    print(f"Number of 2025 Test Set loser ranks from reconstructed source:  {leak_l}")
    if leak_w == 0 and leak_l == 0:
        print("VERIFIED: 100% of 2025 Test Set ranks are clean (no reconstructed data).")
    else:
        print("WARNING: Leaked ranks detected in the 2025 Test Set.")

    print("\n--- STEP 2: RE-ESTABLISH NAIVE BASELINE ON 2025 TEST SET ---")
    # Drop rows without valid ranks
    test_df_clean = test_df.copy()
    test_df_clean['winner_rank'] = pd.to_numeric(test_df_clean['winner_rank'], errors='coerce')
    test_df_clean['loser_rank'] = pd.to_numeric(test_df_clean['loser_rank'], errors='coerce')
    test_df_clean = test_df_clean.dropna(subset=['winner_rank', 'loser_rank'])
    
    total_valid = len(test_df_clean)
    better_rank_won = (test_df_clean['winner_rank'] < test_df_clean['loser_rank']).sum()
    baseline_acc = better_rank_won / total_valid if total_valid > 0 else 0
    
    print(f"Total 2025 Test matches with valid ranks: {total_valid}")
    print(f"Matches won by player with better (lower) rank: {better_rank_won}")
    print(f"Naive Baseline Accuracy (2025 Test Set): {baseline_acc * 100:.2f}%")

if __name__ == "__main__":
    run()
