import pandas as pd
from sqlalchemy import create_engine, text

DB_USER = "postgres"
DB_PASS = "admin"
DB_HOST = "localhost"
DB_PORT = "5432"
DB_NAME = "tennis_db"
engine = create_engine(f"postgresql://{DB_USER}:{DB_PASS}@{DB_HOST}:{DB_PORT}/{DB_NAME}")

def get_league_avg(con, year):
    query = text("""
        SELECT 
            w_svpt, w_svgms, w_1stwon, w_2ndwon, w_1stin, w_ace, w_bpsaved, w_bpfaced,
            l_svpt, l_svgms, l_1stwon, l_2ndwon, l_1stin, l_ace, l_bpsaved, l_bpfaced
        FROM matches 
        WHERE tourney_date LIKE :year
    """)
    rows = con.execute(query, {"year": f"{year}%"}).fetchall()
    
    first_won = 0
    second_won = 0
    svpt = 0
    first_in = 0
    bpsaved = 0
    bpfaced = 0
    aces = 0
    
    for r in rows:
        # winner stats
        try: svpt += int(float(r[0]))
        except: pass
        try: first_won += int(float(r[2]))
        except: pass
        try: second_won += int(float(r[3]))
        except: pass
        try: first_in += int(float(r[4]))
        except: pass
        try: aces += int(float(r[5]))
        except: pass
        try: bpsaved += int(float(r[6]))
        except: pass
        try: bpfaced += int(float(r[7]))
        except: pass
        
        # loser stats
        try: svpt += int(float(r[8]))
        except: pass
        try: first_won += int(float(r[10]))
        except: pass
        try: second_won += int(float(r[11]))
        except: pass
        try: first_in += int(float(r[12]))
        except: pass
        try: aces += int(float(r[13]))
        except: pass
        try: bpsaved += int(float(r[14]))
        except: pass
        try: bpfaced += int(float(r[15]))
        except: pass
        
    svc_won_pct = round((first_won + second_won) / svpt * 100) if svpt > 0 else 0
    first_serve_pct = round(first_in / svpt * 100) if svpt > 0 else 0
    bp_saved_pct = round(bpsaved / bpfaced * 100) if bpfaced > 0 else 0
    ret_won_pct = 100 - svc_won_pct if svpt > 0 else 0
    
    player_count_query = text("""
        SELECT COUNT(DISTINCT id) FROM (
            SELECT winner_id as id FROM matches WHERE tourney_date LIKE :year
            UNION
            SELECT loser_id as id FROM matches WHERE tourney_date LIKE :year
        ) sub
    """)
    players = con.execute(player_count_query, {"year": f"{year}%"}).scalar()
    
    avg_aces = round(aces / players) if players and players > 0 else 0
    
    return {
        "svc_won_pct": svc_won_pct,
        "ret_won_pct": ret_won_pct,
        "bp_saved_pct": bp_saved_pct,
        "first_serve_pct": first_serve_pct,
        "aces": avg_aces
    }

with engine.connect() as con:
    import time
    start = time.time()
    avg = get_league_avg(con, "2026")
    print(f"Time taken: {time.time()-start:.2f}s")
    print(f"COMPUTED 2026 AVG: {avg}")
