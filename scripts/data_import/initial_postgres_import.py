import pandas as pd
from sqlalchemy import create_engine, text

# ==========================================
# 1. SETUP POSTGRES CONNECTION
# ==========================================
# We define our connection credentials here. These act as our "keys" to the database.
DB_USER = "postgres"
DB_PASS = "admin"
DB_HOST = "localhost"
DB_PORT = "5432"
DB_NAME = "tennis_db"  # Make sure this database is created in pgAdmin first!

# create_engine acts as our secure bridge/tunnel to PostgreSQL.
# The string format is: postgresql://[user]:[password]@[host]:[port]/[database]
engine = create_engine(f"postgresql://{DB_USER}:{DB_PASS}@{DB_HOST}:{DB_PORT}/{DB_NAME}")

def import_data():
    # ==========================================
    # 2. LOAD DATASETS FROM CSV (Data Ingestion)
    # ==========================================
    print("Loading datasets into memory using Pandas...")
    
    # We use pd.read_csv() to read the file from our hard drive into Python's memory.
    # The 'dtype=str' argument tells Pandas to treat all columns as text (strings) initially.
    # This prevents Pandas from accidentally deleting leading zeros in IDs or misinterpreting numbers.
    df_players = pd.read_csv(r'e:\Project\tennis\csv\players_detail_updated.csv', dtype=str)
    df_matches = pd.read_csv(r'e:\Project\tennis\csv\matches_master_updated.csv', dtype=str)
    
    # Adding the new files you requested:
    df_current_ranking = pd.read_csv(r'e:\Project\tennis\csv\rapidapi_atp_current_rankings.csv', dtype=str)
    df_flags = pd.read_csv(r'e:\Project\tennis\csv\flags_iso (1).csv', dtype=str)
    df_rankings_master = pd.read_csv(r'e:\Project\tennis\csv\rankings_master.csv', dtype=str)

    # ==========================================
    # 3. IMPORT TO POSTGRESQL (Table Creation & Insertion)
    # ==========================================
    # The to_sql() command is the magic function that does two things at once:
    # 1. It creates the table in PostgreSQL based on the column names in the CSV.
    # 2. It inserts all the rows of data.
    #
    # Parameters explained:
    # 'players' -> The name of the table that will be created in PostgreSQL.
    # engine -> The connection bridge we set up above.
    # if_exists='replace' -> If a table named 'players' already exists, delete it and make a new one.
    # index=False -> Pandas keeps an internal row number (0, 1, 2...). We don't want to save this in the database.

    # --- IMPORT PLAYERS ---
    print("Importing Players to PostgreSQL...")
    df_players.to_sql('players', engine, if_exists='replace', index=False)
    
    # After importing, we use raw SQL to add a "Primary Key". 
    # A Primary Key is a rule that says "player_id must be completely unique, no duplicates allowed."
    with engine.begin() as con:
        con.execute(text('ALTER TABLE players ADD PRIMARY KEY (player_id);'))
    print("✅ Players imported successfully!")

    # --- IMPORT MATCHES ---
    print("Importing Matches to PostgreSQL (this will take a few minutes)...")
    df_matches.to_sql('matches', engine, if_exists='replace', index=False)
    
    # Here we add "Foreign Keys". This tells the database:
    # "The winner_id in the matches table MUST exist as a player_id in the players table."
    # This ensures data integrity (you can't have a match won by a non-existent player).
    with engine.begin() as con:
        con.execute(text('''
            ALTER TABLE matches 
            ADD CONSTRAINT fk_winner FOREIGN KEY (winner_id) REFERENCES players (player_id);
        '''))
        con.execute(text('''
            ALTER TABLE matches 
            ADD CONSTRAINT fk_loser FOREIGN KEY (loser_id) REFERENCES players (player_id);
        '''))
    print("✅ Matches imported successfully!")

    # --- IMPORT NEW TABLES ---
    
    # Import Current Rankings
    print("Importing Current Rankings to PostgreSQL...")
    df_current_ranking.to_sql('current_rankings', engine, if_exists='replace', index=False)
    print("✅ Current Rankings imported successfully!")

    # Import Flags
    print("Importing Flags to PostgreSQL...")
    df_flags.to_sql('flags_iso', engine, if_exists='replace', index=False)
    print("✅ Flags imported successfully!")

    # Import Rankings Master
    print("Importing Rankings Master to PostgreSQL...")
    df_rankings_master.to_sql('rankings_master', engine, if_exists='replace', index=False)
    print("✅ Rankings Master imported successfully!")

    print("🎉 Database migration complete!")

if __name__ == '__main__':
    import_data()
