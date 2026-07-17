import pandas as pd
from sqlalchemy import create_engine, text

DB_USER = "postgres"
DB_PASS = "admin"
DB_HOST = "localhost"
DB_PORT = "5432"
DB_NAME = "tennis_db"
engine = create_engine(f"postgresql://{DB_USER}:{DB_PASS}@{DB_HOST}:{DB_PORT}/{DB_NAME}")

with engine.connect() as con:
    latest_date = con.execute(text("SELECT MAX(ranking_date) FROM rankings_master")).scalar()
    print(f"Latest Date: {latest_date}")
    prev_ranks = con.execute(text("SELECT p.name_first, p.name_last, rm.ranking FROM rankings_master rm JOIN players p ON rm.player_id = p.player_id WHERE rm.ranking_date = :latest_date LIMIT 5"), {"latest_date": latest_date}).fetchall()
    print("Sample from rankings_master:")
    for r in prev_ranks:
        print(r)

    print("\nDid Sinner play on Grass in 2026?")
    s_grass = con.execute(text("SELECT * FROM matches WHERE (winner_id='S0AG' OR loser_id='S0AG') AND surface='Grass' AND tourney_date LIKE '2026%'")).fetchall()
    print(f"Grass matches for Sinner: {len(s_grass)}")
