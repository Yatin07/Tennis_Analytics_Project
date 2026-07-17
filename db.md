# 🗄️ Database Schema (`tennis_db`)
This document outlines the structured architecture and exact columns of our PostgreSQL database.

## 1. `players` (Master Player List)
**Source CSV**: `e:\Project\tennis\csv\players_detail_updated.csv`
**Purpose**: Stores the core biographical and profile data for every tennis player.
*   **`player_id`** (VARCHAR, Primary Key): Unique alphanumeric ID (e.g., 'S0AG').
*   **`name_first`** (VARCHAR): First name.
*   **`name_last`** (VARCHAR): Last name.
*   **`hand`** (VARCHAR): Dominant hand ('R', 'L', 'U').
*   **`dob`** (VARCHAR): Date of birth (YYYYMMDD).
*   **`country`** (VARCHAR): Country name.
*   **`height`** (VARCHAR): Height in centimeters.
*   **`wikidata_id`** (VARCHAR): ID linking to Wikipedia data.
*   **`image_url`** (VARCHAR): URL to the player's profile image.
*   **`image_source`** (VARCHAR): Source of the image.
*   **`weight`** (VARCHAR): Weight in kg.
*   **`turnedpro`** (VARCHAR): Year turned professional.
*   **`birthplace`** (VARCHAR): City/country of birth.
*   **`coaches`** (VARCHAR): Name of current coaches.
*   **`backhand`** (VARCHAR): Backhand style (e.g., Two-Handed).
*   **`ioc`** (VARCHAR): 3-letter country code.

## 2. `matches` (Historical Match Data)
**Source CSV**: `e:\Project\tennis\csv\matches_master_updated.csv`
**Purpose**: Contains exhaustive historical match results and granular set-by-set stats.
*   **`tourney_id`** (VARCHAR): Unique ID for the tournament.
*   **`tourney_name`** (VARCHAR): Name of the event.
*   **`surface`** (VARCHAR): Court surface (Hard, Clay, Grass).
*   **`draw_size`** (VARCHAR): Number of players in the draw.
*   **`tourney_level`** (VARCHAR): Category of tournament (G, M, A, etc.).
*   **`tourney_date`** (VARCHAR): Start date of the tournament.
*   **`match_num`** (VARCHAR): Match sequence number.
*   **`winner_id`** (VARCHAR, FK): Links to `players.player_id`.
*   **`winner_seed`** (VARCHAR): Tournament seed of winner.
*   **`winner_entry`** (VARCHAR): Entry method (WC, Q, etc).
*   **`winner_name`** (VARCHAR): Name of the winner.
*   **`winner_hand`** (VARCHAR): Hand of winner.
*   **`winner_ht`** (VARCHAR): Height of winner.
*   **`winner_ioc`** (VARCHAR): Country code of winner.
*   **`winner_age`** (VARCHAR): Age of winner during match.
*   **`loser_id`** (VARCHAR, FK): Links to `players.player_id`.
*   **`loser_seed`** (VARCHAR): Tournament seed of loser.
*   **`loser_entry`** (VARCHAR): Entry method.
*   **`loser_name`** (VARCHAR): Name of the loser.
*   **`loser_hand`** (VARCHAR): Hand of loser.
*   **`loser_ht`** (VARCHAR): Height of loser.
*   **`loser_ioc`** (VARCHAR): Country code of loser.
*   **`loser_age`** (VARCHAR): Age of loser during match.
*   **`score`** (VARCHAR): Final match score (e.g., '6-3 6-4').
*   **`best_of`** (VARCHAR): Best of 3 or 5 sets.
*   **`round`** (VARCHAR): Stage of tournament (F, SF, QF, R16, etc).
*   **`minutes`** (VARCHAR): Match duration in minutes.
*   **`w_ace`** (VARCHAR): Winner Aces.
*   **`w_df`** (VARCHAR): Winner Double Faults.
*   **`w_svpt`** (VARCHAR): Winner Serve Points.
*   **`w_1stin`** (VARCHAR): Winner 1st Serves In.
*   **`w_1stwon`** (VARCHAR): Winner 1st Serve Points Won.
*   **`w_2ndwon`** (VARCHAR): Winner 2nd Serve Points Won.
*   **`w_svgms`** (VARCHAR): Winner Serve Games.
*   **`w_bpsaved`** (VARCHAR): Winner Break Points Saved.
*   **`w_bpfaced`** (VARCHAR): Winner Break Points Faced.
*   **`l_ace`** (VARCHAR): Loser Aces.
*   **`l_df`** (VARCHAR): Loser Double Faults.
*   **`l_svpt`** (VARCHAR): Loser Serve Points.
*   **`l_1stin`** (VARCHAR): Loser 1st Serves In.
*   **`l_1stwon`** (VARCHAR): Loser 1st Serve Points Won.
*   **`l_2ndwon`** (VARCHAR): Loser 2nd Serve Points Won.
*   **`l_svgms`** (VARCHAR): Loser Serve Games.
*   **`l_bpsaved`** (VARCHAR): Loser Break Points Saved.
*   **`l_bpfaced`** (VARCHAR): Loser Break Points Faced.
*   **`winner_rank`** (VARCHAR): Winner's ATP Rank.
*   **`winner_rank_points`** (VARCHAR): Winner's ATP Points.
*   **`loser_rank`** (VARCHAR): Loser's ATP Rank.
*   **`loser_rank_points`** (VARCHAR): Loser's ATP Points.
*   **`year`** (VARCHAR): Year of the match.

