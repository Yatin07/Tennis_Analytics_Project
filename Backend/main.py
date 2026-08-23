from fastapi import FastAPI, HTTPException
from pydantic import BaseModel
from fastapi.middleware.cors import CORSMiddleware
from sqlalchemy import create_engine, text
import ast
from datetime import datetime
import os
import pickle
import pandas as pd
import xgboost as xgb
# 1. Initialize the FastAPI app
app = FastAPI(title="Tennis ATP API")
LEAGUE_AVG_CACHE = {}

# Allow React to fetch data from this API
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# 2. Database Connection setup
DB_USER = "postgres"
DB_PASS = "admin"
DB_HOST = "localhost"
DB_PORT = "5432"
DB_NAME = "tennis_db" 

engine = create_engine(f"postgresql://{DB_USER}:{DB_PASS}@{DB_HOST}:{DB_PORT}/{DB_NAME}")

@app.get("/")
def read_root():
    return {"message": "Welcome to the Tennis ATP Backend!"}

@app.get("/kpis")
def get_kpis():
    """Returns the top KPI statistics for the dashboard."""
    import datetime
    with engine.connect() as con:
        one_year_ago = (datetime.datetime.now() - datetime.timedelta(days=365)).strftime("%Y%m%d")
        active_query = text("""
            SELECT COUNT(DISTINCT id) FROM (
                SELECT winner_id as id FROM matches WHERE tourney_date >= :date
                UNION 
                SELECT loser_id as id FROM matches WHERE tourney_date >= :date
            ) sub
        """)
        players_result = con.execute(active_query, {"date": one_year_ago}).scalar()
        
        tourneys_result = con.execute(text("SELECT COUNT(DISTINCT tourney_id) FROM matches")).scalar()

        rankings = con.execute(text("SELECT point, position, player FROM current_rankings ORDER BY CAST(point AS INTEGER) DESC")).fetchall()
        
        points_leader = "Unknown"
        points = 0
        if len(rankings) > 0:
            try:
                points = int(rankings[0][0])
                points_leader = ast.literal_eval(rankings[0][2]).get('name', 'Unknown')
            except:
                pass
                
        latest_date = con.execute(text("SELECT MAX(ranking_date) FROM rankings_master WHERE source = 'tennismylife_official'")).scalar()
        prev_ranks = con.execute(text("SELECT p.name_first, p.name_last, rm.ranking FROM rankings_master rm JOIN players p ON rm.player_id = p.player_id WHERE rm.ranking_date = :latest_date AND rm.source = 'tennismylife_official'"), {"latest_date": latest_date}).fetchall()
        prev_dict = {f"{r[0]} {r[1]}".strip().lower(): int(float(r[2])) for r in prev_ranks if r[2] and str(r[2]).replace(".", "").isdigit()}
        
        biggest_mover_name = "None"
        biggest_mover_pos = 0
        
        for r in rankings:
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
            except:
                pass
                
        return {
            "data": {
                "points_leader_name": points_leader,
                "points_leader_pts": points,
                "biggest_mover_name": biggest_mover_name,
                "biggest_mover_pos": f"+{biggest_mover_pos}" if biggest_mover_pos > 0 else str(biggest_mover_pos),
                "active_players": players_result,
                "tournaments_syncing": tourneys_result
            }
        }
@app.get("/rankings/meta")
def get_rankings_meta():
    with engine.connect() as con:
        date_str = con.execute(text("SELECT date FROM current_rankings LIMIT 1")).scalar()
        if date_str:
            import datetime
            try:
                dt = datetime.datetime.strptime(date_str, '%Y-%m-%dT%H:%M:%S.%fZ')
                return {"last_updated": dt.strftime('%b %d, %Y')}
            except:
                return {"last_updated": date_str}
        return {"last_updated": "Unknown"}

