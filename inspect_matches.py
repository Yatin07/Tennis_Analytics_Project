import pandas as pd
from sqlalchemy import create_engine
import traceback
from datetime import timedelta

def query_db(query):
    engine = create_engine('postgresql://postgres:admin@localhost:5432/tennis_db')
    with engine.connect() as conn:
        return pd.read_sql(query, conn)

def get_points(tourney_level, round_reached, draw_size):
    # Grand Slam
    if tourney_level == 'G':
        points = {'W':2000, 'F':1200, 'SF':720, 'QF':360, 'R16':180, 'R32':90, 'R64':45, 'R128':10}
        return points.get(round_reached, 0)
    # Masters 1000
    if tourney_level == 'M':
        points = {'W':1000, 'F':600, 'SF':360, 'QF':180, 'R16':90, 'R32':45, 'R64':25, 'R128':10}
        return points.get(round_reached, 0)
    # ATP 500 or 250? Sackmann data uses 'A' for both but usually we can tell by draw_size or name, wait...
    # Wait, Sackmann uses 'A' for Tour-level. But 'tourney_name' or something?
    # Actually, ATP 500 tournaments give 500 to winner, ATP 250 give 250.
    # We might need to differentiate A tournaments.
    # Let's just return 0 for now and inspect the data.
    return 0

def main():
    try:
        # Just inspect what levels exist
        print("Levels in matches table:")
        df_levels = query_db("SELECT tourney_level, COUNT(*) FROM matches GROUP BY tourney_level")
        print(df_levels)
        
        # Look at how 'A' tournaments differ
        print("\nSample 'A' tournaments:")
        df_a = query_db("SELECT DISTINCT tourney_name, tourney_level, draw_size FROM matches WHERE tourney_level='A' LIMIT 20")
        print(df_a)
        
        # Look at the Tourney Finals (ATP Finals) tourney_level
        print("\nATP Finals:")
        df_f = query_db("SELECT DISTINCT tourney_name, tourney_level FROM matches WHERE tourney_name ILIKE '%finals%' LIMIT 10")
        print(df_f)
        
    except Exception as e:
        traceback.print_exc()

if __name__ == "__main__":
    main()
