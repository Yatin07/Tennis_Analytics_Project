import pandas as pd
import numpy as np
from sqlalchemy import create_engine
import xgboost as xgb
from sklearn.metrics import accuracy_score, log_loss
import random
from collections import defaultdict
import re
from datetime import datetime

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
    games_w = 0
    games_l = 0
    for w, l in matches:
        games_w += int(w)
        games_l += int(l)
    
    total = games_w + games_l
    if total == 0:
        return 1.0 # fallback
    
    # Games won by the winner as a percentage of total games
    win_pct = games_w / total
    
    # Normalize around 1.0 (an average match is ~55% games won by the winner)
    # A 6-0 6-0 win gives win_pct=1.0, multiplier = 1.0 / 0.55 = 1.81x
    # A 7-6 6-7 7-6 win gives win_pct=0.51, multiplier = 0.51 / 0.55 = 0.92x
    return win_pct / 0.55

def calc_win_pct(history):
    if not history: return 0.5
    return sum(history) / len(history)

def build_features(df):
    features = []
    elo_overall, elo_surface = {}, {}
    matches_played_overall, matches_played_surface = {}, {}
    history_overall, history_surface = defaultdict(list), defaultdict(list)
    last_match_date = {}
    
    for idx, row in df.iterrows():
        surface = 'Hard' if row['surface'] == 'Carpet' else row['surface']
        date_str = str(row['tourney_date'])
        current_date = datetime(year=int(date_str[:4]), month=int(date_str[4:6]), day=int(date_str[6:8]))
        
        if random.random() > 0.5:
            p1_id, p1_rank = row['winner_id'], safe_float(row['winner_rank'])
            p2_id, p2_rank = row['loser_id'], safe_float(row['loser_rank'])
            p1_won = 1
        else:
            p1_id, p1_rank = row['loser_id'], safe_float(row['loser_rank'])
            p2_id, p2_rank = row['winner_id'], safe_float(row['winner_rank'])
            p1_won = 0
            
        p1_elo = elo_overall.get(p1_id, 1500)
        p2_elo = elo_overall.get(p2_id, 1500)
        p1_surf_elo = elo_surface.get((p1_id, surface), 1500)
        p2_surf_elo = elo_surface.get((p2_id, surface), 1500)
        
        # Rest Days
        p1_last_date = last_match_date.get(p1_id)
        p2_last_date = last_match_date.get(p2_id)
        
        p1_rest = min((current_date - p1_last_date).days, 180) if p1_last_date else 180
        p2_rest = min((current_date - p2_last_date).days, 180) if p2_last_date else 180
        
        feature_row = {
            'tourney_date': row['tourney_date'],
            'p1_rank': p1_rank if not np.isnan(p1_rank) else 9999,
            'p2_rank': p2_rank if not np.isnan(p2_rank) else 9999,
            'p1_blended_elo': 0.7 * p1_elo + 0.3 * p1_surf_elo,
            'p2_blended_elo': 0.7 * p2_elo + 0.3 * p2_surf_elo,
            'p1_recent_win_pct': calc_win_pct(history_overall[p1_id]),
            'p2_recent_win_pct': calc_win_pct(history_overall[p2_id]),
            'p1_surface_win_pct': calc_win_pct(history_surface[(p1_id, surface)]),
            'p2_surface_win_pct': calc_win_pct(history_surface[(p2_id, surface)]),
            'p1_rest_days': p1_rest,
            'p2_rest_days': p2_rest,
            'target_p1_won': p1_won
        }
        features.append(feature_row)
        
        actual_p1 = 1 if p1_won == 1 else 0
        actual_p2 = 1 - actual_p1
        
        # Margin of Victory Multiplier
        margin_multiplier = parse_margin_multiplier(row['score'])
        
        # Update History & Last Match Date
        history_overall[p1_id].append(actual_p1)
        history_overall[p2_id].append(actual_p2)
        history_surface[(p1_id, surface)].append(actual_p1)
        history_surface[(p2_id, surface)].append(actual_p2)
        
        last_match_date[p1_id] = current_date
        last_match_date[p2_id] = current_date
        
        for h in (history_overall[p1_id], history_overall[p2_id], history_surface[(p1_id, surface)], history_surface[(p2_id, surface)]):
            if len(h) > 10: h.pop(0)
            
        p1_m_all = matches_played_overall.get(p1_id, 0)
        p2_m_all = matches_played_overall.get(p2_id, 0)
        
        # Apply margin_multiplier to the K-factor
        p1_k_all = get_k_factor(p1_m_all) * margin_multiplier
        p2_k_all = get_k_factor(p2_m_all) * margin_multiplier
        
        elo_overall[p1_id] = p1_elo + p1_k_all * (actual_p1 - expected_score(p1_elo, p2_elo))
        elo_overall[p2_id] = p2_elo + p2_k_all * (actual_p2 - expected_score(p2_elo, p1_elo))
        matches_played_overall[p1_id] = p1_m_all + 1
        matches_played_overall[p2_id] = p2_m_all + 1
        
        p1_m_surf = matches_played_surface.get((p1_id, surface), 0)
        p2_m_surf = matches_played_surface.get((p2_id, surface), 0)
        
        p1_k_surf = get_k_factor(p1_m_surf) * margin_multiplier
        p2_k_surf = get_k_factor(p2_m_surf) * margin_multiplier
        
        elo_surface[(p1_id, surface)] = p1_surf_elo + p1_k_surf * (actual_p1 - expected_score(p1_surf_elo, p2_surf_elo))
        elo_surface[(p2_id, surface)] = p2_surf_elo + p2_k_surf * (actual_p2 - expected_score(p2_surf_elo, p1_surf_elo))
        matches_played_surface[(p1_id, surface)] = p1_m_surf + 1
        matches_played_surface[(p2_id, surface)] = p2_m_surf + 1
        
    return pd.DataFrame(features)

