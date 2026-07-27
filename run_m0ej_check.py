from sqlalchemy import create_engine, text
import requests
import json

engine = create_engine('postgresql://postgres:admin@localhost:5432/tennis_db')
with engine.connect() as con:
    res = con.execute(text("SELECT COUNT(*) FROM matches WHERE (winner_id = 'M0EJ' OR loser_id = 'M0EJ') AND surface = 'Grass' AND tourney_date LIKE '2026%'")).scalar()
    print('Raw Query Output:', res)

try:
    perf = requests.get('http://localhost:8000/player/M0EJ/performance').json()
    print('\nRaw JSON for Grass block:')
    print(json.dumps(perf['data']['surfaces']['Grass'], indent=2))
except Exception as e:
    print(e)
