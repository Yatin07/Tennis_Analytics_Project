import pandas as pd
from sqlalchemy import create_engine
import os

def main():
    engine = create_engine('postgresql://postgres:admin@localhost:5432/tennis_db')
    
    with engine.connect() as conn:
        print("Exporting 2025 data...")
        df_2025 = pd.read_sql("SELECT * FROM rankings_master WHERE ranking_date >= '20250101' AND ranking_date <= '20251231'", conn)
        df_2025.to_csv('rankings_master_2025.csv', index=False)
        print(f"Exported {len(df_2025)} rows to rankings_master_2025.csv")
        
        print("Exporting 2026 data...")
        df_2026 = pd.read_sql("SELECT * FROM rankings_master WHERE ranking_date >= '20260101' AND ranking_date <= '20261231'", conn)
        df_2026.to_csv('rankings_master_2026.csv', index=False)
        print(f"Exported {len(df_2026)} rows to rankings_master_2026.csv")

if __name__ == "__main__":
    main()
