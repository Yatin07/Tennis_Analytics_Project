import pandas as pd
import numpy as np
from sqlalchemy import create_engine
import xgboost as xgb
import random
from collections import defaultdict
import re
from datetime import datetime
import pickle

engine = create_engine('postgresql://postgres:admin@localhost:5432/tennis_db')

def fetch_clean_data():
    query = """
    SELECT 
        tourney_date, surface, score,
        winner_id, winner_rank, loser_id, loser_rank
    FROM matches
    WHERE tourney_date >= '20100101' AND tourney_date < '20260101'
      AND score NOT ILIKE '%%RET%%' 
      AND score NOT ILIKE '%%W/O%%' 
      AND score NOT ILIKE '%%DEF%%'
      AND score NOT ILIKE '%%Def.%%'
    ORDER BY tourney_date ASC
    """
    return pd.read_sql(query, engine)

def safe_float(val):
    try: return float(val) if val != '' and pd.notnull(val) else np.nan
    except: return np.nan

def expected_score(rating_a, rating_b):
    return 1 / (1 + 10 ** ((rating_b - rating_a) / 400))

def get_k_factor(matches_played):
    return 250 / ((matches_played + 5) ** 0.4)

def parse_margin_multiplier(score_str):
    matches = re.findall(r'(\d+)-(\d+)', str(score_str))
    games_w, games_l = 0, 0
    for w, l in matches:
        games_w += int(w)
        games_l += int(l)
    total = games_w + games_l
    if total == 0: return 1.0
    return (games_w / total) / 0.55

def build_features(df):
    elo_overall, elo_surface = {}, {}
    matches_played_overall, matches_played_surface = {}, {}
    history_overall, history_surface = defaultdict(list), defaultdict(list)
    latest_rank = {}
    
    for idx, row in df.iterrows():
        surface = 'Hard' if row['surface'] == 'Carpet' else row['surface']
        
        winner_id, winner_rank = row['winner_id'], safe_float(row['winner_rank'])
        loser_id, loser_rank = row['loser_id'], safe_float(row['loser_rank'])
        
        if not np.isnan(winner_rank): latest_rank[winner_id] = winner_rank
        if not np.isnan(loser_rank): latest_rank[loser_id] = loser_rank

        actual_w = 1
        actual_l = 0
        
        margin_multiplier = parse_margin_multiplier(row['score'])
        
        history_overall[winner_id].append(1)
        history_overall[loser_id].append(0)
        history_surface[(winner_id, surface)].append(1)
        history_surface[(loser_id, surface)].append(0)
        
        for h in (history_overall[winner_id], history_overall[loser_id], history_surface[(winner_id, surface)], history_surface[(loser_id, surface)]):
            if len(h) > 10: h.pop(0)
            
        w_elo = elo_overall.get(winner_id, 1500)
        l_elo = elo_overall.get(loser_id, 1500)
        w_m_all = matches_played_overall.get(winner_id, 0)
        l_m_all = matches_played_overall.get(loser_id, 0)
        
        w_k_all = get_k_factor(w_m_all) * margin_multiplier
        l_k_all = get_k_factor(l_m_all) * margin_multiplier
        
        elo_overall[winner_id] = w_elo + w_k_all * (1 - expected_score(w_elo, l_elo))
        elo_overall[loser_id] = l_elo + l_k_all * (0 - expected_score(l_elo, w_elo))
        matches_played_overall[winner_id] = w_m_all + 1
        matches_played_overall[loser_id] = l_m_all + 1
        
        w_surf_elo = elo_surface.get((winner_id, surface), 1500)
        l_surf_elo = elo_surface.get((loser_id, surface), 1500)
        w_m_surf = matches_played_surface.get((winner_id, surface), 0)
        l_m_surf = matches_played_surface.get((loser_id, surface), 0)
        
        w_k_surf = get_k_factor(w_m_surf) * margin_multiplier
        l_k_surf = get_k_factor(l_m_surf) * margin_multiplier
        
        elo_surface[(winner_id, surface)] = w_surf_elo + w_k_surf * (1 - expected_score(w_surf_elo, l_surf_elo))
        elo_surface[(loser_id, surface)] = l_surf_elo + l_k_surf * (0 - expected_score(l_surf_elo, w_surf_elo))
        matches_played_surface[(winner_id, surface)] = w_m_surf + 1
        matches_played_surface[(loser_id, surface)] = l_m_surf + 1
        
    return {
        'elo_overall': elo_overall,
        'elo_surface': elo_surface,
        'history_overall': dict(history_overall),
        'history_surface': dict(history_surface),
        'latest_rank': latest_rank
    }

def run():
    print("Building Current Player States...")
    df = fetch_clean_data()
    states = build_features(df)
    
    with open('current_player_states.pkl', 'wb') as f:
        pickle.dump(states, f)
        
    print("Saved 'current_player_states.pkl'!")

if __name__ == '__main__':
    run()
