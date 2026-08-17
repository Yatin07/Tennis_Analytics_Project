import pandas as pd
import xgboost as xgb
from sklearn.metrics import accuracy_score, roc_auc_score, brier_score_loss
import pickle

def load_data(filepath='ml_features.csv'):
    df = pd.read_csv(filepath)
    # Add year column for time-based splitting
    df['year'] = df['tourney_date'].astype(str).str[:4].astype(int)
    return df

def preprocess_features(df):
    # One-Hot Encode Categorical Columns (surface, tourney_level)
    cat_cols = ['surface', 'tourney_level']
    df = pd.get_dummies(df, columns=cat_cols, drop_first=True)
    
    # Drop non-predictive columns
    drop_cols = ['tourney_date', 'p1_id', 'p2_id']
    df = df.drop(columns=drop_cols)
    
    return df

def train_and_evaluate():
    print("Loading features...")
    df = load_data()
    df = preprocess_features(df)
    
    print("Performing Time-Based Split...")
    # Train: 2010 to 2024
    train_df = df[df['year'] <= 2024].drop(columns=['year'])
    # Validate: 2025
    val_df = df[df['year'] == 2025].drop(columns=['year'])
    # Test: 2026 onwards
    test_df = df[df['year'] >= 2026].drop(columns=['year'])
    
    X_train = train_df.drop(columns=['target_p1_won'])
    y_train = train_df['target_p1_won']
    
    X_val = val_df.drop(columns=['target_p1_won'])
    y_val = val_df['target_p1_won']
    
    X_test = test_df.drop(columns=['target_p1_won'])
    y_test = test_df['target_p1_won']
    
    print(f"Training set:   {len(X_train)} matches")
    print(f"Validation set: {len(X_val)} matches")
    print(f"Test set:       {len(X_test)} matches")
    
    # Initialize XGBoost model
    model = xgb.XGBClassifier(
        n_estimators=300,
        learning_rate=0.05,
        max_depth=4,
        objective='binary:logistic',
        eval_metric='logloss',
        early_stopping_rounds=20,
        random_state=42
    )
    
    print("\nTraining XGBoost model...")
    # Train model
    model.fit(
        X_train, y_train,
        eval_set=[(X_val, y_val)],
        verbose=50
    )
    
    print("\nEvaluating on Test Set (2026+)...")
    # Predictions
    y_pred = model.predict(X_test)
    y_prob = model.predict_proba(X_test)[:, 1]
    
    acc = accuracy_score(y_test, y_pred)
    roc_auc = roc_auc_score(y_test, y_prob)
    brier = brier_score_loss(y_test, y_prob)
    
    print("-" * 35)
    print(f"Test Accuracy:    {acc:.4f} (Predicting correct winner)")
    print(f"Test ROC-AUC:     {roc_auc:.4f} (Ability to distinguish wins vs losses)")
    print(f"Test Brier Score: {brier:.4f} (Lower is better, measures confidence)")
    print("-" * 35)
    
    # Feature Importance
    importance = model.feature_importances_
    feat_imp = pd.DataFrame({'feature': X_train.columns, 'importance': importance})
    feat_imp = feat_imp.sort_values(by='importance', ascending=False)
    print("\nTop 5 Most Important Features:")
    print(feat_imp.head(5).to_string(index=False))
    
    # Save Model Artifacts
    model_filename = 'xgb_model.json'
    model.save_model(model_filename)
    
    # Save the exact feature column names so the backend can construct real-time inputs perfectly
    with open('feature_names.pkl', 'wb') as f:
        pickle.dump(X_train.columns.tolist(), f)
        
    print(f"\nModel saved successfully to {model_filename}")
    print("Feature schema saved to feature_names.pkl")

if __name__ == '__main__':
    train_and_evaluate()