@app.get("/rankings")
def get_rankings(limit: int = 10):
    """Fetches the top players from current_rankings and joins with player details."""
    with engine.connect() as con:
        # Fetch current rankings, sorting by points numerically (highest points first)
        rankings = con.execute(text("SELECT point, position, player FROM current_rankings ORDER BY CAST(point AS INTEGER) DESC LIMIT :limit"), {"limit": limit}).fetchall()
        
        # Fetch all players to match against
        players_data = con.execute(text("SELECT name_first, name_last, ioc, dob, height, player_id FROM players")).fetchall()
        
        # Create a lookup dictionary by full name for quick matching
        player_dict = {}
        for p in players_data:
            full_name = f"{p[0]} {p[1]}".strip().lower()
            
            # Calculate Age
            age = None
            if p[3] and str(p[3]).replace('.0', '').isdigit() and len(str(p[3])) >= 4:
                birth_year = int(str(p[3])[:4])
                age = 2026 - birth_year
                
            player_dict[full_name] = {
                "id": p[5],
                "country": p[2],
                "age": age,
                "height": p[4]
            }

        final_rankings = []
        for r in rankings:
            pts = int(r[0])
            pos = int(r[1])
            try:
                p_info = ast.literal_eval(r[2])
                name = p_info.get('name', '')
                
                # Try to match the name
                lookup_name = name.lower()
                matched_player = player_dict.get(lookup_name, {})
                
                final_rankings.append({
                    "id": matched_player.get('id'),
                    "rank": pos,
                    "first_name": name.split(' ')[0] if ' ' in name else name,
                    "last_name": ' '.join(name.split(' ')[1:]) if ' ' in name else '',
                    "country": matched_player.get('country') or p_info.get('country', {}).get('name', 'Unknown'),
                    "points": pts,
                    "age": matched_player.get('age') or '-',
                    "height": matched_player.get('height') or '-'
                })
            except Exception as e:
                print(e)
                pass
                
        return {"data": final_rankings}

@app.get("/player/{player_id}")
def get_player(player_id: str):
    with engine.connect() as con:
        query = text("SELECT player_id, name_first, name_last, hand, height, ioc, dob FROM players WHERE player_id = :player_id")
        result = con.execute(query, {"player_id": player_id}).fetchone()
        if not result:
            return {"error": "Player not found!"}
        return {
            "data": {
                "id": result.player_id,
                "first_name": result.name_first,
                "last_name": result.name_last,
                "dominant_hand": result.hand,
                "height": result.height,
                "country": result.ioc,
                "date_of_birth": result.dob
            }
        }

