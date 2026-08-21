import pandas as pd
import numpy as np
from sqlalchemy import create_engine
import xgboost as xgb
from sklearn.metrics import accuracy_score, log_loss
import random
from collections import defaultdict

engine = create_engine('postgresql://postgres:admin@localhost:5432/tennis_db')

def fetch_clean_data():
    query = """
    SELECT 
        tourney_date, surface, 
        winner_id, winner_rank, loser_id, loser_rank
    FROM matches
    WHERE tourney_date >= '20100101' AND tourney_date < '20260101'
      AND score NOT ILIKE '%%RET%%' 
      AND score NOT ILIKE '%%W/O%%' 
      AND score NOT ILIKE '%%DEF%%'
      AND score NOT ILIKE '%%Def.%%'
    ORDER BY tourney_date ASC
    """
    df = pd.read_sql(query, engine)
    return df

def safe_float(val):
    try: return float(val) if val != '' and pd.notnull(val) else np.nan
    except: return np.nan

def expected_score(rating_a, rating_b):
    return 1 / (1 + 10 ** ((rating_b - rating_a) / 400))

def get_k_factor(matches_played):
    return 250 / ((matches_played + 5) ** 0.4)

def calc_win_pct(history):
    if not history:
        return 0.5
    return sum(history) / len(history)

def build_features(df):
    features = []
    
    # Elo Trackers
    elo_overall = {}
    elo_surface = {}
    matches_played_overall = {}
    matches_played_surface = {}
    
    # Rolling History Trackers (lists of 1s and 0s)
    history_overall = defaultdict(list)
    history_surface = defaultdict(list)
    
    for idx, row in df.iterrows():
        surface = 'Hard' if row['surface'] == 'Carpet' else row['surface']
        
        if random.random() > 0.5:
            p1_id, p1_rank = row['winner_id'], safe_float(row['winner_rank'])
            p2_id, p2_rank = row['loser_id'], safe_float(row['loser_rank'])
            p1_won = 1
        else:
            p1_id, p1_rank = row['loser_id'], safe_float(row['loser_rank'])
            p2_id, p2_rank = row['winner_id'], safe_float(row['winner_rank'])
            p1_won = 0
            
        # Elo
        p1_elo = elo_overall.get(p1_id, 1500)
        p2_elo = elo_overall.get(p2_id, 1500)
        p1_surf_elo = elo_surface.get((p1_id, surface), 1500)
        p2_surf_elo = elo_surface.get((p2_id, surface), 1500)
        p1_blended = 0.7 * p1_elo + 0.3 * p1_surf_elo
        p2_blended = 0.7 * p2_elo + 0.3 * p2_surf_elo
        
        # Rolling Win %
        p1_hist_all = history_overall[p1_id]
        p2_hist_all = history_overall[p2_id]
        p1_hist_surf = history_surface[(p1_id, surface)]
        p2_hist_surf = history_surface[(p2_id, surface)]
        
        feature_row = {
            'tourney_date': row['tourney_date'],
            'p1_rank': p1_rank if not np.isnan(p1_rank) else 9999,
            'p2_rank': p2_rank if not np.isnan(p2_rank) else 9999,
            'p1_blended_elo': p1_blended,
            'p2_blended_elo': p2_blended,
            'p1_recent_win_pct': calc_win_pct(p1_hist_all),
            'p2_recent_win_pct': calc_win_pct(p2_hist_all),
            'p1_surface_win_pct': calc_win_pct(p1_hist_surf),
            'p2_surface_win_pct': calc_win_pct(p2_hist_surf),
            'target_p1_won': p1_won
        }
        features.append(feature_row)
        
        # Update Trackers
        actual_p1 = 1 if p1_won == 1 else 0
        actual_p2 = 1 - actual_p1
        
        # Update History
        history_overall[p1_id].append(actual_p1)
        history_overall[p2_id].append(actual_p2)
        history_surface[(p1_id, surface)].append(actual_p1)
        history_surface[(p2_id, surface)].append(actual_p2)
        
        # Trim to last 10
        if len(history_overall[p1_id]) > 10: history_overall[p1_id].pop(0)
        if len(history_overall[p2_id]) > 10: history_overall[p2_id].pop(0)
        if len(history_surface[(p1_id, surface)]) > 10: history_surface[(p1_id, surface)].pop(0)
        if len(history_surface[(p2_id, surface)]) > 10: history_surface[(p2_id, surface)].pop(0)
        
        # Update Elo
        p1_m_overall = matches_played_overall.get(p1_id, 0)
        p2_m_overall = matches_played_overall.get(p2_id, 0)
        elo_overall[p1_id] = p1_elo + get_k_factor(p1_m_overall) * (actual_p1 - expected_score(p1_elo, p2_elo))
        elo_overall[p2_id] = p2_elo + get_k_factor(p2_m_overall) * (actual_p2 - expected_score(p2_elo, p1_elo))
        matches_played_overall[p1_id] = p1_m_overall + 1
        matches_played_overall[p2_id] = p2_m_overall + 1
        
        p1_m_surf = matches_played_surface.get((p1_id, surface), 0)
        p2_m_surf = matches_played_surface.get((p2_id, surface), 0)
        elo_surface[(p1_id, surface)] = p1_surf_elo + get_k_factor(p1_m_surf) * (actual_p1 - expected_score(p1_surf_elo, p2_surf_elo))
        elo_surface[(p2_id, surface)] = p2_surf_elo + get_k_factor(p2_m_surf) * (actual_p2 - expected_score(p2_surf_elo, p1_surf_elo))
        matches_played_surface[(p1_id, surface)] = p1_m_surf + 1
        matches_played_surface[(p2_id, surface)] = p2_m_surf + 1
        
    return pd.DataFrame(features)

def run():
    print("Extracting features with Surface-Specific Rolling Win %...")
    df = fetch_clean_data()
    feat_df = build_features(df)
    
    feat_df['year'] = feat_df['tourney_date'].astype(str).str[:4].astype(int)
    
    train_df = feat_df[feat_df['year'] <= 2023]
    val_df = feat_df[feat_df['year'] == 2024]
    test_df = feat_df[feat_df['year'] == 2025]
    
    feature_cols = [
        'p1_rank', 'p2_rank', 'p1_blended_elo', 'p2_blended_elo',
        'p1_recent_win_pct', 'p2_recent_win_pct', 
        'p1_surface_win_pct', 'p2_surface_win_pct'
    ]
    
    X_train, y_train = train_df[feature_cols], train_df['target_p1_won']
    X_val, y_val = val_df[feature_cols], val_df['target_p1_won']
    X_test, y_test = test_df[feature_cols], test_df['target_p1_won']
    
    model = xgb.XGBClassifier(
        n_estimators=300,
        learning_rate=0.05,
        max_depth=4,
        eval_metric='logloss',
        early_stopping_rounds=20,
        random_state=42
    )
    
    print("Training model...")
    model.fit(X_train, y_train, eval_set=[(X_val, y_val)], verbose=False)
    
    y_pred = model.predict(X_test)
    y_prob = model.predict_proba(X_test)[:, 1]
    
    acc = accuracy_score(y_test, y_pred)
    loss = log_loss(y_test, y_prob)
    
    print(f"\nTest Accuracy: {acc:.4f} (Baseline: 0.6469)")
    print(f"Test Log Loss: {loss:.4f}")
    
    importance = model.feature_importances_
    feat_imp = pd.DataFrame({'feature': feature_cols, 'importance': importance})
    print("\nFeature Importances:")
    print(feat_imp.sort_values(by='importance', ascending=False).to_string(index=False))

if __name__ == '__main__':
    run()
