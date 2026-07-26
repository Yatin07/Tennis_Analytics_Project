import ast
from sqlalchemy import create_engine, text

engine = create_engine('postgresql://postgres:admin@localhost:5432/tennis_db')
with engine.connect() as con:
    # The date embedded in each row
    snapshot_date = con.execute(text("SELECT DISTINCT date FROM current_rankings")).fetchall()
    print("Embedded date(s) in current_rankings rows:", [r[0] for r in snapshot_date])
    
    # rankings_master latest tennismylife date
    rm_latest = con.execute(text("SELECT MAX(ranking_date) FROM rankings_master WHERE source='tennismylife_official'")).scalar()
    print(f"rankings_master latest tennismylife_official date: {rm_latest}")
    
    # rankings_master latest reconstructed date
    rm_recon = con.execute(text("SELECT MAX(ranking_date) FROM rankings_master WHERE source='reconstructed_from_matches'")).scalar()
    print(f"rankings_master latest reconstructed_from_matches date: {rm_recon}")
    
    # Biggest Mover cross-check: what date is rankings_master MAX using right now?
    max_date = con.execute(text("SELECT MAX(ranking_date) FROM rankings_master")).scalar()
    print(f"rankings_master MAX(ranking_date) overall: {max_date}")
    
    # Quick verification - what date does the Biggest Mover calculation actually compare against?
    prev_ranks = con.execute(text("""
        SELECT p.name_first, p.name_last, rm.ranking, rm.ranking_date, rm.source
        FROM rankings_master rm JOIN players p ON rm.player_id = p.player_id 
        WHERE rm.ranking_date = :d 
        ORDER BY CAST(rm.ranking AS FLOAT) ASC LIMIT 5
    """), {"d": max_date}).fetchall()
    print(f"\nTop 5 players at MAX date ({max_date}, source check):")
    for r in prev_ranks:
        print(f"  {r[0]} {r[1]}: rank={r[2]}, date={r[3]}, source={r[4]}")