## 3. `current_rankings` (Live RapidAPI Data - ⚠️ DEPRECATED)
**Source CSV**: `e:\Project\tennis\csv\rapidapi_atp_current_rankings.csv`
**Purpose**: *Deprecated.* Previously used to store up-to-date live ranking points pulled from the API. We now use `rankings_master` (finding the MAX date) for live data to avoid messy JSON string parsing.
*   **`id`** (VARCHAR): RapidAPI specific ID.
*   **`date`** (VARCHAR): Date of the ranking update.
*   **`point`** (VARCHAR): Current ATP points.
*   **`position`** (VARCHAR): Current world rank. 
*   **`player`** (VARCHAR): A JSON string containing nested player details (caused severe parsing slowdowns).
*   **`rankingPoints`** (VARCHAR): Duplicate/mapped points column from API.

## 4. `rankings_master` (Historical & Live Rankings)
**Source CSV**: `e:\Project\tennis\csv\rankings_master_updated.csv`
**Purpose**: The single source of truth for both historical player rankings over the decades AND the live, current dashboard rankings (accessed via `MAX(ranking_date)`).
*   **`ranking_date`** (VARCHAR): Date the ranking was published.
*   **`player_id`** (VARCHAR): Links to `players.player_id`.
*   **`ranking`** (VARCHAR): The rank on that specific date.
*   **`ranking_points`** (VARCHAR): Points held on that date.
*   **`Year`** (VARCHAR): Derived Year.
*   **`Week`** (VARCHAR): Derived Week of the year.
*   **`Decade`** (VARCHAR): Derived Decade string.
*   **`RankBand`** (VARCHAR): Grouping string (e.g., '1-10', '11-50').
*   **`IsLatest`** (VARCHAR): Boolean flag string for most recent entry.
*   **`MaxRankingDate`** (VARCHAR): The latest available ranking date for that player.

## 5. `flags_iso` (Country Mappings)
**Source CSV**: `e:\Project\tennis\csv\flags_iso (1).csv`
**Purpose**: Helper table to map IOC codes to country names and Flag imagery URLs.
*   **`Country`** (VARCHAR): Full Country Name.
*   **`Alpha-2 code`** (VARCHAR): 2-letter ISO code.
*   **`Alpha-3 code`** (VARCHAR): 3-letter ISO code.
*   **`URL`** (VARCHAR): Image URL to the country's flag.

---

---

## 🔗 Schema Architecture & Internal Mappings

### 1. Schema Type: Fact Constellation (Galaxy Schema)
Our database architecture is classified as a **Fact Constellation (or Galaxy Schema)**. 
Unlike a simple Star Schema which has only *one* central fact table, a Galaxy Schema has *multiple* Fact tables that share common Dimension tables.
*   **Fact Tables** (Events/Metrics over time): `matches`, `rankings_master`, `current_rankings`
*   **Dimension Tables** (Entities/Attributes): `players`, `flags_iso`

Because all three of our Fact tables share the same core `players` Dimension table, they form a connected constellation of data. Furthermore, because `players` logically links to another dimension (`flags_iso`), it exhibits slight **Snowflake** characteristics.

### 2. Internal Column Mappings & Cardinality
Here is exactly how the tables internally map to each other, the columns used for the `JOIN`, and the mathematical relationship (Cardinality).

#### A. `players` ↔ `matches` (1-to-Many)
*   **Mapping**: `players.player_id` ⟷ `matches.winner_id` (and `matches.loser_id`)
*   **Cardinality**: **1-to-Many (1:N)**
*   **Description**: *One* player (1) can participate in *Many* (N) historical matches. During a SQL `JOIN`, the single `player_id` from the players table maps directly into the `winner_id` or `loser_id` columns in the matches table. (This constraint is strictly enforced by Foreign Keys).

#### B. `players` ↔ `rankings_master` (1-to-Many)
*   **Mapping**: `players.player_id` ⟷ `rankings_master.player_id`
*   **Cardinality**: **1-to-Many (1:N)**
*   **Description**: *One* player (1) will have *Many* (N) historical ranking records spanning across different weeks and years. 

#### C. `players` ↔ `current_rankings` (Deprecated)
*   **Mapping**: `players.name_first` + `players.name_last` ⟷ JSON Name inside `current_rankings.player`
*   **Cardinality**: **1-to-1 (1:1)**
*   **Description**: *Deprecated*. Previously, one player mapped to exactly one current ranking entry via a costly text-based JSON name match. We now pull live data directly from `rankings_master` via a clean `player_id` JOIN on the most recent date.

#### D. `players` ↔ `flags_iso` (Many-to-1)
*   **Mapping**: `players.ioc` ⟷ `flags_iso.Alpha-3 code`
*   **Cardinality**: **Many-to-1 (N:1)**
*   **Description**: *Many* (N) different players can belong to *One* (1) country. When the UI needs a country flag for Jannik Sinner (`ioc` = 'ITA'), it maps to the 'ITA' row in `flags_iso` to grab the single correct Flag URL.

### 3. Enforced Data Integrity Rules
To physically enforce this schema in PostgreSQL, we applied strict constraints:
1. **Primary Key**: `players.player_id` ensures no two players have the same ID.
2. **Foreign Keys**: `matches.winner_id` and `matches.loser_id` **must** exist in `players.player_id`. You cannot insert a match result for a fake player.
