import pandas as pd
from sqlalchemy import create_engine, text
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

def calc_points_for_date(target_date, engine):
    start_date = target_date - timedelta(days=364)
    start_str = start_date.strftime('%Y%m%d')
    end_str = target_date.strftime('%Y%m%d')
    
    with engine.connect() as conn:
        query = f"""
        SELECT tourney_id, tourney_level, round, winner_id, loser_id 
        FROM matches 
        WHERE tourney_date >= '{start_str}' AND tourney_date <= '{end_str}'
        """
        matches = pd.read_sql(query, conn)
        
    player_tourney = []
    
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
        
    res_order = {'R128':1, 'R64':2, 'R32':3, 'R16':4, 'QF':5, 'SF':6, 'F':7, 'W':8, 'RR':0, 'BR':0}
    df['res_val'] = df['result'].map(res_order).fillna(0)
    
    idx = df.groupby(['player_id', 'tourney_id'])['res_val'].idxmax()
    best_results = df.loc[idx].copy()
    best_results['points'] = best_results.apply(lambda x: get_points(x['level'], x['result']), axis=1)
    
    player_pts = best_results.groupby('player_id')['points'].sum().reset_index()
    player_pts = player_pts.sort_values('points', ascending=False).reset_index(drop=True)
    player_pts['ranking'] = player_pts['points'].rank(method='min', ascending=False)
    
    # We don't want rank 9999 for players with 0 points, but let's just keep players > 0 points
    player_pts = player_pts[player_pts['points'] > 0].copy()
    
    # Format for DB insert
    player_pts['ranking_date'] = target_date.strftime('%Y%m%d')
    player_pts['source'] = 'reconstructed_from_matches'
    
    return player_pts[['ranking_date', 'player_id', 'ranking', 'points', 'source']].rename(columns={'points': 'ranking_points'})

def main():
    print("--- Starting 2026 Gap Reconstruction ---")
    engine = create_engine('postgresql://postgres:admin@localhost:5432/tennis_db')
    
    with engine.connect() as conn:
        # Check max date in rankings_master
        max_date_str = conn.execute(text("SELECT MAX(ranking_date) FROM rankings_master")).scalar()
        print(f"Max date in rankings_master: {max_date_str}")
        
        # Check max date in matches to know when to stop
        max_match_str = conn.execute(text("SELECT MAX(tourney_date) FROM matches")).scalar()
        print(f"Max match date: {max_match_str}")
        
    if not max_match_str:
        print("No match data found.")
        return
        
    # Start the Monday after the max rankings date
    start_date = datetime.strptime(max_date_str, '%Y%m%d')
    
    # If the last ranking was a Monday (e.g. 2026-01-19), the next one is 7 days later
    # Just to be safe, find the first Monday after max_date
    current_date = start_date + timedelta(days=7)
    while current_date.weekday() != 0: # 0 is Monday
        current_date += timedelta(days=1)
        
    end_date = datetime.strptime(max_match_str, '%Y%m%d') + timedelta(days=7) # allow a week after last match
    
    all_reconstructed = []
    weeks_added = 0
    
    print(f"Generating weekly rankings from {current_date.strftime('%Y-%m-%d')} to {end_date.strftime('%Y-%m-%d')}")
    
    while current_date <= end_date:
        df_week = calc_points_for_date(current_date, engine)
        if not df_week.empty:
            all_reconstructed.append(df_week)
            weeks_added += 1
            print(f"Generated {len(df_week)} ranks for week {current_date.strftime('%Y-%m-%d')}")
        current_date += timedelta(days=7)
        
    if all_reconstructed:
        final_df = pd.concat(all_reconstructed, ignore_index=True)
        print(f"\nTotal rows generated: {len(final_df)}")
        
        with engine.connect() as conn:
            # Delete any existing reconstructed rows to be safe
            conn.execute(text("DELETE FROM rankings_master WHERE source = 'reconstructed_from_matches'"))
            conn.commit()
            
        print("Inserting into rankings_master...")
        final_df.to_sql('rankings_master', engine, if_exists='append', index=False)
        print(f"Inserted successfully! Added {weeks_added} weeks.")
    else:
        print("No data generated.")

if __name__ == "__main__":
    main()
