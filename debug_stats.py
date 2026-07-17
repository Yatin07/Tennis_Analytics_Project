import pandas as pd
from sqlalchemy import create_engine, text
import json
import ast

DB_USER = "postgres"
DB_PASS = "admin"
DB_HOST = "localhost"
DB_PORT = "5432"
DB_NAME = "tennis_db"
engine = create_engine(f"postgresql://{DB_USER}:{DB_PASS}@{DB_HOST}:{DB_PORT}/{DB_NAME}")

with engine.connect() as con:
    print("=== 1. BIGGEST MOVER JOIN CHECK ===")
    latest_date = con.execute(text("SELECT MAX(ranking_date) FROM rankings_master")).scalar()
    prev_ranks = con.execute(text("SELECT p.name_first, p.name_last, rm.ranking FROM rankings_master rm JOIN players p ON rm.player_id = p.player_id WHERE rm.ranking_date = :latest_date"), {"latest_date": latest_date}).fetchall()
    
    import unicodedata
    def normalize_name(n):
        if not n: return ""
        n = unicodedata.normalize('NFKD', n).encode('ASCII', 'ignore').decode('utf-8')
        return n.strip().lower().replace('-', ' ').replace('.', '')

    prev_dict = {normalize_name(f"{r[0]} {r[1]}"): int(r[2]) for r in prev_ranks if r[2] and str(r[2]).isdigit()}
    prev_raw_dict = {f"{r[0]} {r[1]}".strip().lower(): int(r[2]) for r in prev_ranks if r[2] and str(r[2]).isdigit()}

    rankings = con.execute(text("SELECT point, position, player FROM current_rankings ORDER BY CAST(point AS INTEGER) DESC LIMIT 10")).fetchall()
    print("Testing top 10 players matching:")
    for r in rankings:
        try:
            p_info = ast.literal_eval(r[2])
            name = p_info.get('name', '')
            current_pos = int(r[1])
            raw_key = name.strip().lower()
            norm_key = normalize_name(name)
            
            raw_match = prev_raw_dict.get(raw_key)
            norm_match = prev_dict.get(norm_key)
            
            print(f"Name: {name:25} | Current Pos: {current_pos:2} | Raw Match: {raw_match} | Norm Match: {norm_match}")
        except Exception as e:
            print(f"Error parsing {r[2]}: {e}")

    print("\n=== 2. SINNER STATS CHECK ===")
    sinner_id = 'S0AG'
    print("Checking earliest 5 matches in 2026 for Sinner:")
    q = text("""
        SELECT tourney_date, tourney_name, surface, w_svpt, w_1stin, w_ace, w_bpsaved 
        FROM matches 
        WHERE tourney_date LIKE '2026%' AND winner_id = :pid 
        ORDER BY tourney_date ASC LIMIT 5
    """)
    early_matches = con.execute(q, {"pid": sinner_id}).fetchall()
    for m in early_matches:
        print(m)

    print("\n=== 3. GRASS MATCHES 2026 CHECK ===")
    g_count = con.execute(text("SELECT COUNT(*) FROM matches WHERE tourney_date LIKE '2026%' AND surface = 'Grass'")).scalar()
    w_count = con.execute(text("SELECT COUNT(*) FROM matches WHERE tourney_date LIKE '2026%' AND tourney_name LIKE '%Wimbledon%'")).scalar()
    print(f"2026 Grass Matches: {g_count}")
    print(f"2026 Wimbledon Matches: {w_count}")

