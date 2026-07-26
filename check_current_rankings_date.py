import pandas as pd
from sqlalchemy import create_engine, text

engine = create_engine('postgresql://postgres:admin@localhost:5432/tennis_db')

# Check if current_rankings has any timestamp or fetched_at column
with engine.connect() as con:
    cols = con.execute(text("""
        SELECT column_name FROM information_schema.columns 
        WHERE table_name='current_rankings'
    """)).fetchall()
    print("current_rankings columns:", [c[0] for c in cols])
    
    # Get first few rows to inspect data
    sample = con.execute(text("SELECT * FROM current_rankings LIMIT 3")).fetchall()
    for r in sample:
        print(r)

# Also check the CSV directly for any date fields in the data
df = pd.read_csv(r'e:\Project\tennis\csv\rapidapi_atp_current_rankings.csv', dtype=str)
print("\nCSV columns:", list(df.columns))
print("\nFirst row:")
print(df.iloc[0].to_dict())