def train_and_eval(train_df, val_df, test_df, feature_cols, name):
    print(f"\n--- Model: {name} ---")
    X_train, y_train = train_df[feature_cols], train_df['target_p1_won']
    X_val, y_val = val_df[feature_cols], val_df['target_p1_won']
    X_test, y_test = test_df[feature_cols], test_df['target_p1_won']
    
    # Original Hyperparameters (max_depth=4, lr=0.05, n_estimators=300)
    model = xgb.XGBClassifier(
        n_estimators=300,
        learning_rate=0.05,
        max_depth=4,
        eval_metric='logloss',
        early_stopping_rounds=20,
        random_state=42
    )
    
    model.fit(X_train, y_train, eval_set=[(X_val, y_val)], verbose=False)
    
    y_pred = model.predict(X_test)
    y_prob = model.predict_proba(X_test)[:, 1]
    
    acc = accuracy_score(y_test, y_pred)
    loss = log_loss(y_test, y_prob)
    
    print(f"Test Accuracy: {acc:.4f} (Baseline: 0.6469)")
    print(f"Test Log Loss: {loss:.4f} (Reference Log Loss: 0.693)")
    
    importance = model.feature_importances_
    feat_imp = pd.DataFrame({'feature': feature_cols, 'importance': importance})
    print("Feature Importances:")
    print(feat_imp.sort_values(by='importance', ascending=False).to_string(index=False))

def run():
    print("Extracting features (Margin of Victory Elo + Rest Days)...")
    df = fetch_clean_data()
    feat_df = build_features(df)
    feat_df['year'] = feat_df['tourney_date'].astype(str).str[:4].astype(int)
    
    feat_df = feat_df[(feat_df['p1_rank'] < 9999) & (feat_df['p2_rank'] < 9999)].copy()
    
    train_df = feat_df[feat_df['year'] <= 2023]
    val_df = feat_df[feat_df['year'] == 2024]
    test_df = feat_df[feat_df['year'] == 2025]
    
    # Model 1: Margin of Victory Elo (excluding rest days)
    cols_1 = [
        'p1_rank', 'p2_rank', 'p1_blended_elo', 'p2_blended_elo',
        'p1_recent_win_pct', 'p2_recent_win_pct', 'p1_surface_win_pct', 'p2_surface_win_pct'
    ]
    train_and_eval(train_df, val_df, test_df, cols_1, "Margin of Victory Elo + Win%")
    
    # Model 2: Margin Elo + Win% + Rest Days
    cols_2 = cols_1 + ['p1_rest_days', 'p2_rest_days']
    train_and_eval(train_df, val_df, test_df, cols_2, "Margin Elo + Win% + Rest Days")

if __name__ == '__main__':
    run()
