# Data Import Pipeline — Technical Audit Record
# Tennis Analytics Project
# Last verified: 2026-07-25

---

## Pipeline Overview

Three separate data sources feed into two tables (rankings_master and current_rankings),
plus a fourth source for the core matches/players tables.

Verified row counts as of 2026-07-25:
  rankings_master:
    source=None (legacy, pre-2025 historical): 3,292,949 rows  (1973-2024)
    source=tennismylife_official:               106,335 rows    (2025-01-06 to 2026-01-19)
    source=reconstructed_from_matches:            5,628 rows    (2026-01-26 to 2026-06-22)
  current_rankings:                               100 rows      (live snapshot, ~July 2026)
  matches:                                    199,460 rows      (1967-12-28 to 2026-06-21)

---

## SOURCE 1: TML-Rankings-Database (2025 + early 2026 TML official data)

### Repo Acquisition
Command run in e:\Project\:
    git clone https://github.com/Tennismylife/TML-Rankings-Database.git

This created the directory:
    e:\Project\TML-Rankings-Database\

### Which Folder Was Used
USED:    TML-Rankings-Database\TML Rankings\2025.csv
USED:    TML-Rankings-Database\TML Rankings\2026.csv

IGNORED: TML-Rankings-Database\Official ATP Rankings\
REASON:  The "Official ATP Rankings" folder only goes up to 2025.csv
         (confirmed by directory listing: max file is 2025.csv, no 2026.csv).
         Since this folder is missing any 2026 data, it was fully excluded.
         Additionally, for 2025 data, we confirmed the TML Rankings files 
         were sufficient and internally consistent; there was no need to 
         cross-reference the Official ATP Rankings folder for the same period.

### Script
File: e:\Project\scripts\data_import\import_tml_rankings.py
(Also at original location: e:\Project\import_tml_rankings.py)

### Data Cleaning Steps Applied
1. Stray duplicate header rows:
   The CSV files contain rows mid-file where the literal column name appears
   as a data value (e.g. the "date" column contains the string "date").
   These are produced by the TML repo's CSV generation tool when it appends
   new weekly batches without checking for header repetition.
   
   Fix (import_tml_rankings.py, lines 31-38):
     date_col = df.columns[0]
     stray_mask = df[date_col] == date_col
     df = df[~stray_mask].copy()

