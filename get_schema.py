import pandas as pd
from sqlalchemy import create_engine, text

DB_USER = "postgres"
DB_PASS = "admin"
DB_HOST = "localhost"
DB_PORT = "5432"
DB_NAME = "tennis_db"
engine = create_engine(f"postgresql://{DB_USER}:{DB_PASS}@{DB_HOST}:{DB_PORT}/{DB_NAME}")

with engine.connect() as con:
    tables = con.execute(text("SELECT table_name FROM information_schema.tables WHERE table_schema='public'")).fetchall()
    for t in tables:
        t_name = t[0]
        print(f"--- TABLE: {t_name} ---")
        cols = con.execute(text("SELECT column_name, data_type FROM information_schema.columns WHERE table_name = :tname"), {"tname": t_name}).fetchall()
        for c in cols:
            print(f"- {c[0]}: {c[1]}")
        print()
