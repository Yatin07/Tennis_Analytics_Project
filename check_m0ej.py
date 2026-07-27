from sqlalchemy import create_engine, text
engine = create_engine('postgresql://postgres:admin@localhost:5432/tennis_db')
with engine.connect() as con:
    res = con.execute(text("SELECT tourney_name, tourney_date, surface, winner_id, loser_id FROM matches WHERE (winner_id='M0EJ' OR loser_id='M0EJ') AND surface='Grass'")).fetchall()
    print('M0EJ Grass Matches:', res)
