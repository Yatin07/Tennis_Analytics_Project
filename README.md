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
* **🤖 AI Match Predictor (XGBoost + MoV Elo)**: Select any two players and a court surface (Hard, Clay, Grass) to simulate a match. The backend dynamically retrieves their live Margin-of-Victory blended Elo ratings and rolling win percentages to output calibrated win probabilities with visual gradient indicators.

## 🏛️ System Architecture

1. **Frontend (React + Vite)**: 
   - A modern Single Page Application (SPA) built with React 19, `react-router-dom` v7 for routing, and `recharts` for charts. Includes Global Rankings, Player Trajectory Profiles, Performance Analysis, and Match Predictor.
2. **Backend (FastAPI)**: 
   - A high-performance Python API that connects to PostgreSQL via SQLAlchemy. Serves endpoints for dashboard KPIs, rankings, player profiles, surface matrix stats, and real-time ML match predictions (`/api/predict`).
3. **Database (PostgreSQL)**: 
   - A relational database containing ~199,460 historical ATP matches and ~67,239 player records. Utilizes strict Primary and Foreign Keys between Players, Matches, and Rankings.
4. **Machine Learning Pipeline (XGBoost + Margin-of-Victory Elo)**: 
   - An advanced pipeline that calculates chronological Elo ratings with Kovalchik decreasing K-factors, weighted by game Margin-of-Victory, surface-blended Elo (0.7 overall + 0.3 surface), and 10-match rolling form. Evaluated on the clean 2025 Test Set (64.99% accuracy, 0.6177 Log Loss, 0.7126 ROC-AUC).

---

## 🚀 Getting Started (Local Development)

### 1. Database Setup
Ensure PostgreSQL is installed locally and running on port `5432`.
Create a database named `tennis_db` and verify or import the historical data:
```bash
python scripts/import_to_postgres.py
```

### 2. Machine Learning Pipeline (Optional Retraining)
To retrain the final Margin-of-Victory Elo XGBoost model and export the live player states:
```bash
python step5_final_model.py       # Trains model and validates on 2025 test set
python extract_player_states.py   # Generates current_player_states.pkl for FastAPI
```

### 3. Start the Backend API
Navigate to the `Backend` directory and start the Uvicorn server:
```bash
cd Backend
pip install -r requirements.txt
python -m uvicorn main:app --reload --port 8000
```
*The API will be available at `http://localhost:8000` (Interactive docs at `http://localhost:8000/docs`)*

### 4. Start the Frontend Application
Navigate to the `Frontend` directory, install dependencies, and start the Vite development server:
```bash
cd Frontend
npm install
npm run dev
```
*The web app will be available at `http://localhost:5173`*
*The web app will be available at `http://localhost:5173`*

---

## 🧠 ML Feature Engineering Highlights
To achieve highly accurate match predictions, the model relies on dynamic, time-aware features calculated at the exact date of a given match:
* **Target Randomization**: Matches are randomly assigned to `p1` and `p2` to prevent target leakage (so the model doesn't just learn "winner always wins").
* **Rolling Form**: Computes a player's win percentage and serve statistics strictly over their **last 10 matches**.
* **Historical H2H**: Calculates exactly how many times `p1` beat `p2` prior to the match date. 
* **Data Sanitization**: Automatically drops Walkovers (W/O) and Retirements (RET) to prevent noise in the training set.
