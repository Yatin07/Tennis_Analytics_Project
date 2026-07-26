import requests
import json
from sqlalchemy import create_engine, text

def test_endpoint(url):
    try:
        r = requests.get(url)
        return r.json()
    except Exception as e:
        return {"error": str(e)}

print("=== PART 2: DASHBOARD 1 & 2 VERIFICATION ===")
kpis = test_endpoint('http://localhost:8000/kpis')
print("1. KPIs:")
print(json.dumps(kpis, indent=2))

rankings = test_endpoint('http://localhost:8000/rankings?limit=2')
print("\\n2. Rankings (Top 2):")
print(json.dumps(rankings, indent=2))

sinner_profile = test_endpoint('http://localhost:8000/player/47275/full_profile')
print("\\n3. Sinner Full Profile (Spot check surface records & league avg):")
data = sinner_profile.get('data', {})
print("Surface Records:", data.get('surface_records'))
print("League Avg:", data.get('league_avg'))
print("Current Form (last 5):", data.get('last_5'))

print("\\n=== PART 3: DASHBOARD 3 VERIFICATION ===")
sinner_perf = test_endpoint('http://localhost:8000/player/47275/performance')
print("\\n1. Sinner Performance (Aces Chart - Check order):")
print(json.dumps(sinner_perf.get('data', {}).get('chart'), indent=2))

alcaraz_perf = test_endpoint('http://localhost:8000/player/68074/performance')
print("\\n2. Alcaraz Performance (Dynamic Routing Check):")
print("Surfaces:", json.dumps(alcaraz_perf.get('data', {}).get('surfaces'), indent=2))
print("Matrix:", json.dumps(alcaraz_perf.get('data', {}).get('matrix'), indent=2))

# Let's get a player with a small surface sample size for grass
engine = create_engine('postgresql://postgres:admin@localhost:5432/tennis_db')
with engine.connect() as con:
    sql = "SELECT p.player_id, p.name_first || ' ' || p.name_last FROM matches m JOIN players p ON m.winner_id = p.player_id WHERE m.surface = 'Grass' AND m.tourney_date LIKE '2026%' GROUP BY p.player_id, p.name_first, p.name_last HAVING COUNT(*) < 3 LIMIT 1"
    small_grass = con.execute(text(sql)).fetchone()
    if small_grass:
        print(f"\\n3. Small Sample Size Check - {small_grass[1]} ({small_grass[0]}):")
        small_perf = test_endpoint(f'http://localhost:8000/player/{small_grass[0]}/performance')
        print("Grass Stats:", json.dumps(small_perf.get('data', {}).get('surfaces', {}).get('Grass'), indent=2))

