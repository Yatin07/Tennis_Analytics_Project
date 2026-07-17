import pandas as pd
from sqlalchemy import create_engine, text
import json
import ast
import urllib.request

DB_USER = "postgres"
DB_PASS = "admin"
DB_HOST = "localhost"
DB_PORT = "5432"
DB_NAME = "tennis_db"
engine = create_engine(f"postgresql://{DB_USER}:{DB_PASS}@{DB_HOST}:{DB_PORT}/{DB_NAME}")

with engine.connect() as con:
    print("--- GLOBAL RANKINGS (Rank 1, 15, 50) ---")
    rankings = con.execute(text("SELECT position, point, player FROM current_rankings ORDER BY CAST(point AS INTEGER) DESC")).fetchall()
    for idx in [0, 14, 49]:
        if idx < len(rankings):
            pos, pt, player_json = rankings[idx]
            try:
                p_info = ast.literal_eval(player_json)
                name = p_info.get('name', 'Unknown')
                print(f"Index {idx} (Rank {idx+1}): {name} - {pt} points (position in DB: {pos})")
            except Exception as e:
                print(f"Error parsing row {idx}: {e}")

    # get player_id for Rank 1
    p1 = rankings[0]
    p_info = ast.literal_eval(p1[2])
    p1_name = p_info.get('name').lower()
    
    players = con.execute(text("SELECT player_id, name_first, name_last, image_url FROM players")).fetchall()
    p1_id = None
    for p in players:
        fname = f"{p[1]} {p[2]}".strip().lower()
        if fname == p1_name:
            p1_id = p[0]
            break
            
    print(f"\n--- TRAJECTORY FOR {p1_name} ({p1_id}) ---")
    if p1_id:
        traj = con.execute(text("SELECT ranking_date, ranking, ranking_points, source FROM rankings_master WHERE player_id = :pid ORDER BY ranking_date DESC LIMIT 12"), {"pid": p1_id}).fetchall()
        for t in traj:
            print(t)
            
    print(f"\n--- LAST 5 MATCHES FOR {p1_name} ---")
    if p1_id:
        last5 = con.execute(text("""
            SELECT tourney_date, tourney_name, round, winner_id, loser_id 
            FROM matches 
            WHERE winner_id = :pid OR loser_id = :pid 
            ORDER BY tourney_date DESC LIMIT 5
        """), {"pid": p1_id}).fetchall()
        for l in last5:
            print(l)

    print("\n--- CHECKING 5 IMAGE URLs ---")
    images = con.execute(text("SELECT name_first, name_last, image_url FROM players WHERE image_url IS NOT NULL AND image_url != 'nan' AND image_url != '' LIMIT 5")).fetchall()
    for img in images:
        url = img[2]
        try:
            req = urllib.request.Request(url, headers={'User-Agent': 'Mozilla/5.0'})
            res = urllib.request.urlopen(req, timeout=5)
            status = res.getcode()
            print(f"{img[0]} {img[1]}: {url} -> {status}")
        except Exception as e:
            print(f"{img[0]} {img[1]}: {url} -> ERROR: {e}")
