import pandas as pd
from sqlalchemy import create_engine

engine = create_engine('postgresql://postgres:admin@localhost:5432/tennis_db')

def run_query(title, query):
    print(f"\n=== {title} ===")
    df = pd.read_sql(query, engine)
    print(df.to_string(index=False))

with engine.connect() as con:
    # 1. STAT COLUMN COMPLETENESS BY ERA
    stat_cols = ['w_ace', 'w_svpt', 'w_1stin', 'w_bpsaved', 'w_bpfaced', 
                 'l_ace', 'l_svpt', 'l_1stin', 'l_bpsaved', 'l_bpfaced']
    
    # Generate case statements for non-null/non-blank checking
    # Assuming columns are varchar
    stat_check = " + ".join([f"(CASE WHEN {c} IS NOT NULL AND {c} != '' THEN 1 ELSE 0 END)" for c in stat_cols])
    
    q1_decade = f"""
    SELECT 
        CASE WHEN LENGTH(tourney_date) >= 4 THEN SUBSTRING(tourney_date FROM 1 FOR 3) || '0s' ELSE 'Unknown' END as decade,
        COUNT(*) as total_matches,
        ROUND(AVG(({stat_check}) * 100.0 / {len(stat_cols)}), 2) as avg_stat_completeness_pct
    FROM matches
    GROUP BY 1
    ORDER BY 1
    """
    run_query("1a. STAT COLUMN COMPLETENESS BY DECADE", q1_decade)
    
    q1_level = f"""
    SELECT 
        tourney_level,
        COUNT(*) as total_matches,
        ROUND(AVG(({stat_check}) * 100.0 / {len(stat_cols)}), 2) as avg_stat_completeness_pct
    FROM matches
    GROUP BY tourney_level
    ORDER BY total_matches DESC
    """
    run_query("1b. STAT COLUMN COMPLETENESS BY TOURNEY_LEVEL", q1_level)

    # 2. SCORE COLUMN ANOMALIES
    q2 = """
    SELECT 
        CASE WHEN LENGTH(tourney_date) >= 4 THEN SUBSTRING(tourney_date FROM 1 FOR 3) || '0s' ELSE 'Unknown' END as decade,
        COUNT(*) as anomalous_matches
    FROM matches
    WHERE score ILIKE '%%RET%%' OR score ILIKE '%%W/O%%' OR score ILIKE '%%DEF%%' OR score ILIKE '%%Def.%%'
    GROUP BY 1
    ORDER BY 1
    """
    run_query("2. SCORE COLUMN ANOMALIES (RET, W/O, DEF) BY DECADE", q2)

    # 3. TOURNEY_LEVEL DISTRIBUTION
    q3 = """
    SELECT tourney_level, COUNT(*) as match_count
    FROM matches
    GROUP BY tourney_level
    ORDER BY match_count DESC
    """
    run_query("3. TOURNEY_LEVEL DISTRIBUTION", q3)

    # 4. SURFACE DISTRIBUTION
    q4 = """
    SELECT surface, COUNT(*) as match_count
    FROM matches
    GROUP BY surface
    ORDER BY match_count DESC
    """
    run_query("4. SURFACE DISTRIBUTION", q4)

    # 5. CLEAN TRAINING WINDOW SIZE
    q5 = """
    SELECT 
        CASE WHEN tourney_date < '20260126' THEN 'Before 2026-01-26' ELSE 'On or After 2026-01-26' END as window,
        COUNT(*) as match_count
    FROM matches
    GROUP BY 1
    ORDER BY 1 DESC
    """
    run_query("5. CLEAN TRAINING WINDOW SIZE", q5)

    # 6. PLAYER MATCH-COUNT COVERAGE
    q6 = """
    WITH PlayerMatches AS (
        SELECT player_id, SUM(cnt) as match_count
        FROM (
            SELECT winner_id as player_id, COUNT(*) as cnt FROM matches GROUP BY winner_id
            UNION ALL
            SELECT loser_id as player_id, COUNT(*) as cnt FROM matches GROUP BY loser_id
        ) sub
        GROUP BY player_id
    )
    SELECT 
        SUM(CASE WHEN match_count >= 20 THEN 1 ELSE 0 END) as players_with_20_plus_matches,
        SUM(CASE WHEN match_count < 20 THEN 1 ELSE 0 END) as players_with_fewer_than_20_matches
    FROM PlayerMatches
    """
    run_query("6. PLAYER MATCH-COUNT COVERAGE", q6)

    # 7. NULL/BLANK winner_rank and loser_rank CHECK
    q7 = """
    SELECT 
        CASE WHEN LENGTH(tourney_date) >= 4 THEN SUBSTRING(tourney_date FROM 1 FOR 3) || '0s' ELSE 'Unknown' END as decade,
        COUNT(*) as total_matches,
        SUM(CASE WHEN winner_rank IS NULL OR winner_rank = '' OR loser_rank IS NULL OR loser_rank = '' THEN 1 ELSE 0 END) as missing_rank_matches,
        ROUND(SUM(CASE WHEN winner_rank IS NULL OR winner_rank = '' OR loser_rank IS NULL OR loser_rank = '' THEN 1 ELSE 0 END) * 100.0 / COUNT(*), 2) as missing_rank_pct
    FROM matches
    GROUP BY 1
    ORDER BY 1
    """
    run_query("7. MISSING RANK CHECK BY DECADE", q7)
