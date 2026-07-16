import pandas as pd
from sqlalchemy import create_engine
from datetime import datetime, timedelta

def get_points(tourney_level, result):
    if tourney_level == 'G':
        pts = {'W':2000, 'F':1200, 'SF':720, 'QF':360, 'R16':180, 'R32':90, 'R64':45, 'R128':10}
        return pts.get(result, 0)
    elif tourney_level == 'M':
        pts = {'W':1000, 'F':600, 'SF':360, 'QF':180, 'R16':90, 'R32':45, 'R64':25, 'R128':10}
        return pts.get(result, 0)
    elif tourney_level == '500':
        pts = {'W':500, 'F':300, 'SF':180, 'QF':90, 'R16':45, 'R32':20, 'R64':0}
        return pts.get(result, 0)
    elif tourney_level == '250':
        pts = {'W':250, 'F':150, 'SF':90, 'QF':45, 'R16':20, 'R32':0, 'R64':0}
        return pts.get(result, 0)
    elif tourney_level == 'F':
        pts = {'W':1500, 'F':1000, 'SF':400, 'RR':200}
        return pts.get(result, 0)
    return 0

def get_next_round(r):
    order = {'R128':'R64', 'R64':'R32', 'R32':'R16', 'R16':'QF', 'QF':'SF', 'SF':'F', 'F':'W', 'RR':'RR', 'BR':'BR'}
    return order.get(r, r)

def calc_points_for_date(target_date_str):
    target_date = datetime.strptime(target_date_str, '%Y-%m-%d')
    start_date = target_date - timedelta(days=364)
    
    start_str = start_date.strftime('%Y%m%d')
    end_str = target_date.strftime('%Y%m%d')
    
    engine = create_engine('postgresql://postgres:admin@localhost:5432/tennis_db')
    with engine.connect() as conn:
        query = f"""
        SELECT tourney_id, tourney_level, round, winner_id, loser_id 
        FROM matches 
        WHERE tourney_date >= '{start_str}' AND tourney_date <= '{end_str}'
        """
        matches = pd.read_sql(query, conn)
        
    player_tourney = []
    
    # Evaluate every match
    for _, row in matches.iterrows():
        t_id = row['tourney_id']
        t_level = row['tourney_level']
        r = row['round']
        w = row['winner_id']
        l = row['loser_id']
        
        if t_level not in ['G', 'M', '500', '250', 'F']:
            continue
            
        w_res = get_next_round(r)
        l_res = r
        
        player_tourney.append({'player_id': w, 'tourney_id': t_id, 'level': t_level, 'result': w_res})
        player_tourney.append({'player_id': l, 'tourney_id': t_id, 'level': t_level, 'result': l_res})
        
    df = pd.DataFrame(player_tourney)
    if df.empty:
        return pd.DataFrame()
        
    # Order results to find max round
    res_order = {'R128':1, 'R64':2, 'R32':3, 'R16':4, 'QF':5, 'SF':6, 'F':7, 'W':8, 'RR':0, 'BR':0}
    df['res_val'] = df['result'].map(res_order).fillna(0)
    
    # For each player in each tournament, find their max result
    idx = df.groupby(['player_id', 'tourney_id'])['res_val'].idxmax()
    best_results = df.loc[idx].copy()
    
    # Assign points
    best_results['points'] = best_results.apply(lambda x: get_points(x['level'], x['result']), axis=1)
    
    # Sum points per player (Best 19 rule omitted for basic approximation)
    player_pts = best_results.groupby('player_id')['points'].sum().reset_index()
    player_pts = player_pts.sort_values('points', ascending=False).reset_index(drop=True)
    
    # Assign rank
    player_pts['calc_rank'] = player_pts['points'].rank(method='min', ascending=False)
    
    return player_pts

def validate(target_date_str):
    print(f"--- Validating {target_date_str} ---")
    calc = calc_points_for_date(target_date_str)
    
    target_date_db = target_date_str.replace('-', '')
    engine = create_engine('postgresql://postgres:admin@localhost:5432/tennis_db')
    with engine.connect() as conn:
        real = pd.read_sql(f"""
        SELECT player_id, ranking as real_rank, ranking_points as real_points 
        FROM rankings_master 
        WHERE ranking_date = '{target_date_db}' 
          AND source = 'tennismylife_official'
        """, conn)
        
    if real.empty:
        print("No real data found for this date.")
        return
        
    real['real_rank'] = pd.to_numeric(real['real_rank'], errors='coerce')
    real['real_points'] = pd.to_numeric(real['real_points'], errors='coerce')
    
    comp = pd.merge(real, calc, on='player_id', how='left').fillna({'points': 0, 'calc_rank': 9999})
    comp = comp.sort_values('real_rank')
    
    comp['rank_diff'] = comp['calc_rank'] - comp['real_rank']
    comp['points_diff'] = comp['points'] - comp['real_points']
    
    print(comp[['player_id', 'real_rank', 'calc_rank', 'rank_diff', 'real_points', 'points', 'points_diff']].head(20))
    
    # Average absolute diffs
    top20 = comp.head(20)
    print(f"Top 20 Avg Rank Diff: {top20['rank_diff'].abs().mean():.1f}")
    print(f"Top 20 Avg Pts Diff: {top20['points_diff'].abs().mean():.1f}")
    print("\n")

def main():
    dates_to_test = ['2025-03-10', '2025-06-16', '2025-09-01', '2025-11-24']
    for d in dates_to_test:
        validate(d)

if __name__ == "__main__":
    main()
