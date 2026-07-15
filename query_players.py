import pandas as pd
from sqlalchemy import create_engine

engine = create_engine('postgresql://postgres:admin@localhost:5432/tennis_db')
with engine.connect() as conn:
    df = pd.read_sql("""
        SELECT player_id, name_first, name_last 
        FROM players 
        WHERE name_last ILIKE '%%connell%%' 
           OR name_last ILIKE '%%zand%%' 
           OR name_last ILIKE '%%jong%%' 
           OR name_last ILIKE '%%donald%%' 
           OR name_last ILIKE '%%cabe%%'
    """, conn)
    print(df)
