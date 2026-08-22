import pandas as pd
import numpy as np
from sqlalchemy import create_engine
import xgboost as xgb
from sklearn.metrics import accuracy_score, log_loss
from statsmodels.stats.contingency_tables import mcnemar
import random
from collections import defaultdict
import itertools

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
    return pd.read_sql(query, engine)

def safe_float(val):
    try: return float(val) if val != '' and pd.notnull(val) else np.nan
    except: return np.nan

def expected_score(rating_a, rating_b):
    return 1 / (1 + 10 ** ((rating_b - rating_a) / 400))

def get_k_factor(matches_played):
    return 250 / ((matches_played + 5) ** 0.4)

def calc_win_pct(history):
    if not history: return 0.5
    return sum(history) / len(history)

def build_features(df):
    features = []
    elo_overall, elo_surface = {}, {}
    matches_played_overall, matches_played_surface = {}, {}
    history_overall, history_surface = defaultdict(list), defaultdict(list)
    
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
            
        p1_elo = elo_overall.get(p1_id, 1500)
        p2_elo = elo_overall.get(p2_id, 1500)
        p1_surf_elo = elo_surface.get((p1_id, surface), 1500)
        p2_surf_elo = elo_surface.get((p2_id, surface), 1500)
        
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
            'target_p1_won': p1_won
        }
        features.append(feature_row)
        
        actual_p1 = 1 if p1_won == 1 else 0
        actual_p2 = 1 - actual_p1
        
        history_overall[p1_id].append(actual_p1)
        history_overall[p2_id].append(actual_p2)
        history_surface[(p1_id, surface)].append(actual_p1)
        history_surface[(p2_id, surface)].append(actual_p2)
        
        for h in (history_overall[p1_id], history_overall[p2_id], history_surface[(p1_id, surface)], history_surface[(p2_id, surface)]):
            if len(h) > 10: h.pop(0)
            
        p1_m_all = matches_played_overall.get(p1_id, 0)
        p2_m_all = matches_played_overall.get(p2_id, 0)
        elo_overall[p1_id] = p1_elo + get_k_factor(p1_m_all) * (actual_p1 - expected_score(p1_elo, p2_elo))
        elo_overall[p2_id] = p2_elo + get_k_factor(p2_m_all) * (actual_p2 - expected_score(p2_elo, p1_elo))
        matches_played_overall[p1_id] = p1_m_all + 1
        matches_played_overall[p2_id] = p2_m_all + 1
        
        p1_m_surf = matches_played_surface.get((p1_id, surface), 0)
        p2_m_surf = matches_played_surface.get((p2_id, surface), 0)
        elo_surface[(p1_id, surface)] = p1_surf_elo + get_k_factor(p1_m_surf) * (actual_p1 - expected_score(p1_surf_elo, p2_surf_elo))
        elo_surface[(p2_id, surface)] = p2_surf_elo + get_k_factor(p2_m_surf) * (actual_p2 - expected_score(p2_surf_elo, p1_surf_elo))
        matches_played_surface[(p1_id, surface)] = p1_m_surf + 1
        matches_played_surface[(p2_id, surface)] = p2_m_surf + 1
        
    return pd.DataFrame(features)

