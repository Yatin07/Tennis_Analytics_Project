import sys
import re

file_path = r'e:\Project\Backend\main.py'
with open(file_path, 'r', encoding='utf-8') as f:
    content = f.read()

# 1. Update backend route to accept history param and handle invalid player_id fallback
old_def = '''@app.get("/player/{player_id}/full_profile")
def get_player_full_profile(player_id: str, year: str = "2026"):
    """Aggregates all data needed for the Player Profile Dashboard."""
    with engine.connect() as con:
        p_query = text("SELECT name_first, name_last, hand, height, ioc, dob, image_url FROM players WHERE player_id = :pid")
        player_row = con.execute(p_query, {"pid": player_id}).fetchone()
        
        if not player_row:
            return {"error": "Player not found"}'''

new_def = '''@app.get("/player/{player_id}/full_profile")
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
                    lookup_name = name.lower()
                    p_match = con.execute(text("SELECT player_id FROM players WHERE LOWER(name_first || ' ' || name_last) = :nm LIMIT 1"), {"nm": lookup_name}).fetchone()
                    if p_match:
                        player_id = p_match[0]
                        player_row = con.execute(p_query, {"pid": player_id}).fetchone()
                except: pass
                
        if not player_row:
            return {"error": "Player not found"}'''

content = content.replace(old_def, new_def)

# 2. Update the trajectory logic to respect history="YEAR"
old_traj = '''        filtered_rows = []
        for r in traj_rows:
            date_str = str(r[0])
            if len(date_str) >= 6:
                month_key = date_str[:6]
                if month_key not in seen_months:
                    seen_months.add(month_key)
                    filtered_rows.append(r)
            if len(filtered_rows) == 12:
                break'''

new_traj = '''        filtered_rows = []
        for r in traj_rows:
            date_str = str(r[0])
            if len(date_str) >= 6:
                month_key = date_str[:6]
                if month_key not in seen_months:
                    seen_months.add(month_key)
                    filtered_rows.append(r)
            if history == "MONTH" and len(filtered_rows) == 12:
                break'''

content = content.replace(old_traj, new_traj)

with open(file_path, 'w', encoding='utf-8') as f:
    f.write(content)

print("Backend fallback and history toggle implemented.")
