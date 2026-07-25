from sqlalchemy import create_engine, text
engine = create_engine('postgresql://postgres:admin@localhost:5432/tennis_db')
with engine.connect() as con:
    counts = con.execute(text("SELECT source, COUNT(*) as n FROM rankings_master GROUP BY source")).fetchall()
    print("rankings_master rows by source:")
    for r in counts:
        print(f"  {r[0]}: {r[1]:,}")
    
    ranges = con.execute(text("SELECT source, MIN(ranking_date), MAX(ranking_date) FROM rankings_master GROUP BY source")).fetchall()
    print("\nrankings_master date ranges by source:")
    for r in ranges:
        print(f"  {r[0]}: {r[1]} to {r[2]}")
    
    cr = con.execute(text("SELECT COUNT(*) FROM current_rankings")).scalar()
    print(f"\ncurrent_rankings rows: {cr}")
    
    m = con.execute(text("SELECT COUNT(*), MIN(tourney_date), MAX(tourney_date) FROM matches")).fetchone()
    print(f"matches rows: {m[0]:,}, date range: {m[1]} to {m[2]}")
