import React, { useState, useEffect } from 'react';
import './MatchPredictor.css';

export default function MatchPredictor() {
  const [players, setPlayers] = useState([]);
  const [p1Id, setP1Id] = useState('');
  const [p2Id, setP2Id] = useState('');
  const [surface, setSurface] = useState('Hard');
  
  const [loading, setLoading] = useState(false);
  const [prediction, setPrediction] = useState(null);
  const [error, setError] = useState(null);

  const API_URL = import.meta.env.VITE_API_URL || 'http://localhost:8000';

  useEffect(() => {
    fetch(`${API_URL}/rankings?limit=200`)
      .then(res => res.json())
      .then(data => {
        if (data.data) {
          // Filter out players without an ID
          const validPlayers = data.data.filter(p => p.id);
          // Sort alphabetically
          validPlayers.sort((a, b) => a.last_name.localeCompare(b.last_name));
          setPlayers(validPlayers);
        }
      })
      .catch(err => console.error("Error fetching players:", err));
  }, []);

  const handlePredict = async () => {
    if (!p1Id || !p2Id) {
      setError("Please select both players.");
      return;
    }
    if (p1Id === p2Id) {
      setError("Please select two different players.");
      return;
    }

    setLoading(true);
    setError(null);
    setPrediction(null);

    try {
      const response = await fetch(`${API_URL}/api/predict`, {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify({ p1_id: p1Id, p2_id: p2Id, surface })
      });

      if (!response.ok) {
        throw new Error("Prediction model is not currently available or an error occurred.");
      }

      const data = await response.json();
      setPrediction(data);
    } catch (err) {
      setError(err.message);
    } finally {
      setLoading(false);
    }
  };

  const getPlayerName = (id) => {
    const p = players.find(player => player.id === id);
    return p ? `${p.first_name} ${p.last_name}` : 'Unknown';
  };

  return (
    <div className="predictor-container">
      <header className="predictor-header">
        <h1>Match Predictor</h1>
        <p>Powered by Margin-of-Victory Elo & XGBoost</p>
      </header>

      <div className="predictor-card">
        <div className="matchup-selector">
          <div className="player-select-group">
            <label>Player 1</label>
            <select value={p1Id} onChange={(e) => setP1Id(e.target.value)}>
              <option value="">-- Select Player 1 --</option>
              {players.map(p => (
                <option key={`p1-${p.id}`} value={p.id}>
                  {p.last_name}, {p.first_name} (Rank {p.rank})
                </option>
              ))}
            </select>
          </div>

          <div className="vs-badge">VS</div>

          <div className="player-select-group">
            <label>Player 2</label>
            <select value={p2Id} onChange={(e) => setP2Id(e.target.value)}>
              <option value="">-- Select Player 2 --</option>
              {players.map(p => (
                <option key={`p2-${p.id}`} value={p.id}>
                  {p.last_name}, {p.first_name} (Rank {p.rank})
                </option>
              ))}
            </select>
          </div>
        </div>

        <div className="surface-selector">
          <label>Court Surface</label>
          <div className="surface-options">
            {['Hard', 'Clay', 'Grass'].map(s => (
              <button 
                key={s}
                className={`surface-btn ${surface === s ? 'active' : ''}`}
                onClick={() => setSurface(s)}
              >
                {s}
              </button>
            ))}
          </div>
        </div>

        <button 
          className="predict-action-btn" 
          onClick={handlePredict}
          disabled={loading}
        >
          {loading ? 'Analyzing Matchup...' : 'Predict Outcome'}
        </button>

        {error && <div className="error-message">{error}</div>}
      </div>

      {prediction && (
        <div className="prediction-results">
          <h2>Prediction Results</h2>
          <div className="probability-bar-container">
            <div className="player-label left">
              <strong>{getPlayerName(prediction.p1_id)}</strong>
              <span>{(prediction.prob_p1_win * 100).toFixed(1)}%</span>
            </div>
            
            <div className="probability-bar">
              <div 
                className="probability-fill" 
                style={{ width: `${prediction.prob_p1_win * 100}%` }}
              ></div>
            </div>
            
            <div className="player-label right">
              <span>{(prediction.prob_p2_win * 100).toFixed(1)}%</span>
              <strong>{getPlayerName(prediction.p2_id)}</strong>
            </div>
          </div>
          
          <div className="prediction-insight">
            <p>
              The model favors <strong>{prediction.prob_p1_win > prediction.prob_p2_win ? getPlayerName(prediction.p1_id) : getPlayerName(prediction.p2_id)}</strong> on {prediction.surface}.
            </p>
          </div>
        </div>
      )}
    </div>
  );
}