@app.get("/player/{player_id}/full_profile")
def get_player_full_profile(player_id: str, year: str = "2026", history: str = "MONTH"):
    """Aggregates all data needed for the Player Profile Dashboard."""
    with engine.connect() as con:
        p_query = text("SELECT name_first, name_last, hand, height, ioc, dob, image_url FROM players WHERE player_id = :pid")
        player_row = con.execute(p_query, {"pid": player_id}).fetchone()
        
        if not player_row or player_id == "default":
            # Fallback to #1 player
            top = con.execute(text("SELECT player FROM current_rankings ORDER BY CAST(point AS INTEGER) DESC LIMIT 1")).fetchone()
            if top:
                try:
                    p_info = ast.literal_eval(top[0])
                    name = p_info.get('name', '')
                    
                    import unicodedata
                    def normalize_name(n):
                        if not n: return ""
                        n = unicodedata.normalize('NFKD', n).encode('ASCII', 'ignore').decode('utf-8')
                        return n.strip().lower().replace('-', ' ').replace('.', '')
                        
                    norm_target = normalize_name(name)
                    all_p = con.execute(text("SELECT player_id, name_first, name_last FROM players")).fetchall()
                    for p in all_p:
                        norm_db = normalize_name(f"{p[1]} {p[2]}")
                        if norm_db == norm_target:
                            player_id = p[0]
                            player_row = con.execute(p_query, {"pid": p[0]}).fetchone()
                            break
                except: pass
                
        if not player_row:
            return {"error": "Player not found"}
            
        first_name, last_name, hand, height, ioc, dob, image_url = player_row
        
        birth_str = str(dob).replace('.0', '') if dob else ''
        birth_date_formatted = "Unknown"
        age = None
        if len(birth_str) >= 8:
            try:
                dt = datetime.strptime(birth_str, '%Y%m%d')
                birth_date_formatted = dt.strftime('%d %b %Y').upper()
                age = 2026 - dt.year
            except:
                pass
                
        full_name = f"{first_name} {last_name}".strip().lower()
        rankings = con.execute(text("SELECT point, position, player FROM current_rankings")).fetchall()
        
        rank = "-"
        points = "-"
        for r in rankings:
            try:
                p_info = ast.literal_eval(r[2])
                if p_info.get('name', '').lower() == full_name:
                    points = r[0]
                    rank = r[1]
                    break
            except:
                continue
                
        ytd_query = text("""
            SELECT 
                winner_id, loser_id, surface, round,
                w_svpt, w_svgms, w_1stwon, w_2ndwon, w_1stin, w_ace, w_bpsaved, w_bpfaced,
                l_svpt, l_svgms, l_1stwon, l_2ndwon, l_1stin, l_ace, l_bpsaved, l_bpfaced
            FROM matches 
            WHERE tourney_date LIKE :year AND (winner_id = :pid OR loser_id = :pid)
        """)
        matches = con.execute(ytd_query, {"pid": player_id, "year": f"{year}%"}).fetchall()
        
        wins = 0
        losses = 0
        titles = 0
        
        surface_wins = {"Hard": 0, "Clay": 0, "Grass": 0}
        surface_losses = {"Hard": 0, "Clay": 0, "Grass": 0}
        
        svpt = 0; svgms = 0; retpt = 0; retgms = 0; aces = 0; bpsaved = 0; bpfaced = 0
        first_won = 0; second_won = 0; first_in = 0
        
        for m in matches:
            is_win = (m[0] == player_id)
            surface = m[2]
            rnd = m[3]
            
            if is_win:
                wins += 1
                if rnd == 'F': titles += 1
                if surface in surface_wins: surface_wins[surface] += 1
                
                # server stats
                try: svpt += int(float(m[4]))
                except: pass
                try: svgms += int(float(m[5]))
                except: pass
                try: first_won += int(float(m[6]))
                except: pass
                try: second_won += int(float(m[7]))
                except: pass
                try: first_in += int(float(m[8]))
                except: pass
                try: aces += int(float(m[9]))
                except: pass
                try: bpsaved += int(float(m[10]))
                except: pass
                try: bpfaced += int(float(m[11]))
                except: pass
                
                # return stats (opponent serve)
                try: retpt += int(float(m[12])) - (int(float(m[14])) + int(float(m[15])))  # approx return pts won
                except: pass
                try: retgms += int(float(m[13]))
                except: pass
            else:
                losses += 1
                if surface in surface_losses: surface_losses[surface] += 1
                
                # server stats (loser)
                try: svpt += int(float(m[12]))
                except: pass
                try: svgms += int(float(m[13]))
                except: pass
                try: first_won += int(float(m[14]))
                except: pass
                try: second_won += int(float(m[15]))
                except: pass
                try: first_in += int(float(m[16]))
                except: pass
                try: aces += int(float(m[17]))
                except: pass
                try: bpsaved += int(float(m[18]))
                except: pass
                try: bpfaced += int(float(m[19]))
                except: pass
                
                # return stats
                try: retpt += int(float(m[4])) - (int(float(m[6])) + int(float(m[7])))
                except: pass
                try: retgms += int(float(m[5]))
                except: pass
                
        svc_won_pct = round((first_won + second_won) / svpt * 100) if svpt > 0 else 0
        ret_won_pct = round(retpt / (retpt + 1) * 100) if retpt > 0 else 0 # Simplification since we don't have total retpt directly easily
        bp_saved_pct = round(bpsaved / bpfaced * 100) if bpfaced > 0 else 0
        first_serve_pct = round(first_in / svpt * 100) if svpt > 0 else 0
        
        # League Averages dynamically computed and cached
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
        league_avg = LEAGUE_AVG_CACHE[year_prefix]

        recent_query = text("""
            SELECT tourney_name, round, winner_id, loser_id, score, 
                   (SELECT name_first || ' ' || name_last FROM players WHERE player_id = matches.winner_id) as winner_name,
                   (SELECT name_first || ' ' || name_last FROM players WHERE player_id = matches.loser_id) as loser_name
            FROM matches
            WHERE winner_id = :pid OR loser_id = :pid
            ORDER BY tourney_date DESC LIMIT 5
        """)
        recent_rows = con.execute(recent_query, {"pid": player_id}).fetchall()
        
        last_5 = []
        for r in recent_rows:
            is_win = (r[2] == player_id)
            opponent = r[6] if is_win else r[5]
            opp_parts = opponent.split()
            if len(opp_parts) > 1:
                opp_short = f"{opp_parts[0][0]}. {opp_parts[-1]}".upper()
            else:
                opp_short = opponent.upper()
                
            last_5.append({
                "result": "WIN" if is_win else "LOSS",
                "tournament": r[0].upper(),
                "round": r[1],
                "opponent": opp_short,
                "score": r[4]
            })

        traj_query = text("""
            SELECT ranking_date, ranking, source
            FROM rankings_master
            WHERE player_id = :pid
            ORDER BY ranking_date DESC
        """)
        traj_rows = con.execute(traj_query, {"pid": player_id}).fetchall()
        
        trajectory = []
        seen_months = set()
        
        filtered_rows = []
        for r in traj_rows:
            date_str = str(r[0])
            if len(date_str) >= 6:
                month_key = date_str[:6]
                if month_key not in seen_months:
                    seen_months.add(month_key)
                    filtered_rows.append(r)
            if history == "MONTH" and len(filtered_rows) == 12:
                break
                
        for r in reversed(filtered_rows):
            date_str = str(r[0])
            r_rank = int(r[1]) if r[1] and str(r[1]).isdigit() else 0
            source_val = r[2] if len(r) > 2 else None
            
            month_label = date_str
            if len(date_str) >= 6:
                try:
                    dt_obj = datetime.strptime(date_str, '%Y%m%d')
                    month_label = dt_obj.strftime("%b '%y").upper()
                except:
                    pass
            
            trajectory.append({
                "month": month_label,
                "rank": r_rank,
                "source": source_val
            })

        return {
            "data": {
                "id": player_id,
                "first_name": first_name.upper(),
                "last_name": last_name.upper(),
                "country": ioc,
                "rank": rank,
                "points": points,
                "birth_date": birth_date_formatted,
                "height": f"{float(height)/100} M" if height and height != 'nan' else "-",
                "plays": "RIGHT" if hand == 'R' else "LEFT" if hand == 'L' else "UNKNOWN",
                "image_url": image_url if image_url and image_url != 'nan' else None,
                "ytd_wins": wins,
                "ytd_losses": losses,
                "titles": titles,
                "surface_records": {
                    "Hard": f"{surface_wins['Hard']}-{surface_losses['Hard']}",
                    "Clay": f"{surface_wins['Clay']}-{surface_losses['Clay']}",
                    "Grass": f"{surface_wins['Grass']}-{surface_losses['Grass']}"
                },
                "stats": {
                    "svc_won_pct": svc_won_pct,
                    "ret_won_pct": ret_won_pct,
                    "bp_saved_pct": bp_saved_pct,
                    "first_serve_pct": first_serve_pct,
                    "aces": aces
                },
                "league_avg": league_avg,
                "last_5": last_5,
                "trajectory": trajectory
            }
        }

