import sys
import re

file_path = r'e:\Project\Backend\main.py'
with open(file_path, 'r', encoding='utf-8') as f:
    content = f.read()

# Add cache dictionary at the top
if 'LEAGUE_AVG_CACHE = {}' not in content:
    content = content.replace('app = FastAPI(title="Tennis ATP API")', 'app = FastAPI(title="Tennis ATP API")\nLEAGUE_AVG_CACHE = {}')

old_league_avg = '''        # League Averages (Mocked here for performance, ideally calculated)
        league_avg = {
            "svc_won_pct": 64,
            "ret_won_pct": 38,
            "bp_saved_pct": 61,
            "first_serve_pct": 62,
            "aces": 210
        }'''

new_league_avg = '''        # League Averages dynamically computed and cached
        year_prefix = str(year)[:4]
        if year_prefix not in LEAGUE_AVG_CACHE:
            la_query = text("""
                SELECT 
                    w_svpt, w_1stwon, w_2ndwon, w_1stin, w_ace, w_bpsaved, w_bpfaced,
                    l_svpt, l_1stwon, l_2ndwon, l_1stin, l_ace, l_bpsaved, l_bpfaced
                FROM matches 
                WHERE tourney_date LIKE :year
            """)
            la_rows = con.execute(la_query, {"year": f"{year_prefix}%"}).fetchall()
            la_first_won = 0; la_second_won = 0; la_svpt = 0; la_first_in = 0; la_bpsaved = 0; la_bpfaced = 0; la_aces = 0
            for r in la_rows:
                for i in [0, 7]:
                    try: la_svpt += int(float(r[i]))
                    except: pass
                for i in [1, 8]:
                    try: la_first_won += int(float(r[i]))
                    except: pass
                for i in [2, 9]:
                    try: la_second_won += int(float(r[i]))
                    except: pass
                for i in [3, 10]:
                    try: la_first_in += int(float(r[i]))
                    except: pass
                for i in [4, 11]:
                    try: la_aces += int(float(r[i]))
                    except: pass
                for i in [5, 12]:
                    try: la_bpsaved += int(float(r[i]))
                    except: pass
                for i in [6, 13]:
                    try: la_bpfaced += int(float(r[i]))
                    except: pass
                    
            la_svc_won = round((la_first_won + la_second_won) / la_svpt * 100) if la_svpt > 0 else 0
            la_ret_won = 100 - la_svc_won if la_svpt > 0 else 0
            la_fs_pct = round(la_first_in / la_svpt * 100) if la_svpt > 0 else 0
            la_bp_saved = round(la_bpsaved / la_bpfaced * 100) if la_bpfaced > 0 else 0
            
            p_count = con.execute(text("SELECT COUNT(DISTINCT id) FROM (SELECT winner_id as id FROM matches WHERE tourney_date LIKE :yr UNION SELECT loser_id as id FROM matches WHERE tourney_date LIKE :yr) sub"), {"yr": f"{year_prefix}%"}).scalar()
            la_avg_aces = round(la_aces / p_count) if p_count and p_count > 0 else 0
            
            LEAGUE_AVG_CACHE[year_prefix] = {
                "svc_won_pct": la_svc_won,
                "ret_won_pct": la_ret_won,
                "bp_saved_pct": la_bp_saved,
                "first_serve_pct": la_fs_pct,
                "aces": la_avg_aces
            }
        league_avg = LEAGUE_AVG_CACHE[year_prefix]'''

content = content.replace(old_league_avg, new_league_avg)

with open(file_path, 'w', encoding='utf-8') as f:
    f.write(content)
