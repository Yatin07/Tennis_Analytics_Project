from sqlalchemy import create_engine, text

DB_USER = "postgres"
DB_PASS = "admin"
DB_HOST = "localhost"
DB_PORT = "5432"
DB_NAME = "tennis_db"
engine = create_engine(f"postgresql://{DB_USER}:{DB_PASS}@{DB_HOST}:{DB_PORT}/{DB_NAME}")

with engine.connect() as con:
    pid = "S0AG"
    q = text("""
        SELECT tourney_date, 
               CASE WHEN winner_id = :pid THEN w_ace ELSE l_ace END as aces,
               tourney_name
        FROM matches 
        WHERE tourney_date LIKE '2026%' AND (winner_id = :pid OR loser_id = :pid)
        ORDER BY tourney_date ASC
    """)
    rows = con.execute(q, {"pid": pid}).fetchall()
    print("ALL 2026 MATCHES FOR SINNER (Chronological):")
    aces = []
    for r in rows:
        a = r[1]
        try: 
            aces_val = int(float(a))
            aces.append(aces_val)
        except: 
            aces_val = 0
            aces.append(aces_val)
        print(f"{r[0]} | {r[2][:15]:15s} | Aces: {aces_val}")
        
    print(f"\nLAST 10 ACES: {aces[-10:]}")