2. Column renaming (lines 47-54):
     'date'   -> 'ranking_date'
     'rank'   -> 'ranking'
     'name'   -> 'name'  (kept, used for matching)
     'id'     -> 'player_id_tml'  (TML's internal alphanumeric IDs, e.g. "S0AG")
     'points' -> 'ranking_points'

3. Type coercion (lines 57-59):
     ranking_date  -> pd.to_datetime(..., format='%Y%m%d', errors='coerce')
     ranking       -> pd.to_numeric(..., errors='coerce')
     ranking_points -> pd.to_numeric(..., errors='coerce')
     Rows where ranking_date could not be parsed were dropped entirely.

### Name Matching Logic (TML name -> players table player_id)
TML Rankings files store player names as plain strings (e.g. "Jannik Sinner").
Our players table uses separate name_first and name_last columns with player_id
as the primary key. We cannot use TML's own player_id_tml column directly
because our players table was originally populated from a different source
(the TennisMyLife match CSVs) with a different ID format.

Matching logic (import_tml_rankings.py, lines 100-106):
  # Normalize both sides: lowercase, strip apostrophes, replace hyphens with spaces
  combined_df['match_name'] = (
      combined_df['name']
      .str.lower()
      .str.replace("'", "", regex=False)
      .str.replace("-", " ", regex=False)
  )
  players_db['match_name'] = (
      players_db['full_name']   # = name_first + ' ' + name_last
      .str.lower()
      .str.replace("'", "", regex=False)
      .str.replace("-", " ", regex=False)
  )
  merged = pd.merge(combined_df, players_db, on='match_name', how='left')

This handles:
  - O'Connell -> oconnell
  - van de Zandschulp -> van de zandschulp  (hyphen case; full name is un-hyphenated in TML)
  - McDonald -> matches if no punctuation involved
  Players who still fail to match after normalization are logged but SKIPPED —
  they are not inserted rather than inserted with a null player_id.

### Validation Before Import
  - Unique date check (lines 66-74): prints date range per year to confirm no date
    gaps or anomalies before insertion.
  - Tie behavior check (lines 76-91): for the first date in the dataset, confirms
    that any duplicate rank positions share identical point values (i.e. true ties,
    not a data corruption).
  - Missing player report (lines 108-116): prints unique names that failed matching.

### Decisions / Edge Cases
  - Duplicate-safe insertion: before each run, existing rows for the same dates
    with source='tennismylife_official' are deleted first, making the script safely
    re-runnable without creating duplicate rows.
  - The source flag 'tennismylife_official' was applied to all inserted rows.

### Final Row Count
  106,335 rows inserted.
  Date range: 20250106 to 20260119 (weekly snapshots, every Monday).

---

## SOURCE 2: Reconstruction from Matches (Jan 26 - Jun 22, 2026)

### Why This Was Needed
The TML Rankings Database 2026.csv only covers up to 2026-01-19.
The matches table covers up to 2026-06-21. This left a ~5-month gap in
rankings_master with no real weekly snapshots. We bridged this by
reconstructing approximate ATP rankings from match results.

### Script
File: e:\Project\scripts\data_import\reconstruct_2026_rankings.py
(Also at original location: e:\Project\reconstruct_2026_rankings.py)

### ATP Points Formula Implemented
Function: get_points(tourney_level, result) — lines 5-21

  Grand Slam ('G'):
    W=2000, F=1200, SF=720, QF=360, R16=180, R32=90, R64=45, R128=10
  Masters 1000 ('M'):
    W=1000, F=600, SF=360, QF=180, R16=90, R32=45, R64=25, R128=10
  ATP 500 ('500'):
    W=500, F=300, SF=180, QF=90, R16=45, R32=20
  ATP 250 ('250'):
    W=250, F=150, SF=90, QF=45, R16=20
  ATP Finals ('F'):
    W=1500, F=1000, SF=400, RR=200

  KNOWN LIMITATION: The "Best 19 tournaments" rule was not applied.
  The script sums all tournament points from the rolling 52-week window.
  This is the primary source of the 10-15% average undercount confirmed
  in validation (see below).

### Rolling Window Logic
  For each target date (weekly Monday): fetch all matches where
  tourney_date is in [target_date - 364 days, target_date].
  This mirrors the ATP's 52-week rolling window.

### Result Attribution
  Function: get_next_round(r) — line 24
  For each match: winner gets credited with one round ABOVE what they won
  (e.g. winning in SF → credited as 'F' result; winning the Final → 'W').
  Loser gets credited with the round they lost in (e.g. lost in QF → 'QF').
  Per player per tournament, only the best (deepest) round result is kept
  using idxmax() on a numeric result ordering.

### Validation Step
Script: e:\Project\scripts\data_import\validate_reconstruction.py

Tested against 4 real TML dates:
  '2025-03-10', '2025-06-16', '2025-09-01', '2025-11-24'

For each date, the script:
  1. Runs calc_points_for_date() to get the reconstructed points
  2. Queries rankings_master for real tennismylife_official points on the same date
  3. Merges on player_id and computes rank_diff and points_diff for top 20

Findings: Average ~10-15% undercount in points vs real data for top-20 players.
Some individual players showed wider spread (up to 50-100% off), attributed to:
  - Best-19 rule not applied
  - Tournaments with non-standard level codes being skipped

CONCLUSION: Because the validation confirmed systematic inaccuracy,
the reconstructed rows (2026-01-26 to 2026-06-22) are NOT used for
any live/current data. They are used ONLY for the Ranking Trajectory
chart on the Player Profile page (historical shape only, not point values).
current_rankings (RapidAPI) is the sole source for live rankings.

### Source Flag and Row Count
  source = 'reconstructed_from_matches'
  5,628 rows inserted.
  Date range: 20260126 to 20260622 (weekly Mondays).

---

## SOURCE 3: current_rankings (RapidAPI live snapshot)

### Endpoint
URL:  https://tennis-api-atp-wta-itf.p.rapidapi.com/tennis/v2/atp/ranking/singles
Plan: RapidAPI "Tennis API – ATP, WTA, ITF" (free tier)
Script: e:\Project\scripts\data_import\fetch_rapidapi_rankings.py

Headers used:
  X-RapidAPI-Key:  c79663b734mshe3f16cd56b18098p1f8467jsna4c85b39d02e
  X-RapidAPI-Host: tennis-api-atp-wta-itf.p.rapidapi.com

### Refresh Policy
This is a ONE-TIME STORED SNAPSHOT, not a live call on each dashboard request.
The script was run once manually, the top 100 rows were saved to:
  e:\Project\tennis\csv\rapidapi_atp_current_rankings.csv
That CSV was then bulk-loaded into current_rankings via import_to_postgres.py.

The dashboard backend (main.py) queries the current_rankings TABLE directly —
it does NOT call the RapidAPI on every page load. To update the live data, the
fetch script must be re-run manually and the table re-imported.

### Row Count
  100 rows (top 100 ATP singles players at time of snapshot).

### Parsing Logic in Backend (main.py)
The 'player' column stores a JSON-like stringified dict per row, e.g.:
  "{'name': 'Jannik Sinner', 'country': {'name': 'Italy', 'code': 'ITA'}, ...}"

Parsing (used in /kpis, /rankings, /player/{id}/full_profile endpoints):
  import ast
  p_info = ast.literal_eval(r[2])   # r[2] is the 'player' column value
  name = p_info.get('name', '')
  country = p_info.get('country', {}).get('name', 'Unknown')

This is used instead of json.loads() because the column uses single quotes
(Python dict literal format), not valid JSON double quotes.

---

## SOURCE 4: matches and players tables

### Original Source Files
Players:
  e:\Project\tennis\csv\players_detail.csv  (original TennisMyLife player export)
  -> upgraded to: players_detail_updated.csv  via upgrade_data.py

Matches (historical, pre-2025):
  e:\Project\tennis\csv\matches_master.csv  (TennisMyLife match history export)
  -> upgraded to: matches_master_updated.csv  via upgrade_data.py

Matches (2025 + 2026):
  e:\Project\tml_data\2025.csv
  e:\Project\tml_data\2026.csv
  (These are TennisMyLife annual match CSVs appended to the master)

### Upgrade Script
File: e:\Project\scripts\data_import\upgrade_matches_and_players.py

Key transforms:
  1. ID remapping: original numeric player IDs from the matches_master.csv were
     cross-referenced against an ATP_Database.csv (from TML) using name+DOB
     matching to reassign TML's alphanumeric IDs (e.g. "S0AG") as the canonical
     player_id across all tables.
  2. Column normalization for 2025/2026 CSVs: camelCase stat columns
     (w_1stIn, w_1stWon, etc.) renamed to lowercase to match master schema.
  3. Column alignment: any columns in 2025/2026 not in master were dropped;
     any columns in master missing from 2025/2026 were added as NaN.

### Initial Postgres Import
File: e:\Project\scripts\data_import\initial_postgres_import.py

Loaded: players_detail_updated.csv     -> players table (PRIMARY KEY player_id)
Loaded: matches_master_updated.csv     -> matches table (FK constraints on winner_id, loser_id)
Loaded: rapidapi_atp_current_rankings.csv -> current_rankings table
Loaded: rankings_master.csv            -> rankings_master table (initial pre-2025 load)

All files loaded via pandas .to_sql(..., if_exists='replace', index=False)
with dtype=str to prevent numeric ID truncation.

### Date Range
  Matches: 1967-12-28 to 2026-06-21 (199,460 total rows)

---

## File Map: scripts/data_import/

  initial_postgres_import.py       — Bulk load all CSVs into Postgres (run once)
  upgrade_matches_and_players.py   — ID remapping + 2025/2026 match append
  import_tml_rankings.py           — TML Rankings 2025+2026 -> rankings_master
  reconstruct_2026_rankings.py     — Gap-fill Jan-Jun 2026 via ATP points formula
  validate_reconstruction.py       — Compare reconstructed vs real points (4 test dates)
  fetch_rapidapi_rankings.py       — One-time fetch of top-100 from RapidAPI -> CSV
