import pandas as pd
from sqlalchemy import create_engine
import numpy as np
import warnings
warnings.filterwarnings('ignore')

engine = create_engine('postgresql://postgres:admin@localhost:5432/tennis_db')

def run():
    print("--- 1. NAIVE BASELINE ACCURACY (2026 Test Set) ---")
    # For 2026 matches in the test set (excluding RET/WO/DEF to match test set):
    query_baseline = """
    SELECT winner_rank, loser_rank
    FROM matches
    WHERE tourney_date >= '20260101'
      AND score NOT ILIKE '%%RET%%' 
      AND score NOT ILIKE '%%W/O%%' 
      AND score NOT ILIKE '%%DEF%%'
      AND score NOT ILIKE '%%Def.%%'
      AND winner_rank IS NOT NULL AND winner_rank != ''
      AND loser_rank IS NOT NULL AND loser_rank != ''
    """
    df_base = pd.read_sql(query_baseline, engine)
    
    # Convert to numeric
    df_base['winner_rank'] = pd.to_numeric(df_base['winner_rank'], errors='coerce')
    df_base['loser_rank'] = pd.to_numeric(df_base['loser_rank'], errors='coerce')
    df_base = df_base.dropna()
    
    better_rank_won = (df_base['winner_rank'] < df_base['loser_rank']).sum()
    total_valid = len(df_base)
    baseline_acc = better_rank_won / total_valid if total_valid > 0 else 0
    
    print(f"Total 2026 test matches with valid ranks: {total_valid}")
    print(f"Matches won by player with better (lower) rank: {better_rank_won}")
    print(f"Naive Baseline Accuracy: {baseline_acc * 100:.2f}%\n")
    
    print("--- 2. RANK SOURCE INTEGRITY (2026 Matches) ---")
    query_ranks = """
    SELECT m.tourney_date, m.winner_id, m.winner_rank, m.loser_id, m.loser_rank,
           r1.source as winner_rank_source, r2.source as loser_rank_source
    FROM matches m
    LEFT JOIN rankings_master r1 
      ON m.winner_id = r1.player_id AND m.tourney_date = r1.ranking_date
    LEFT JOIN rankings_master r2
      ON m.loser_id = r2.player_id AND m.tourney_date = r2.ranking_date
    WHERE m.tourney_date >= '20260101'
    """
    df_ranks = pd.read_sql(query_ranks, engine)
    # Check if the ranks in matches table are basically the ones from the reconstructed source
    # We will just see if there's overlap or what the general source in rankings_master is for these dates.
    query_rm_sources = "SELECT ranking_date, source, COUNT(*) FROM rankings_master WHERE ranking_date >= '20260101' GROUP BY 1, 2 ORDER BY 1"
    df_sources = pd.read_sql(query_rm_sources, engine)
    print("Sources available in rankings_master for 2026 dates:")
    print(df_sources.to_string(index=False))
    
    print("\n--- 3. CONFIRMATION OF 2010+ FILTERED DATASET ---")
    query_filtered = """
    SELECT 
        COUNT(*) as total_matches,
        ROUND(AVG(CASE WHEN w_ace IS NOT NULL AND w_ace != '' THEN 1 ELSE 0 END) * 100.0, 2) as w_ace_pct,
        ROUND(AVG(CASE WHEN w_svpt IS NOT NULL AND w_svpt != '' THEN 1 ELSE 0 END) * 100.0, 2) as w_svpt_pct,
        ROUND(AVG(CASE WHEN l_ace IS NOT NULL AND l_ace != '' THEN 1 ELSE 0 END) * 100.0, 2) as l_ace_pct
    FROM matches
    WHERE tourney_date >= '20100101'
      AND score NOT ILIKE '%%RET%%' 
      AND score NOT ILIKE '%%W/O%%' 
      AND score NOT ILIKE '%%DEF%%'
      AND score NOT ILIKE '%%Def.%%'
    """
    df_filt = pd.read_sql(query_filtered, engine)
    print("Filtered 2010-2026 Matches (Excl. RET/WO/DEF):")
    print(f"Total Rows: {df_filt['total_matches'][0]}")
    print(f"w_ace Completeness: {df_filt['w_ace_pct'][0]}%")
    print(f"w_svpt Completeness: {df_filt['w_svpt_pct'][0]}%")
    print(f"l_ace Completeness: {df_filt['l_ace_pct'][0]}%\n")
    
    query_players = """
    WITH ValidMatches AS (
        SELECT winner_id, loser_id
        FROM matches
        WHERE tourney_date >= '20100101'
          AND score NOT ILIKE '%%RET%%' 
          AND score NOT ILIKE '%%W/O%%' 
          AND score NOT ILIKE '%%DEF%%'
          AND score NOT ILIKE '%%Def.%%'
    ),
    PlayerCounts AS (
        SELECT player_id, SUM(cnt) as total_matches
        FROM (
            SELECT winner_id as player_id, COUNT(*) as cnt FROM ValidMatches GROUP BY winner_id
            UNION ALL
            SELECT loser_id as player_id, COUNT(*) as cnt FROM ValidMatches GROUP BY loser_id
        ) sub
        GROUP BY player_id
    )
    SELECT 
        SUM(CASE WHEN total_matches >= 20 THEN 1 ELSE 0 END) as players_20_plus,
        SUM(CASE WHEN total_matches < 20 THEN 1 ELSE 0 END) as players_under_20
    FROM PlayerCounts
    """
    df_p = pd.read_sql(query_players, engine)
    print("Player Match-Count Coverage (strictly within the 2010+ filtered window):")
    print(f"Players with >= 20 matches: {df_p['players_20_plus'][0]}")
    print(f"Players with < 20 matches: {df_p['players_under_20'][0]}")

if __name__ == "__main__":
    run()
