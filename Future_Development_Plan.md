# 🎾 Tennis ATP Analytics: Future Development & Dashboard Plan

This document captures the strategic plans, website architecture, and highest-impact data visualization fixes for the Tennis ATP project, based on current Power BI schemas and web app architectures.

## 📊 Top 3 Immediate Dashboard Fixes (Power BI)
These fixes utilize data we *already have* in the Power BI schema but are currently unused. They offer high return on investment (ROI).

### Fix 1: Rank Movement Arrows (Page 1)
*   **Action**: Add a green ↑ or red ↓ indicator next to every rank number on Page 1.
*   **Data Source**: Use `IsLatest` and `LatestRankingDate` in the `Fact_rankings_master` table to compare a player's current rank against their previous snapshot.
*   **Impact**: Makes the dashboard feel "live" rather than static.

### Fix 2: Upset Analysis (Page 3)
*   **Action**: Add a new bar chart to answer "Which surface produces the most upsets?" and "Which players cause the most upsets?".
*   **Data Source**: The `is_upset` column exists in `Fact_matches_master` and `Fact_Merge1`.
*   **Impact**: Highly relevant and compelling story for sports analysts.

### Fix 3: Dominant Hand Win Rate (Page 2)
*   **Action**: Create a chart showing left-hander vs. right-hander win rates, broken down by surface (to test the hypothesis that lefties win more on grass).
*   **Data Source**: Join `hand` in `Dim_players_detail` to `Fact_PlayerMatches.is_win`.
*   **Impact**: Huge credibility boost through advanced statistical insights.

---

## 📈 Additional High-Value Insights to Add
*   **Rank Trend Sparklines**: Show a small line chart per player indicating trajectory (rising vs falling) rather than just current rank.
*   **Surface Win % Breakdown**: Explicitly show stats like "Djokovic wins 74% on clay" on the player profile.
*   **Decade Dominance**: Use the `Decade` column in `Fact_rankings_master` to show which countries produced the most top-50 players per decade.
*   **Age vs Peak Rank**: A chart showing which ages produce the highest-ranked players (useful for talent scouting).

---

## 🌐 Web App Architecture Plan (React + FastAPI)
For the custom web application build (React Frontend + FastAPI Backend + PostgreSQL + XGBoost), here is the planned structure:

### Recommended Build Order
1.  **FastAPI Backend**: Initial setup + `/rankings` endpoint.
2.  **Global Page (Frontend)**: KPIs + table.
3.  **Player Page (Frontend)**: Search + charts.
4.  **Head-to-Head & Predict**: Connect the XGBoost ML model.

### FastAPI Endpoints Needed
*   `/rankings`: Top N, filter by country.
*   `/player/{id}`: Profile, stats, and history.
*   `/matches`: Filter by surface, year, player.
*   `/h2h`: Player 1 vs Player 2 win record.
*   `/predict`: ML win probability between two players.
*   `/stats/surface`: Wins per surface type.

### React Frontend Pages
1.  **Global Overview**: KPIs, Map, Scatter Plot, Table.
2.  **Player Profile**: Player Card, Bar Chart, Career Rank Line.
3.  **Performance**: Win/Loss by Surface, Donut chart.
4.  **Head to Head**: Select 2 players, H2H Bar, ML Prediction.
5.  **Stats Table**: Filterable, sortable, exportable data.
