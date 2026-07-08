from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from sqlalchemy import create_engine, text

# 1. Initialize the FastAPI app
app = FastAPI(title="Tennis ATP API")

# Allow React to fetch data from this API
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"], # In production, this should be your frontend URL
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# 2. Database Connection setup (Same as your import script!)
DB_USER = "postgres"
DB_PASS = "admin"
DB_HOST = "localhost"
DB_PORT = "5432"
DB_NAME = "tennis_db" 

engine = create_engine(f"postgresql://{DB_USER}:{DB_PASS}@{DB_HOST}:{DB_PORT}/{DB_NAME}")

# 3. Create your first endpoint (A simple test)
@app.get("/")
def read_root():
    return {"message": "Welcome to the Tennis ATP Backend!"}

# 4. Create the /rankings endpoint
@app.get("/rankings")
def get_rankings(limit: int = 10):
    """
    This endpoint fetches the top players from the database.
    """
    # Open a connection to the database
    with engine.connect() as con:
        # We use standard SQL to grab the top players.
        # We use limit to only grab the top 10 (or whatever number is passed)
        query = text("""
            SELECT player_id, name_first, name_last, height, ioc 
            FROM players 
            LIMIT :limit
        """)
        
        # Execute the query and pass the 'limit' variable safely
        result = con.execute(query, {"limit": limit})
        
        # Convert the raw database rows into a nice Python list of dictionaries
        players = []
        for row in result:
            players.append({
                "id": row.player_id,
                "first_name": row.name_first,
                "last_name": row.name_last,
                "height": row.height,
                "country": row.ioc
            })
            
        return {"data": players}

# 5. Create a dynamic endpoint to get a specific player
@app.get("/player/{player_id}")
def get_player(player_id: str):
    """
    This endpoint fetches the profile of a single player using their unique ID.
    """
    with engine.connect() as con:
        # We use a WHERE clause to find the exact player
        query = text("""
            SELECT player_id, name_first, name_last, hand, height, ioc, dob
            FROM players 
            WHERE player_id = :player_id
        """)
        
        # We pass the player_id from the URL into the SQL query
        result = con.execute(query, {"player_id": player_id}).fetchone()
        
        # If the database couldn't find the player, return an error
        if not result:
            return {"error": "Player not found!"}
            
        # Otherwise, format the data into JSON and return it
        return {
            "data": {
                "id": result.player_id,
                "first_name": result.name_first,
                "last_name": result.name_last,
                "dominant_hand": result.hand,
                "height": result.height,
                "country": result.ioc,
                "date_of_birth": result.dob
            }
        }

# 6. Create an endpoint to get matches with multiple filters
@app.get("/matches")
def get_matches(limit: int = 10, surface: str = None, year: str = None):
    """
    This endpoint fetches matches, allowing optional filtering by surface and year.
    """
    with engine.connect() as con:
        # Start with the base query. (1=1 is a trick to make adding AND statements easier)
        sql = "SELECT tourney_name, surface, tourney_date, winner_id, loser_id, score FROM matches WHERE 1=1"
        params = {"limit": limit}
        
        # Dynamically add filters if the user provided them in the URL
        if surface:
            sql += " AND surface = :surface"
            params["surface"] = surface
            
        if year:
            # tourney_date is usually '20260102'. We check if it starts with the year using LIKE.
            sql += " AND tourney_date LIKE :year"
            params["year"] = f"{year}%"
            
        # Add the limit at the very end
        sql += " LIMIT :limit"
        
        # Execute the dynamic query
        result = con.execute(text(sql), params)
        
        matches = []
        for row in result:
            matches.append({
                "tournament": row.tourney_name,
                "surface": row.surface,
                "date": row.tourney_date,
                "winner_id": row.winner_id,
                "loser_id": row.loser_id,
                "score": row.score
            })
            
        return {"data": matches}

# 7. Create an endpoint for Head-to-Head (H2H) comparison
@app.get("/h2h")
def get_h2h(player1_id: str, player2_id: str):
    """
    This endpoint compares the head-to-head match records between two players.
    """
    with engine.connect() as con:
        # SQL to find all matches where these two players played each other
        query = text("""
            SELECT winner_id, loser_id, tourney_name, tourney_date, score, surface
            FROM matches
            WHERE (winner_id = :p1 AND loser_id = :p2) 
               OR (winner_id = :p2 AND loser_id = :p1)
            ORDER BY tourney_date DESC
        """)
        
        result = con.execute(query, {"p1": player1_id, "p2": player2_id})
        
        # We will keep track of who won how many times
        p1_wins = 0
        p2_wins = 0
        match_history = []
        
        for row in result:
            # Tally the wins
            if row.winner_id == player1_id:
                p1_wins += 1
            else:
                p2_wins += 1
                
            # Keep a log of the matches
            match_history.append({
                "tournament": row.tourney_name,
                "date": row.tourney_date,
                "surface": row.surface,
                "winner_id": row.winner_id,
                "loser_id": row.loser_id,
                "score": row.score
            })
            
        # Return a neatly packaged summary + history
        return {
            "head_to_head": {
                "player1_id": player1_id,
                "player2_id": player2_id,
                "player1_wins": p1_wins,
                "player2_wins": p2_wins,
                "total_matches": p1_wins + p2_wins
            },
            "matches": match_history
        }
