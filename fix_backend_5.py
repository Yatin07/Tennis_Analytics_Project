import sys

file_path = r'e:\Project\Backend\main.py'
with open(file_path, 'r', encoding='utf-8') as f:
    content = f.read()

new_endpoint = '''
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
        
        # Format bar chart data
        chart_data = [{"match": i+1, "aces": a} for i, a in enumerate(recent_aces[-10:])]

        return {
            "data": {
                "surfaces": {
                    "Hard": {"win_pct": h_win_pct, "stat1_label": "1ST SERVE %", "stat1_val": h_1st_pct, "stat2_label": "BP SAVED %", "stat2_val": h_bp_pct},
                    "Clay": {"win_pct": c_win_pct, "stat1_label": "RETURN PTS %", "stat1_val": c_ret_pct, "stat2_label": "MATCHES WON", "stat2_val": c_w},
                    "Grass": {"win_pct": g_win_pct, "stat1_label": "ACES / MATCH", "stat1_val": g_ace_match, "stat2_label": "MATCHES WON", "stat2_val": g_w}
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
'''

content = content.replace('@app.get("/matches")', new_endpoint + '\n@app.get("/matches")')

with open(file_path, 'w', encoding='utf-8') as f:
    f.write(content)

print("Added /performance route.")
