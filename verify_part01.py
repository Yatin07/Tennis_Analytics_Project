import os
import subprocess
import requests
from sqlalchemy import create_engine, text

print("=== PART 0: SECURITY FIX VERIFICATION ===")

def check_file_for_key(filepath, key="c79663b734mshe3f16cd56b18098p1f8467jsna4c85b39d02e"):
    if not os.path.exists(filepath):
        return f"{filepath} does not exist"
    with open(filepath, 'r', encoding='utf-8') as f:
        content = f.read()
        return "KEY FOUND" if key in content else "KEY NOT FOUND"

print("1. PIPELINE_AUDIT.md:", check_file_for_key(r"e:\Project\scripts\data_import\PIPELINE_AUDIT.md"))
print("2. fetch_rapidapi_rankings.py (root):", check_file_for_key(r"e:\Project\fetch_rapidapi_rankings.py"))
print("3. fetch_rapidapi_rankings.py (scripts):", check_file_for_key(r"e:\Project\scripts\data_import\fetch_rapidapi_rankings.py"))

env_path = r"e:\Project\.env"
if os.path.exists(env_path):
    with open(env_path, 'r', encoding='utf-8') as f:
        env_content = f.read()
        print("4. .env file exists and contains RAPIDAPI_KEY:", "RAPIDAPI_KEY=" in env_content)
else:
    print("4. .env file DOES NOT EXIST")

gitignore_path = r"e:\Project\.gitignore"
if os.path.exists(gitignore_path):
    with open(gitignore_path, 'r', encoding='utf-8') as f:
        gi_content = f.read()
        print("5. .env is in .gitignore:", ".env" in gi_content)
else:
    print("5. .gitignore DOES NOT EXIST")

print("6. Git History Check (checking if key was ever committed):")
try:
    git_log = subprocess.check_output(
        'git log -S "c79663b734mshe3f16cd56b18098p1f8467jsna4c85b39d02e"', 
        shell=True, cwd=r"e:\Project"
    ).decode('utf-8')
    if git_log.strip():
        print("   FLAG: Key WAS committed to git history in these commits:")
        for line in git_log.splitlines():
            if line.startswith("commit") or line.startswith("Date:"):
                print("   " + line)
    else:
        print("   No commits found with the key.")
except Exception as e:
    print("   Error checking git:", e)

print("\n=== PART 1: DATA PIPELINE RE-VERIFICATION ===")
engine = create_engine('postgresql://postgres:admin@localhost:5432/tennis_db')

with engine.connect() as con:
    print("1. current_rankings verification:")
    cr_count = con.execute(text("SELECT COUNT(*) FROM current_rankings")).scalar()
    cr_date = con.execute(text("SELECT date FROM current_rankings LIMIT 1")).scalar()
    print(f"   Rows: {cr_count} | Embedded Date: {cr_date}")
    
    print("2. rankings_master row counts & source flags:")
    counts = con.execute(text("SELECT source, COUNT(*) FROM rankings_master GROUP BY source")).fetchall()
    for source, count in counts:
        print(f"   {source if source else 'NULL (legacy)'}: {count:,} rows")
        
    print("3. Biggest Mover query verification (Direct SQL execution):")
    max_date = con.execute(text("SELECT MAX(ranking_date) FROM rankings_master WHERE source='tennismylife_official'")).scalar()
    print(f"   Max date for 'tennismylife_official': {max_date}")
    
    prev_ranks = con.execute(text(
        "SELECT p.name_first, p.name_last, rm.ranking "
        "FROM rankings_master rm "
        "JOIN players p ON rm.player_id = p.player_id "
        "WHERE rm.ranking_date = :latest_date AND rm.source = 'tennismylife_official'"
    ), {"latest_date": max_date}).fetchall()
    
    prev_dict = {f"{r[0]} {r[1]}".strip().lower(): int(float(r[2])) for r in prev_ranks if r[2] and str(r[2]).replace(".", "").isdigit()}
    
    current_ranks = con.execute(text("SELECT point, position, player FROM current_rankings ORDER BY CAST(point AS INTEGER) DESC")).fetchall()
    
    import ast
    biggest_mover_name = "None"
    biggest_mover_pos = 0
    
    for r in current_ranks:
        try:
            p_info = ast.literal_eval(r[2])
            name = p_info.get('name', '')
            current_pos = int(r[1])
            name_key = name.strip().lower()
            if name_key in prev_dict:
                change = prev_dict[name_key] - current_pos
                if change > biggest_mover_pos:
                    biggest_mover_pos = change
                    biggest_mover_name = name
        except Exception as e:
            pass
            
    print(f"   Biggest Mover Result: {biggest_mover_name} (+{biggest_mover_pos} positions)")

print("\n4. Checking /rankings/meta endpoint:")
try:
    meta_res = requests.get('http://localhost:8000/rankings/meta')
    print(f"   /rankings/meta response: {meta_res.status_code} - {meta_res.json()}")
except Exception as e:
    print(f"   Could not fetch /rankings/meta: {e}")

print("Checking GlobalRankings.jsx UI Label:")
with open(r"e:\Project\frontend\src\pages\GlobalRankings.jsx", 'r', encoding='utf-8') as f:
    gr_content = f.read()
    if "Rankings as of {meta ? meta.last_updated : '...'}" in gr_content:
        print("   UI Label updated correctly in GlobalRankings.jsx")
    else:
        print("   UI Label is NOT updated in GlobalRankings.jsx")
