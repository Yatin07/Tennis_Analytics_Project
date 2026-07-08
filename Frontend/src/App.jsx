import React, { useState, useEffect } from 'react';
import './App.css';

function App() {
  // 1. STATE: We use useState to hold the data we get from the backend.
  // We start with an empty array [] because we have no players yet.
  const [players, setPlayers] = useState([]);
  
  // We also keep track of whether the data is currently loading.
  const [loading, setLoading] = useState(true);

  // 2. EFFECT: useEffect runs specific code exactly once when the page first loads.
  useEffect(() => {
    // We define an async function to go fetch the data over the internet/network
    const fetchRankings = async () => {
      try {
        // Go to our FastAPI backend and ask for the top 15 rankings
        const response = await fetch('http://localhost:8000/rankings?limit=15');
        const json = await response.json();
        
        // Save the data into our 'players' state variable
        setPlayers(json.data);
      } catch (error) {
        console.error("Failed to fetch rankings:", error);
      } finally {
        // Whether it succeeded or failed, we are no longer loading
        setLoading(false);
      }
    };

    // Execute the function we just defined
    fetchRankings();
  }, []); // The empty bracket [] means "Only do this ONCE when the app starts"

  return (
    <div className="app-container">
      {/* Sidebar Navigation */}
      <aside className="sidebar">
        <div>
          <h2 className="title-gradient">ATP Analytics</h2>
          <p style={{ color: 'var(--text-secondary)', fontSize: '0.875rem', marginTop: '8px' }}>
            Pro Tennis Dashboard
          </p>
        </div>
        
        <nav style={{ display: 'flex', flexDirection: 'column', gap: '16px' }}>
          <a href="#" style={{ color: 'var(--accent-primary)', textDecoration: 'none', fontWeight: 500 }}>
            Global Overview
          </a>
          <a href="#" style={{ color: 'var(--text-secondary)', textDecoration: 'none' }}>
            Player Profiles
          </a>
          <a href="#" style={{ color: 'var(--text-secondary)', textDecoration: 'none' }}>
            Head-to-Head
          </a>
        </nav>
      </aside>

      {/* Main Content Area */}
      <main className="main-content">
        <header style={{ marginBottom: '40px' }}>
          <h1>Dashboard Overview</h1>
          <p style={{ color: 'var(--text-secondary)' }}>Welcome to the next generation of tennis analytics.</p>
        </header>

        {/* The Data Table inside our Glass Panel */}
        <div className="glass-panel" style={{ padding: '32px' }}>
          <h2 style={{ marginBottom: '24px' }}>Top ATP Rankings</h2>
          
          {loading ? (
            <p>Loading rankings from database...</p>
          ) : (
            <table style={{ width: '100%', borderCollapse: 'collapse', textAlign: 'left' }}>
              <thead>
                <tr style={{ borderBottom: '1px solid var(--glass-border)', color: 'var(--text-secondary)' }}>
                  <th style={{ padding: '12px 8px' }}>Rank</th>
                  <th style={{ padding: '12px 8px' }}>Player Name</th>
                  <th style={{ padding: '12px 8px' }}>Country</th>
                  <th style={{ padding: '12px 8px' }}>Height (cm)</th>
                </tr>
              </thead>
              <tbody>
                {players.map((player, index) => (
                  <tr key={player.id} style={{ borderBottom: '1px solid var(--glass-border)' }}>
                    <td style={{ padding: '16px 8px', fontWeight: 'bold' }}>{index + 1}</td>
                    <td style={{ padding: '16px 8px' }}>
                      {player.first_name} {player.last_name}
                    </td>
                    <td style={{ padding: '16px 8px' }}>{player.country}</td>
                    <td style={{ padding: '16px 8px' }}>{player.height}</td>
                  </tr>
                ))}
              </tbody>
            </table>
          )}
        </div>
      </main>
    </div>
  );
}

export default App;