def run():
    print("Extracting features...")
    df = fetch_clean_data()
    feat_df = build_features(df)
    feat_df['year'] = feat_df['tourney_date'].astype(str).str[:4].astype(int)
    
    # Need to drop rows with rank=9999 for strict comparison to baseline which required valid ranks
    feat_df = feat_df[(feat_df['p1_rank'] < 9999) & (feat_df['p2_rank'] < 9999)].copy()
    
    train_df = feat_df[feat_df['year'] <= 2023]
    val_df = feat_df[feat_df['year'] == 2024]
    test_df = feat_df[feat_df['year'] == 2025]
    
    feature_cols = [
        'p1_rank', 'p2_rank', 'p1_blended_elo', 'p2_blended_elo',
        'p1_recent_win_pct', 'p2_recent_win_pct', 'p1_surface_win_pct', 'p2_surface_win_pct'
    ]
    
    X_train, y_train = train_df[feature_cols], train_df['target_p1_won']
    X_val, y_val = val_df[feature_cols], val_df['target_p1_won']
    X_test, y_test = test_df[feature_cols], test_df['target_p1_won']
    
    print("\n--- 1. McNemar's Test: Naive Baseline vs Current Model ---")
    # Naive Baseline predictions (1 if p1 has lower numerical rank, else 0)
    baseline_preds = (test_df['p1_rank'] < test_df['p2_rank']).astype(int)
    
    # Current Model predictions
    model = xgb.XGBClassifier(n_estimators=300, learning_rate=0.05, max_depth=4, eval_metric='logloss', early_stopping_rounds=20, random_state=42)
    model.fit(X_train, y_train, eval_set=[(X_val, y_val)], verbose=False)
    model_preds = model.predict(X_test)
    
    # McNemar's contingency table
    #           Model Correct | Model Wrong
    # Base Corr |      A      |      B
    # Base Wrng |      C      |      D
    correct_base = (baseline_preds == y_test)
    correct_model = (model_preds == y_test)
    
    table = [[sum(correct_base & correct_model), sum(correct_base & ~correct_model)],
             [sum(~correct_base & correct_model), sum(~correct_base & ~correct_model)]]
    
    result = mcnemar(table, exact=False, correction=True)
    print(f"Baseline Accuracy: {correct_base.mean():.4f}")
    print(f"Current Model Accuracy: {correct_model.mean():.4f}")
    print(f"McNemar's p-value: {result.pvalue:.4f}")
    if result.pvalue < 0.05:
        print("-> The difference IS statistically significant.")
    else:
        print("-> The difference IS NOT statistically significant (could just be noise).")
        
    print("\n--- 2. Hyperparameter Search (Validating on 2024) ---")
    # Grid Search manually to properly use early_stopping against the validation set
    params_grid = {
        'max_depth': [3, 4, 6],
        'learning_rate': [0.01, 0.05, 0.1],
        'n_estimators': [100, 300, 500]
    }
    
    best_loss = float('inf')
    best_params = None
    
    keys, values = zip(*params_grid.items())
    combinations = [dict(zip(keys, v)) for v in itertools.product(*values)]
    
    print(f"Testing {len(combinations)} hyperparameter combinations...")
    
    for i, params in enumerate(combinations):
        clf = xgb.XGBClassifier(**params, eval_metric='logloss', early_stopping_rounds=20, random_state=42)
        clf.fit(X_train, y_train, eval_set=[(X_val, y_val)], verbose=False)
        
        # Evaluate on validation set
        val_probs = clf.predict_proba(X_val)[:, 1]
        loss = log_loss(y_val, val_probs)
        
        if loss < best_loss:
            best_loss = loss
            best_params = params
            
    print(f"\nBest Hyperparameters found: {best_params}")
    print(f"Best Validation Log Loss: {best_loss:.4f}")
    
    print("\n--- 3. Testing Tuned Model on 2025 Test Set ---")
    tuned_model = xgb.XGBClassifier(**best_params, eval_metric='logloss', early_stopping_rounds=20, random_state=42)
    tuned_model.fit(X_train, y_train, eval_set=[(X_val, y_val)], verbose=False)
    
    tuned_preds = tuned_model.predict(X_test)
    tuned_probs = tuned_model.predict_proba(X_test)[:, 1]
    
    tuned_acc = accuracy_score(y_test, tuned_preds)
    tuned_loss = log_loss(y_test, tuned_probs)
    
    print(f"Tuned Test Accuracy: {tuned_acc:.4f}")
    print(f"Tuned Test Log Loss: {tuned_loss:.4f}")
    
if __name__ == '__main__':
    run()
