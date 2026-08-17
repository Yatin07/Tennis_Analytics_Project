import pandas as pd
import numpy as np
from sqlalchemy import create_engine
import json
from collections import defaultdict
import random

# Database connection
engine = create_engine('postgresql://postgres:admin@localhost:5432/tennis_db')

def fetch_clean_data():
    print("Fetching matches from database (2010 onwards)...")
    # We only take from 2010 onwards because our audit showed 92%+ completeness for stats
    # We filter out Anomalies like RET, W/O, DEF
    query = """
    SELECT 
        tourney_date, surface, tourney_level, 
        winner_id, winner_rank, w_ace, w_svpt, w_1stin, w_bpsaved, w_bpfaced,
        loser_id, loser_rank, l_ace, l_svpt, l_1stin, l_bpsaved, l_bpfaced
    FROM matches
    WHERE tourney_date >= '20100101'
      AND score NOT ILIKE '%%RET%%' 
      AND score NOT ILIKE '%%W/O%%' 
      AND score NOT ILIKE '%%DEF%%'
      AND score NOT ILIKE '%%Def.%%'
    ORDER BY tourney_date ASC
    """
    df = pd.read_sql(query, engine)
    print(f"Fetched {len(df)} clean matches.")
    return df

def safe_float(val):
    try:
        return float(val) if val != '' and pd.notnull(val) else np.nan
    except:
        return np.nan

def build_features(df):
    print("Building rolling features and H2H...")
    
    # Trackers for rolling stats (keyed by player_id)
    # Stores a list of dictionaries for their past matches
    player_history = defaultdict(list)
    
    # Tracker for H2H (keyed by tuple (player_a, player_b) where player_a < player_b alphabetically)
    h2h_tracker = defaultdict(lambda: {'a_wins': 0, 'b_wins': 0})
    
    features = []
    
    for idx, row in df.iterrows():
        # Randomize P1 and P2 to prevent the model from learning "P1 is always the winner"
        if random.random() > 0.5:
            p1_id, p1_rank = row['winner_id'], safe_float(row['winner_rank'])
            p2_id, p2_rank = row['loser_id'], safe_float(row['loser_rank'])
            
            p1_ace, p1_svpt, p1_1stin, p1_bpsaved, p1_bpfaced = safe_float(row['w_ace']), safe_float(row['w_svpt']), safe_float(row['w_1stin']), safe_float(row['w_bpsaved']), safe_float(row['w_bpfaced'])
            p2_ace, p2_svpt, p2_1stin, p2_bpsaved, p2_bpfaced = safe_float(row['l_ace']), safe_float(row['l_svpt']), safe_float(row['l_1stin']), safe_float(row['l_bpsaved']), safe_float(row['l_bpfaced'])
            
            p1_won = 1
        else:
            p1_id, p1_rank = row['loser_id'], safe_float(row['loser_rank'])
            p2_id, p2_rank = row['winner_id'], safe_float(row['winner_rank'])
            
            p1_ace, p1_svpt, p1_1stin, p1_bpsaved, p1_bpfaced = safe_float(row['l_ace']), safe_float(row['l_svpt']), safe_float(row['l_1stin']), safe_float(row['l_bpsaved']), safe_float(row['l_bpfaced'])
            p2_ace, p2_svpt, p2_1stin, p2_bpsaved, p2_bpfaced = safe_float(row['w_ace']), safe_float(row['w_svpt']), safe_float(row['w_1stin']), safe_float(row['w_bpsaved']), safe_float(row['w_bpfaced'])
            
            p1_won = 0

        # Feature Extraction: H2H
        # Always store H2H in alphabetical order to maintain consistency
        if p1_id < p2_id:
            h2h_key = (p1_id, p2_id)
            p1_h2h_wins = h2h_tracker[h2h_key]['a_wins']
            p2_h2h_wins = h2h_tracker[h2h_key]['b_wins']
        else:
            h2h_key = (p2_id, p1_id)
            p1_h2h_wins = h2h_tracker[h2h_key]['b_wins']
            p2_h2h_wins = h2h_tracker[h2h_key]['a_wins']
            
        # Feature Extraction: Rolling Averages (Last 10 matches)
        def get_rolling_stats(pid):
            hist = player_history[pid][-10:] # get last 10 matches
            if len(hist) == 0:
                return {'win_pct': 0.5, 'avg_aces': 0, 'avg_1stin_pct': 0, 'matches_played': 0}
            
            wins = sum([1 for m in hist if m['won'] == 1])
            aces = [m['ace'] for m in hist if not np.isnan(m['ace'])]
            first_in = [(m['1stin']/m['svpt']) for m in hist if not np.isnan(m['1stin']) and not np.isnan(m['svpt']) and m['svpt'] > 0]
            
            return {
                'win_pct': wins / len(hist),
                'avg_aces': np.mean(aces) if aces else 0,
                'avg_1stin_pct': np.mean(first_in) if first_in else 0,
                'matches_played': len(hist)
            }
            
        p1_stats = get_rolling_stats(p1_id)
        p2_stats = get_rolling_stats(p2_id)
        
        # Build the final row
        feature_row = {
            'tourney_date': row['tourney_date'],
            'surface': row['surface'],
            'tourney_level': row['tourney_level'],
            'p1_id': p1_id,
            'p2_id': p2_id,
            'p1_rank': p1_rank if not np.isnan(p1_rank) else 999, # Fill unranked with large number
            'p2_rank': p2_rank if not np.isnan(p2_rank) else 999,
            'p1_h2h_wins': p1_h2h_wins,
            'p2_h2h_wins': p2_h2h_wins,
            'p1_recent_win_pct': p1_stats['win_pct'],
            'p2_recent_win_pct': p2_stats['win_pct'],
            'p1_recent_aces': p1_stats['avg_aces'],
            'p2_recent_aces': p2_stats['avg_aces'],
            'p1_recent_1stin_pct': p1_stats['avg_1stin_pct'],
            'p2_recent_1stin_pct': p2_stats['avg_1stin_pct'],
            'target_p1_won': p1_won
        }
        
        features.append(feature_row)
        
        # POST-MATCH UPDATES (Update trackers AFTER extracting features to avoid target leakage)
        # Update H2H
        if p1_won == 1:
            if p1_id < p2_id: h2h_tracker[h2h_key]['a_wins'] += 1
            else: h2h_tracker[h2h_key]['b_wins'] += 1
        else:
            if p1_id < p2_id: h2h_tracker[h2h_key]['b_wins'] += 1
            else: h2h_tracker[h2h_key]['a_wins'] += 1
            
        # Update Rolling Stats
        player_history[p1_id].append({'won': p1_won, 'ace': p1_ace, 'svpt': p1_svpt, '1stin': p1_1stin})
        player_history[p2_id].append({'won': 1 - p1_won, 'ace': p2_ace, 'svpt': p2_svpt, '1stin': p2_1stin})

    return pd.DataFrame(features)

if __name__ == "__main__":
    raw_df = fetch_clean_data()
    feature_df = build_features(raw_df)
    
    # Save to CSV
    output_path = "ml_features.csv"
    feature_df.to_csv(output_path, index=False)
    print(f"Successfully generated {len(feature_df)} rows of features.")
    print(f"Saved to {output_path}")
    
    print("\nSample Output:")
    print(feature_df.head(5).to_string())
