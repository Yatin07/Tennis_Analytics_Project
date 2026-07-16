import pandas as pd
from sqlalchemy import create_engine

def main():
    print("Connecting to database...")
    engine = create_engine('postgresql://postgres:admin@localhost:5432/tennis_db')
    
    with engine.connect() as conn:
        print("Exporting full rankings_master table...")
        df_full = pd.read_sql("SELECT * FROM rankings_master ORDER BY ranking_date DESC, ranking ASC", conn)
        
        output_file = 'rankings_master_updated.csv'
        df_full.to_csv(output_file, index=False)
        print(f"Exported {len(df_full)} rows to {output_file}")

if __name__ == "__main__":
    main()
