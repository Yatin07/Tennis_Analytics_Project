import ast
from sqlalchemy import create_engine, text

engine = create_engine('postgresql://postgres:admin@localhost:5432/tennis_db')

with engine.connect() as con:

    # ============================================================
    # ISSUE 1: TERENCE ATMANE (A0GC) GRASS MATH
    # Reproduce EXACTLY what the backend does for his Grass data
    # ============================================================
    player_id = "A0GC"
    year = "2026"

    print("=== ISSUE 1: Raw Grass data for Terence Atmane (A0GC) ===")
    
    # Step 1: What does the /performance endpoint query? Reproduce it verbatim
    ytd_query = text(
        "SELECT winner_id, loser_id, surface, "
        "w_svpt, w_1stin, w_ace, w_df, w_bpsaved, w_bpfaced, "
        "l_svpt, l_1stin, l_ace, l_df, l_bpsaved, l_bpfaced, "
        "w_1stwon, w_2ndwon, l_1stwon, l_2ndwon "
        "FROM matches "
        "WHERE tourney_date LIKE :year AND (winner_id = :pid OR loser_id = :pid)"
    )
    matches = con.execute(ytd_query, {"pid": player_id, "year": f"{year}%"}).fetchall()
    
    print(f"Total 2026 matches for A0GC: {len(matches)}")
    for i, m in enumerate(matches):
        is_win = (m[0] == player_id)
        surf = m[2]
        print(f"  Match {i+1}: surface={surf}, winner_id={m[0]}, loser_id={m[1]}, is_win={is_win}")
    
    # Step 2: Filter to Grass specifically
    grass_matches = [m for m in matches if m[2] == 'Grass']
    print(f"\nGrass matches only: {len(grass_matches)}")
    grass_wins = sum(1 for m in grass_matches if m[0] == player_id)
    grass_losses = len(grass_matches) - grass_wins
    print(f"  Wins: {grass_wins}, Losses: {grass_losses}")
    print(f"  Computed win_pct: {round(grass_wins/(grass_wins+grass_losses)*100,1) if (grass_wins+grass_losses) > 0 else 0}")

    # Step 3: What did the match-count SQL filter return (from verify script)?
    print("\nWhat SQL count filter used in verify_part23.py returned:")
    count_sql = text(
        "SELECT p.player_id, p.name_first || ' ' || p.name_last "
        "FROM matches m JOIN players p ON m.winner_id = p.player_id "
        "WHERE m.surface = 'Grass' AND m.tourney_date LIKE '2026%' "
        "GROUP BY p.player_id, p.name_first, p.name_last "
        "HAVING COUNT(*) < 3 LIMIT 1"
    )
    res = con.execute(count_sql).fetchone()
    print(f"  Player returned by WINNER filter: {res}")
    print("  NOTE: This SQL only counts matches WHERE winner_id=player_id, NOT loser_id!")
    
    # Step 4: Show winner+loser count for Atmane
    full_count = con.execute(text(
        "SELECT COUNT(*) FROM matches "
        "WHERE surface='Grass' AND tourney_date LIKE '2026%' "
        "AND (winner_id = 'A0GC' OR loser_id = 'A0GC')"
    )).scalar()
    winner_count = con.execute(text(
        "SELECT COUNT(*) FROM matches "
        "WHERE surface='Grass' AND tourney_date LIKE '2026%' "
        "AND winner_id = 'A0GC'"
    )).scalar()
    print(f"\nFull (winner OR loser) Grass matches: {full_count}")
    print(f"As winner only: {winner_count}")
    print(f"As loser: {full_count - winner_count}")

    print("\n\n=== ISSUE 2: Last 10 matches with REAL dates for Sinner (S0AG) ===")
    recent_q = text(
        "SELECT tourney_name, tourney_date, winner_id, loser_id, w_ace, l_ace "
        "FROM matches "
        "WHERE winner_id = :pid OR loser_id = :pid "
        "ORDER BY tourney_date DESC LIMIT 10"
    )
    rows = con.execute(recent_q, {"pid": "S0AG"}).fetchall()
    print("(Reversed for chart display, i.e. oldest→newest left to right):")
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
