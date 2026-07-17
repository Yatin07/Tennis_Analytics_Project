import urllib.request
import json

try:
    res = urllib.request.urlopen("http://localhost:8000/kpis")
    kpis = json.loads(res.read())['data']
    print("--- KPIs ---")
    print(f"Points Leader: {kpis['points_leader_name']} ({kpis['points_leader_pts']})")
    print(f"Biggest Mover: {kpis['biggest_mover_name']} ({kpis['biggest_mover_pos']})")
    print(f"Active Players: {kpis['active_players']}")
    print(f"Tournaments Tracked: {kpis['tournaments_syncing']}")
    
    res2 = urllib.request.urlopen("http://localhost:8000/player/S0AG/full_profile")
    prof = json.loads(res2.read())['data']
    print("\n--- SINNER PROFILE ---")
    print(f"Image URL: {prof['image_url']}")
    print(f"Surface W-L: {prof.get('surface_records', 'Not found')}")
    print(f"Stats: {prof.get('stats', 'Not found')}")
    print(f"League Avg: {prof.get('league_avg', 'Not found')}")
except Exception as e:
    print(f"Error: {e}")
