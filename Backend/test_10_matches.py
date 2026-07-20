import sys
from sqlalchemy import create_engine, text

# Database Connection setup
DB_USER = "postgres"
DB_PASS = "admin"
DB_HOST = "localhost"
DB_PORT = "5432"
DB_NAME = "tennis_db" 

DATABASE_URL = f"postgresql://{DB_USER}:{DB_PASS}@{DB_HOST}:{DB_PORT}/{DB_NAME}"
engine = create_engine(DATABASE_URL)

player_id = "133430" # Sinner's ID? Let's check from DB. If not we can find it by name.

with engine.connect() as con:
    # Get player ID for Jannik Sinner
    player = con.execute(text("SELECT player_id FROM players WHERE name_first = 'Jannik' AND name_last = 'Sinner'")).fetchone()
    if player:
        pid = player[0]
    else:
        pid = "200000" # fallback

    # Check max date overall
    max_date_all = con.execute(text("SELECT MAX(tourney_date) FROM matches")).scalar()
    print(f"Max date in DB overall: {max_date_all}")
    
    # Check max date for Sinner
    max_date_sinner = con.execute(text("SELECT MAX(tourney_date) FROM matches WHERE winner_id = :pid OR loser_id = :pid"), {"pid": pid}).scalar()
    print(f"Max date in DB for Sinner: {max_date_sinner}")
    
    query = text("""
        SELECT tourney_name, tourney_date, winner_id, w_ace, l_ace
        FROM matches
        WHERE tourney_date LIKE '2026%'
        ORDER BY tourney_date ASC
        LIMIT 10
    """)
    rows = con.execute(query).fetchall()
    
    print("\nFirst 10 matches of 2026 in DB (ASC order):")
    for r in rows:
        print(f"Date: {r[1]}, Tourney: {r[0]}")