@app.get("/player/{player_id}/performance")
def get_player_performance(player_id: str, year: str = "2026"):
    with engine.connect() as con:
        # 1. Fallback logic for default/invalid id
        if player_id == "default":
            top = con.execute(text("SELECT player FROM current_rankings ORDER BY CAST(point AS INTEGER) DESC LIMIT 1")).fetchone()
            if top:
                try:
                    import ast, unicodedata
                    p_info = ast.literal_eval(top[0])
                    name = p_info.get('name', '')
                    def normalize_name(n):
                        if not n: return ""
                        n = unicodedata.normalize('NFKD', n).encode('ASCII', 'ignore').decode('utf-8')
                        return n.strip().lower().replace('-', ' ').replace('.', '')
                    norm_target = normalize_name(name)
                    all_p = con.execute(text("SELECT player_id, name_first, name_last FROM players")).fetchall()
                    for p in all_p:
                        if normalize_name(f"{p[1]} {p[2]}") == norm_target:
                            player_id = p[0]
                            break
                except: pass

        # 2. Query all matches for the year
        ytd_query = text("""
            SELECT 
                winner_id, loser_id, surface,
                w_svpt, w_1stin, w_ace, w_df, w_bpsaved, w_bpfaced,
                l_svpt, l_1stin, l_ace, l_df, l_bpsaved, l_bpfaced,
                w_1stwon, w_2ndwon, l_1stwon, l_2ndwon
            FROM matches 
            WHERE tourney_date LIKE :year AND (winner_id = :pid OR loser_id = :pid)
        """)
        matches = con.execute(ytd_query, {"pid": player_id, "year": f"{year}%"}).fetchall()
        
        # Surface stats
        surfaces = {"Hard": {"w":0, "l":0, "svpt":0, "1stin":0, "bpsaved":0, "bpfaced":0}, 
                    "Clay": {"w":0, "l":0, "retpt":0, "retwon":0}, 
                    "Grass": {"w":0, "l":0, "ace":0, "matches":0}}
        
        # Matrix stats
        matrix = {
            "matches": 0, "svpt": 0, "1stin": 0, "ace": 0, 
            "bpsaved": 0, "bpfaced": 0, "df": 0,
            "opp_svpt": 0, "opp_svwon": 0,
            "opp_bpsaved": 0, "opp_bpfaced": 0
        }
        
        # Bar chart data (Aces over last 10 matches)
        recent_aces = []
        
        for m in matches:
            is_win = (m[0] == player_id)
            surf = m[2]
            if surf not in surfaces: surf = "Hard" # fallback
            
            matrix["matches"] += 1
            if surf == "Grass": surfaces["Grass"]["matches"] += 1
            
            if is_win:
                surfaces[surf]["w"] += 1
                
                # Matrix Server Stats
                try: matrix["svpt"] += int(float(m[3]))
                except: pass
                try: 
                    _1stin = int(float(m[4]))
                    matrix["1stin"] += _1stin
                    if surf == "Hard": surfaces["Hard"]["1stin"] += _1stin
                except: pass
                try: 
                    _ace = int(float(m[5]))
                    matrix["ace"] += _ace
                    if surf == "Grass": surfaces["Grass"]["ace"] += _ace
                    recent_aces.append(_ace)
                except: pass
                try: matrix["df"] += int(float(m[6]))
                except: pass
                try: 
                    _bpsaved = int(float(m[7]))
                    _bpfaced = int(float(m[8]))
                    matrix["bpsaved"] += _bpsaved
                    matrix["bpfaced"] += _bpfaced
                    if surf == "Hard": 
                        surfaces["Hard"]["bpsaved"] += _bpsaved
                        surfaces["Hard"]["bpfaced"] += _bpfaced
                except: pass
                
                # Matrix Return Stats (Opponent served)
                try: 
                    _opp_svpt = int(float(m[9]))
                    _opp_1stwon = int(float(m[17]))
                    _opp_2ndwon = int(float(m[18]))
                    matrix["opp_svpt"] += _opp_svpt
                    matrix["opp_svwon"] += (_opp_1stwon + _opp_2ndwon)
                    if surf == "Clay":
                        surfaces["Clay"]["retpt"] += _opp_svpt
                        surfaces["Clay"]["retwon"] += (_opp_svpt - (_opp_1stwon + _opp_2ndwon))
                except: pass
                try:
                    matrix["opp_bpsaved"] += int(float(m[13]))
                    matrix["opp_bpfaced"] += int(float(m[14]))
                except: pass
                
                if surf == "Hard":
                    try: surfaces["Hard"]["svpt"] += int(float(m[3]))
                    except: pass
            else:
                surfaces[surf]["l"] += 1
                
                # Matrix Server Stats
                try: matrix["svpt"] += int(float(m[9]))
                except: pass
                try: 
                    _1stin = int(float(m[10]))
                    matrix["1stin"] += _1stin
                    if surf == "Hard": surfaces["Hard"]["1stin"] += _1stin
                except: pass
                try: 
                    _ace = int(float(m[11]))
                    matrix["ace"] += _ace
                    if surf == "Grass": surfaces["Grass"]["ace"] += _ace
                    recent_aces.append(_ace)
                except: pass
                try: matrix["df"] += int(float(m[12]))
                except: pass
                try: 
                    _bpsaved = int(float(m[13]))
                    _bpfaced = int(float(m[14]))
                    matrix["bpsaved"] += _bpsaved
                    matrix["bpfaced"] += _bpfaced
                    if surf == "Hard": 
                        surfaces["Hard"]["bpsaved"] += _bpsaved
                        surfaces["Hard"]["bpfaced"] += _bpfaced
                except: pass
                
                # Matrix Return Stats (Opponent served)
                try: 
                    _opp_svpt = int(float(m[3]))
                    _opp_1stwon = int(float(m[15]))
                    _opp_2ndwon = int(float(m[16]))
                    matrix["opp_svpt"] += _opp_svpt
                    matrix["opp_svwon"] += (_opp_1stwon + _opp_2ndwon)
                    if surf == "Clay":
                        surfaces["Clay"]["retpt"] += _opp_svpt
                        surfaces["Clay"]["retwon"] += (_opp_svpt - (_opp_1stwon + _opp_2ndwon))
                except: pass
                try:
                    matrix["opp_bpsaved"] += int(float(m[7]))
                    matrix["opp_bpfaced"] += int(float(m[8]))
                except: pass
                
                if surf == "Hard":
                    try: surfaces["Hard"]["svpt"] += int(float(m[9]))
                    except: pass
                    
        # Compute final percentages
        def pct(part, total): return round((part / total) * 100, 1) if total > 0 else 0
        
        # Surface Computations
        h_w = surfaces["Hard"]["w"]
        h_l = surfaces["Hard"]["l"]
        h_win_pct = pct(h_w, h_w + h_l)
        h_1st_pct = pct(surfaces["Hard"]["1stin"], surfaces["Hard"]["svpt"])
        h_bp_pct = pct(surfaces["Hard"]["bpsaved"], surfaces["Hard"]["bpfaced"])
        
        c_w = surfaces["Clay"]["w"]
        c_l = surfaces["Clay"]["l"]
        c_win_pct = pct(c_w, c_w + c_l)
        c_ret_pct = pct(surfaces["Clay"]["retwon"], surfaces["Clay"]["retpt"])
        # Use simple return metric for clay secondary stat
        
        g_w = surfaces["Grass"]["w"]
        g_l = surfaces["Grass"]["l"]
        g_win_pct = pct(g_w, g_w + g_l)
        g_ace_match = round(surfaces["Grass"]["ace"] / surfaces["Grass"]["matches"], 1) if surfaces["Grass"]["matches"] > 0 else 0
        
        # Matrix Computations
        m_1st_in = pct(matrix["1stin"], matrix["svpt"])
        m_ace_match = round(matrix["ace"] / matrix["matches"], 1) if matrix["matches"] > 0 else 0
        m_bpsaved = pct(matrix["bpsaved"], matrix["bpfaced"])
        m_df_match = round(matrix["df"] / matrix["matches"], 1) if matrix["matches"] > 0 else 0
        
        m_ret_won = pct(matrix["opp_svpt"] - matrix["opp_svwon"], matrix["opp_svpt"])
        m_bpconv = pct(matrix["opp_bpfaced"] - matrix["opp_bpsaved"], matrix["opp_bpfaced"])
        m_ret_games = round((matrix["opp_svpt"] - matrix["opp_svwon"]) / 4, 1) # proxy for return winners since we lack it
        m_tiebreaks = matrix["matches"] # Proxy for unforced errors
        
        # Fetch the 10 most recent matches to guarantee correct latest data
        recent_matches_query = text("""
            SELECT tourney_name, tourney_date, winner_id, w_ace, l_ace
            FROM matches
            WHERE winner_id = :pid OR loser_id = :pid
            ORDER BY tourney_date DESC
            LIMIT 10
        """)
        recent_matches = con.execute(recent_matches_query, {"pid": player_id}).fetchall()
        
        real_recent_aces = []
        recent_tourneys = []
        recent_dates = []
        for r in recent_matches:
            try:
                aces = int(float(r[3])) if r[2] == player_id else int(float(r[4]))
            except Exception as e:
                print(f"Missing or invalid ace data for match in {r[0]} on {r[1]}")
                aces = 0
            real_recent_aces.append(aces)
            recent_tourneys.append(r[0])
            recent_dates.append(r[1])
        
        # Reverse to display oldest-to-newest left-to-right (chronological)
        real_recent_aces.reverse()
        recent_tourneys.reverse()
        recent_dates.reverse()
        
        # Format bar chart data
        chart_data = [{"match": i+1, "aces": a, "tourney_name": t, "tourney_date": d} for i, (a, t, d) in enumerate(zip(real_recent_aces, recent_tourneys, recent_dates))]

        return {
            "data": {
                "surfaces": {
                    "Hard": {"win_pct": h_win_pct, "stat1_label": "1ST SERVE %", "stat1_val": h_1st_pct, "stat2_label": "BP SAVED %", "stat2_val": h_bp_pct, "matches": surfaces["Hard"]["w"] + surfaces["Hard"]["l"]},
                    "Clay": {"win_pct": c_win_pct, "stat1_label": "RETURN PTS %", "stat1_val": c_ret_pct, "stat2_label": "MATCHES WON", "stat2_val": c_w, "matches": surfaces["Clay"]["w"] + surfaces["Clay"]["l"]},
                    "Grass": {"win_pct": g_win_pct, "stat1_label": "ACES / MATCH", "stat1_val": g_ace_match, "stat2_label": "MATCHES WON", "stat2_val": g_w, "matches": surfaces["Grass"]["matches"]}
                },
                "matrix": {
                    "serve": [
                        {"label": "1ST SERVE IN", "val": f"{m_1st_in}%"},
                        {"label": "ACES PER MATCH", "val": str(m_ace_match)},
                        {"label": "BREAK POINTS SAVED", "val": f"{m_bpsaved}%"},
                        {"label": "DOUBLE FAULTS", "val": str(m_df_match)}
                    ],
                    "return": [
                        {"label": "RETURN PTS WON", "val": f"{m_ret_won}%"},
                        {"label": "BREAK CONVERSION", "val": f"{m_bpconv}%"},
                        {"label": "OPP BP FACED", "val": str(matrix["opp_bpfaced"])}, 
                        {"label": "MATCHES PLAYED", "val": str(matrix["matches"])}
                    ]
                },
                "chart": chart_data
            }
        }

