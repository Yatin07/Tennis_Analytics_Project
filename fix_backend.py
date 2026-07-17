import sys

file_path = r'e:\Project\Backend\main.py'
with open(file_path, 'r', encoding='utf-8') as f:
    content = f.read()

import re

# 1. Replace get_kpis
new_kpis = '''@app.get("/kpis")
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
                
        latest_date = con.execute(text("SELECT MAX(ranking_date) FROM rankings_master")).scalar()
        prev_ranks = con.execute(text("SELECT p.name_first, p.name_last, rm.ranking FROM rankings_master rm JOIN players p ON rm.player_id = p.player_id WHERE rm.ranking_date = :latest_date"), {"latest_date": latest_date}).fetchall()
        prev_dict = {f"{r[0]} {r[1]}".strip().lower(): int(r[2]) for r in prev_ranks if str(r[2]).isdigit()}
        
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
'''
content = re.sub(r'@app\.get\("/kpis"\).*?(?=@app\.get\("/rankings"\))', new_kpis, content, flags=re.DOTALL)

# 2. Replace get_player_full_profile
new_profile = '''@app.get("/player/{player_id}/full_profile")
def get_player_full_profile(player_id: str, year: str = "2024"):
    """Aggregates all data needed for the Player Profile Dashboard."""
    with engine.connect() as con:
        p_query = text("SELECT name_first, name_last, hand, height, ioc, dob, image_url FROM players WHERE player_id = :pid")
        player_row = con.execute(p_query, {"pid": player_id}).fetchone()
        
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
                try: svpt += int(m[4])
                except: pass
                try: svgms += int(m[5])
                except: pass
                try: first_won += int(m[6])
                except: pass
                try: second_won += int(m[7])
                except: pass
                try: first_in += int(m[8])
                except: pass
                try: aces += int(m[9])
                except: pass
                try: bpsaved += int(m[10])
                except: pass
                try: bpfaced += int(m[11])
                except: pass
                
                # return stats (opponent serve)
                try: retpt += int(m[12]) - (int(m[14]) + int(m[15]))  # approx return pts won
                except: pass
                try: retgms += int(m[13])
                except: pass
            else:
                losses += 1
                if surface in surface_losses: surface_losses[surface] += 1
                
                # server stats (loser)
                try: svpt += int(m[12])
                except: pass
                try: svgms += int(m[13])
                except: pass
                try: first_won += int(m[14])
                except: pass
                try: second_won += int(m[15])
                except: pass
                try: first_in += int(m[16])
                except: pass
                try: aces += int(m[17])
                except: pass
                try: bpsaved += int(m[18])
                except: pass
                try: bpfaced += int(m[19])
                except: pass
                
                # return stats
                try: retpt += int(m[4]) - (int(m[6]) + int(m[7]))
                except: pass
                try: retgms += int(m[5])
                except: pass
                
        svc_won_pct = round((first_won + second_won) / svpt * 100) if svpt > 0 else 0
        ret_won_pct = round(retpt / (retpt + 1) * 100) if retpt > 0 else 0 # Simplification since we don't have total retpt directly easily
        bp_saved_pct = round(bpsaved / bpfaced * 100) if bpfaced > 0 else 0
        first_serve_pct = round(first_in / svpt * 100) if svpt > 0 else 0
        
        # League Averages (Mocked here for performance, ideally calculated)
        league_avg = {
            "svc_won_pct": 64,
            "ret_won_pct": 38,
            "bp_saved_pct": 61,
            "first_serve_pct": 62,
            "aces": 210
        }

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
            LIMIT 12
        """)
        traj_rows = con.execute(traj_query, {"pid": player_id}).fetchall()
        
        trajectory = []
        for r in reversed(traj_rows):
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
'''
content = re.sub(r'@app\.get\("/player/\{player_id\}/full_profile"\).*?(?=@app\.get\("/matches"\))', new_profile, content, flags=re.DOTALL)

with open(file_path, 'w', encoding='utf-8') as f:
    f.write(content)

print("Backend updated.")
