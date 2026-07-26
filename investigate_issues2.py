import ast
from sqlalchemy import create_engine, text

engine = create_engine('postgresql://postgres:admin@localhost:5432/tennis_db')

with engine.connect() as con:
    print("\n\n=== ISSUE 2: Last 10 matches with REAL dates for Sinner (S0AG) ===")
    recent_q = text(
        "SELECT tourney_name, tourney_date, winner_id, loser_id, w_ace, l_ace "
        "FROM matches "
        "WHERE winner_id = :pid OR loser_id = :pid "
        "ORDER BY tourney_date DESC LIMIT 10"
    )
    rows = con.execute(recent_q, {"pid": "S0AG"}).fetchall()
    print("(Reversed for chart display, i.e. oldest to newest left to right):")
    for i, r in enumerate(reversed(rows)):
        aces = int(float(r[4])) if r[2] == "S0AG" else int(float(r[5]))
        print(f"  match_{i+1}: tourney={r[0]}, date={r[1]}, winner={r[2]}, aces={aces}")

    print("\n\n=== ISSUE 3: Active Players Count Shift ===")
    import datetime
    one_year_ago = (datetime.datetime.now() - datetime.timedelta(days=365)).strftime("%Y%m%d")
    count = con.execute(text(
        "SELECT COUNT(DISTINCT id) FROM ("
        "  SELECT winner_id as id FROM matches WHERE tourney_date >= :date "
        "  UNION "
        "  SELECT loser_id as id FROM matches WHERE tourney_date >= :date"
        ") sub"
    ), {"date": one_year_ago}).scalar()
    print(f"  Today's 365-day cutoff date: {one_year_ago}")
    print(f"  Current active_players count: {count}")
    print("  (Rolling window - count shifts daily as matches enter/leave the 365-day window)")
