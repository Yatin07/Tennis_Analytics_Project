import pandas as pd
from sqlalchemy import create_engine

# ==========================================
# 1. SETUP POSTGRES CONNECTION
# ==========================================
DB_USER = "postgres"
DB_PASS = "admin"
DB_HOST = "localhost"
DB_PORT = "5432"
DB_NAME = "tennis_db"

engine = create_engine(f"postgresql://{DB_USER}:{DB_PASS}@{DB_HOST}:{DB_PORT}/{DB_NAME}")

def import_updated_rankings():
    print("Loading rankings_master_updated.csv into memory...")
    df_rankings_master = pd.read_csv(r'e:\Project\tennis\csv\rankings_master_updated.csv', dtype=str)

    print("Importing Rankings Master to PostgreSQL...")
    df_rankings_master.to_sql('rankings_master', engine, if_exists='replace', index=False)
    print("✅ Rankings Master imported successfully!")

if __name__ == '__main__':
    import_updated_rankings()