@app.get("/matches")
def get_matches(limit: int = 10, surface: str = None, year: str = None):
    with engine.connect() as con:
        sql = "SELECT tourney_name, surface, tourney_date, winner_id, loser_id, score FROM matches WHERE 1=1"
        params = {"limit": limit}
        if surface:
            sql += " AND surface = :surface"
            params["surface"] = surface
        if year:
            sql += " AND tourney_date LIKE :year"
            params["year"] = f"{year}%"
        sql += " LIMIT :limit"
        result = con.execute(text(sql), params)
        matches = []
        for row in result:
            matches.append({
                "tournament": row.tourney_name,
                "surface": row.surface,
                "date": row.tourney_date,
                "winner_id": row.winner_id,
                "loser_id": row.loser_id,
                "score": row.score
            })
        return {"data": matches}

@app.get("/h2h")
def get_h2h(player1_id: str, player2_id: str):
    with engine.connect() as con:
        query = text("""
            SELECT winner_id, loser_id, tourney_name, tourney_date, score, surface
            FROM matches
            WHERE (winner_id = :p1 AND loser_id = :p2) 
               OR (winner_id = :p2 AND loser_id = :p1)
            ORDER BY tourney_date DESC
        """)
        result = con.execute(query, {"p1": player1_id, "p2": player2_id})
        p1_wins = 0
        p2_wins = 0
        match_history = []
        for row in result:
            if row.winner_id == player1_id:
                p1_wins += 1
            else:
                p2_wins += 1
            match_history.append({
                "tournament": row.tourney_name,
                "date": row.tourney_date,
                "surface": row.surface,
                "winner_id": row.winner_id,
                "loser_id": row.loser_id,
                "score": row.score
            })
        return {
            "head_to_head": {
                "player1_id": player1_id,
                "player2_id": player2_id,
                "player1_wins": p1_wins,
                "player2_wins": p2_wins,
                "total_matches": p1_wins + p2_wins
            },
            "matches": match_history
        }

