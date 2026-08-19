# 🎾 ATP Tennis Analytics & Prediction Platform

![React](https://img.shields.io/badge/React-20232A?style=for-the-badge&logo=react&logoColor=61DAFB)
![FastAPI](https://img.shields.io/badge/FastAPI-005571?style=for-the-badge&logo=fastapi)
![PostgreSQL](https://img.shields.io/badge/PostgreSQL-316192?style=for-the-badge&logo=postgresql&logoColor=white)
![XGBoost](https://img.shields.io/badge/XGBoost-17482D?style=for-the-badge)

A full-stack web application and machine learning pipeline that tracks live ATP tennis rankings, visualizes player performance, and predicts future match outcomes using historical momentum and surface-specific statistics.

## ✨ Key Features

* **🌍 Global Rankings Dashboard**: View live player standings, active points, and track the "Biggest Movers" of the week.
* **📈 Player Profiles & Trajectory**: Deep dive into individual players with interactive charts tracking their ranking trajectory over the last 12 months or their entire career.
* **🎯 Granular Performance Matrix**: Analyze a player's true form with surface-specific win rates (Hard, Clay, Grass) and serve/return efficiency metrics (Aces, Break Points Saved, 1st Serve %).
* **🤖 AI Match Predictor (XGBoost)**: Select any two players to simulate a Head-to-Head (H2H) match. The backend dynamically calculates their *current* rolling averages and predicts the exact win probability.

## 🏛️ System Architecture

1. **Frontend (React + Vite)**: 
   - A lightning-fast Single Page Application (SPA) utilizing `react-router-dom` for seamless navigation and `recharts` for dynamic data visualization.
2. **Backend (FastAPI)**: 
   - A highly performant Python API that securely queries the database and formats JSON payloads. Enforces strict CORS policies and robust error fallbacks.
3. **Database (PostgreSQL)**: 
   - A fully relational database containing over 45,000 historical matches. Utilizes strict Primary/Foreign keys to maintain absolute data integrity between Players, Matches, and Rankings.
4. **Machine Learning Pipeline (XGBoost + Pandas)**: 
   - A standalone pipeline that extracts raw box scores, performs time-aware feature engineering (rolling averages, H2H tallies), mitigates target leakage, and trains a predictive gradient boosting model (65.5% test accuracy).

---

## 🚀 Getting Started (Local Development)

### 1. Database Setup
Ensure PostgreSQL is installed locally and running on port `5432`.
Create a database named `tennis_db` and import the historical CSV data using the Python ingestion script:
```bash
python scripts/import_to_postgres.py
```

### 2. Machine Learning Model Training (Optional)
If you wish to retrain the XGBoost prediction model from scratch:
```bash
cd ML
python build_features.py   # Extracts and engineers time-series features
python train_xgboost.py    # Trains model and saves xgb_model.json
```

### 3. Start the Backend API
Navigate to the backend directory, install requirements, and start the Uvicorn server:
```bash
cd Backend
pip install -r requirements.txt
python -m uvicorn main:app --reload
```
*The API will be available at `http://localhost:8000`*

### 4. Start the Frontend Application
Navigate to the frontend directory, install JavaScript dependencies, and start the Vite dev server:
```bash
cd frontend
npm install
npm run dev
```
*The web app will be available at `http://localhost:5173`*

---

## 🧠 ML Feature Engineering Highlights
To achieve highly accurate match predictions, the model relies on dynamic, time-aware features calculated at the exact date of a given match:
* **Target Randomization**: Matches are randomly assigned to `p1` and `p2` to prevent target leakage (so the model doesn't just learn "winner always wins").
* **Rolling Form**: Computes a player's win percentage and serve statistics strictly over their **last 10 matches**.
* **Historical H2H**: Calculates exactly how many times `p1` beat `p2` prior to the match date. 
* **Data Sanitization**: Automatically drops Walkovers (W/O) and Retirements (RET) to prevent noise in the training set.
