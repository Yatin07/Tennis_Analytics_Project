import pandas as pd
import numpy as np
from sqlalchemy import create_engine
import xgboost as xgb
from sklearn.metrics import accuracy_score, log_loss
import random

engine = create_engine('postgresql://postgres:admin@localhost:5432/tennis_db')

def fetch_clean_data():
    query = """
    SELECT 
        tourney_date, surface, tourney_level, 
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

def build_features(df):
    features = []
    
    # Trackers
    elo_tracker = {}
    K_FACTOR = 32
    
    for idx, row in df.iterrows():
        # Randomize target
        if random.random() > 0.5:
            p1_id, p1_rank = row['winner_id'], safe_float(row['winner_rank'])
            p2_id, p2_rank = row['loser_id'], safe_float(row['loser_rank'])
            p1_won = 1
        else:
            p1_id, p1_rank = row['loser_id'], safe_float(row['loser_rank'])
            p2_id, p2_rank = row['winner_id'], safe_float(row['winner_rank'])
            p1_won = 0
            
        # Get Current Elo (default 1500)
        p1_elo = elo_tracker.get(p1_id, 1500)
        p2_elo = elo_tracker.get(p2_id, 1500)
        
        feature_row = {
            'tourney_date': row['tourney_date'],
            'p1_rank': p1_rank if not np.isnan(p1_rank) else 9999,
            'p2_rank': p2_rank if not np.isnan(p2_rank) else 9999,
            'p1_elo': p1_elo,
            'p2_elo': p2_elo,
            'target_p1_won': p1_won
        }
        features.append(feature_row)
        
        # Update Elo AFTER extracting features
        p1_exp = expected_score(p1_elo, p2_elo)
        p2_exp = expected_score(p2_elo, p1_elo)
        
        actual_p1 = 1 if p1_won == 1 else 0
        actual_p2 = 1 - actual_p1
        
        elo_tracker[p1_id] = p1_elo + K_FACTOR * (actual_p1 - p1_exp)
        elo_tracker[p2_id] = p2_elo + K_FACTOR * (actual_p2 - p2_exp)
        
    return pd.DataFrame(features)

def evaluate_model():
    df = fetch_clean_data()
    feat_df = build_features(df)
    
    feat_df['year'] = feat_df['tourney_date'].astype(str).str[:4].astype(int)
    
    train_df = feat_df[feat_df['year'] <= 2023].drop(columns=['year', 'tourney_date'])
    val_df = feat_df[feat_df['year'] == 2024].drop(columns=['year', 'tourney_date'])
    test_df = feat_df[feat_df['year'] == 2025].drop(columns=['year', 'tourney_date'])
    
    X_train, y_train = train_df.drop(columns=['target_p1_won']), train_df['target_p1_won']
    X_val, y_val = val_df.drop(columns=['target_p1_won']), val_df['target_p1_won']
    X_test, y_test = test_df.drop(columns=['target_p1_won']), test_df['target_p1_won']
    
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
    
    print(f"Test Accuracy: {acc:.4f} (Baseline was 0.6469)")
    print(f"Test Log Loss: {loss:.4f}")
    
    # Feature Importance
    importance = model.feature_importances_
    feat_imp = pd.DataFrame({'feature': X_train.columns, 'importance': importance})
    print("\nFeature Importances:")
    print(feat_imp.sort_values(by='importance', ascending=False).to_string(index=False))

if __name__ == '__main__':
    evaluate_model()
