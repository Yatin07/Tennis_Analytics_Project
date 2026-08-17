# 🎾 Tennis Match Prediction Model (XGBoost)

## 📌 Current State & Data Readiness
Based on our recent data audit, we have a highly robust dataset in PostgreSQL:
* **Rich Data Window**: Stats are reliably populated (>92%) from the 2010s onward. Missing rank data is minimal (< 2%) in the modern era.
* **Volume**: We have ~198,000 historical matches for training, and ~1,267 recent matches (on or after Jan 26, 2026) for out-of-sample testing.
* **Player Coverage**: Nearly 1,900 distinct players have 20+ career matches, providing a solid foundation for calculating rolling performance metrics.

## ⚠️ What We Are Lacking
Before we can feed data into an XGBoost model, we need to bridge the gap between "raw box scores" and "predictive features". An ML model cannot learn from just `winner_id` and `loser_id`; it needs to know the *context* of the players at the exact moment they step onto the court.

Currently, we are missing:
1. **Target Variable Definition**: Defining `player_1` and `player_2` symmetrically. Raw data only has `winner` and `loser`, which causes target leakage if not randomized.
2. **Feature Engineering Pipeline**: 
   - **Rolling Averages**: Calculating a player's form over their last 10-20 matches (e.g., recent win %, recent ace/double-fault ratio, recent break points saved).
   - **Surface Specificity**: A player's historical win rate specifically on the upcoming match's surface (Clay, Hard, Grass).
   - **Head-to-Head (H2H)**: The historical win ratio between the two specific players prior to the match date.
   - **Fatigue/Rest**: Days since the player's last match.
3. **Data Cleaning**: Filtering out walkovers (W/O), retirements (RET), and defaults (DEF) from the training set, as they are not true reflections of match performance.
4. **Model Architecture**: The actual Python scripts to train, tune (hyperparameters), and export (`.pkl` or `.json`) the XGBoost model.

## 🚀 Action Plan & Next Steps

### Step 1: Feature Engineering (SQL + Python)
*   Create a script (`build_features.py`) that extracts matches from PostgreSQL, randomizes Player A / Player B to create a binary target variable (`player_a_won`: 1 or 0), and computes rolling averages for both players *strictly using data prior to the match date*.

### Step 2: Data Preprocessing & Splitting
*   Filter out anomalous scores (`%RET%`, `%W/O%`).
*   Handle missing values (impute missing ranks or drop rows depending on the era).
*   Perform a **Time-Based Split**: 
    *   *Train*: Matches from 2010 to 2024.
    *   *Validate*: Matches from 2025.
    *   *Test*: Matches from Jan 26, 2026 onwards.

### Step 3: Model Training
*   Write `train_xgboost.py` to ingest the engineered features.
*   Train the XGBoost classifier.
*   Evaluate performance (Accuracy, ROC-AUC, Log Loss/Brier Score for probability calibration).
*   Save the model artifact.

### Step 4: Backend Integration
*   Load the saved XGBoost model into `Backend/main.py`.
*   Create a `/predict` endpoint that takes two `player_id`s, calculates their *current* features on the fly, and returns a win probability for the frontend UI.