BASE_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
MODEL_PATH = os.path.join(BASE_DIR, 'final_xgb_model.json')
STATES_PATH = os.path.join(BASE_DIR, 'current_player_states.pkl')

ml_model = None
player_states = None

if os.path.exists(MODEL_PATH) and os.path.exists(STATES_PATH):
    try:
        ml_model = xgb.XGBClassifier()
        ml_model.load_model(MODEL_PATH)
        with open(STATES_PATH, 'rb') as f:
            player_states = pickle.load(f)
        print("Successfully loaded XGBoost model and player states.")
    except Exception as e:
        print(f"Failed to load ML artifacts: {e}")

class PredictionRequest(BaseModel):
    p1_id: str
    p2_id: str
    surface: str = "Hard"

@app.post("/api/predict")
def predict_match(req: PredictionRequest):
    if ml_model is None or player_states is None:
        raise HTTPException(status_code=503, detail="Prediction model is not currently available.")
    
    elo_overall = player_states.get('elo_overall', {})
    elo_surface = player_states.get('elo_surface', {})
    hist_all = player_states.get('history_overall', {})
    hist_surf = player_states.get('history_surface', {})
    latest_rank = player_states.get('latest_rank', {})
    
    surface = 'Hard' if req.surface == 'Carpet' else req.surface
    
    p1_elo = elo_overall.get(req.p1_id, 1500)
    p2_elo = elo_overall.get(req.p2_id, 1500)
    p1_surf_elo = elo_surface.get((req.p1_id, surface), 1500)
    p2_surf_elo = elo_surface.get((req.p2_id, surface), 1500)
    
    def calc_win_pct(hist):
        return sum(hist)/len(hist) if hist else 0.5
        
    p1_recent = calc_win_pct(hist_all.get(req.p1_id, []))
    p2_recent = calc_win_pct(hist_all.get(req.p2_id, []))
    p1_surf_recent = calc_win_pct(hist_surf.get((req.p1_id, surface), []))
    p2_surf_recent = calc_win_pct(hist_surf.get((req.p2_id, surface), []))
    
    p1_rank = latest_rank.get(req.p1_id, 9999)
    p2_rank = latest_rank.get(req.p2_id, 9999)
    
    p1_blended = 0.7 * p1_elo + 0.3 * p1_surf_elo
    p2_blended = 0.7 * p2_elo + 0.3 * p2_surf_elo
    
    features = pd.DataFrame([{
        'p1_rank': p1_rank,
        'p2_rank': p2_rank,
        'p1_blended_elo': p1_blended,
        'p2_blended_elo': p2_blended,
        'p1_recent_win_pct': p1_recent,
        'p2_recent_win_pct': p2_recent,
        'p1_surface_win_pct': p1_surf_recent,
        'p2_surface_win_pct': p2_surf_recent
    }])
    
    prob_p1 = ml_model.predict_proba(features)[0, 1]
    
    return {
        "p1_id": req.p1_id,
        "p2_id": req.p2_id,
        "surface": req.surface,
        "prob_p1_win": float(prob_p1),
        "prob_p2_win": float(1 - prob_p1)
    }
