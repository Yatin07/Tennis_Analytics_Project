from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from sqlalchemy import create_engine, text
import ast
from datetime import datetime

# 1. Initialize the FastAPI app
app = FastAPI(title="Tennis ATP API")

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
    with engine.connect() as con:
        # Get active players count
        players_result = con.execute(text("SELECT COUNT(*) FROM players")).scalar()
        
        # Get points leader from current_rankings
        rankings_result = con.execute(text("SELECT point, player FROM current_rankings ORDER BY CAST(point AS INTEGER) DESC LIMIT 1")).fetchone()
        
        points_leader = "Unknown"
        points = 0
        if rankings_result:
            try:
                points = int(rankings_result[0])
                player_dict = ast.literal_eval(rankings_result[1])
                points_leader = player_dict.get('name', 'Unknown')
            except:
                pass
                
        return {
            "data": {
                "points_leader_name": points_leader,
                "points_leader_pts": points,
                "biggest_mover_name": "Ben Shelton", # Static placeholder
                "biggest_mover_pos": "+12",
                "active_players": players_result,
                "tournaments_syncing": 84
            }
        }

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
def get_player_full_profile(player_id: str, year: str = "2024"):
    """Aggregates all data needed for the Player Profile Dashboard."""
    with engine.connect() as con:
        # 1. Basic Info
        p_query = text("SELECT name_first, name_last, hand, height, ioc, dob FROM players WHERE player_id = :pid")
        player_row = con.execute(p_query, {"pid": player_id}).fetchone()
        
        if not player_row:
            return {"error": "Player not found"}
            
        first_name, last_name, hand, height, ioc, dob = player_row
        
        # Calculate Age/DOB String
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
                
        # 2. Get Rank and Points (from current_rankings for Live stats)
        # For simplicity, we'll search by name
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
                
        # 3. YTD Win/Loss & Titles
        ytd_query = text("""
            SELECT 
                SUM(CASE WHEN winner_id = :pid THEN 1 ELSE 0 END) as wins,
                SUM(CASE WHEN loser_id = :pid THEN 1 ELSE 0 END) as losses,
                SUM(CASE WHEN winner_id = :pid AND round = 'F' THEN 1 ELSE 0 END) as titles
            FROM matches 
            WHERE tourney_date LIKE :year AND (winner_id = :pid OR loser_id = :pid)
        """)
        ytd_stats = con.execute(ytd_query, {"pid": player_id, "year": f"{year}%"}).fetchone()
        wins = int(ytd_stats[0]) if ytd_stats[0] else 0
        losses = int(ytd_stats[1]) if ytd_stats[1] else 0
        titles = int(ytd_stats[2]) if ytd_stats[2] else 0

        # 4. Last 5 Matches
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
            # convert 'Novak Djokovic' to 'N. DJOKOVIC'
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

        # Trajectory data for chart (from rankings_master historical archive)
        traj_query = text("""
            SELECT ranking_date, ranking, source
            FROM rankings_master
            WHERE player_id = :pid
            ORDER BY ranking_date DESC
            LIMIT 12
        """)
        traj_rows = con.execute(traj_query, {"pid": player_id}).fetchall()
        
        trajectory = []
        for r in reversed(traj_rows):  # Reverse to have chronological order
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
                "ytd_wins": wins,
                "ytd_losses": losses,
                "titles": titles,
                "last_5": last_5,
                "trajectory": trajectory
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
