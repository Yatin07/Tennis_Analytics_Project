import React, { useState, useEffect } from 'react';
import { useNavigate } from 'react-router-dom';

function GlobalRankings() {
  const [players, setPlayers] = useState([]);
  const [kpis, setKpis] = useState(null);
  const [meta, setMeta] = useState(null);
  
  const [loadingRankings, setLoadingRankings] = useState(true);
  const [loadingKpis, setLoadingKpis] = useState(true);
  
  const [rankingLimit, setRankingLimit] = useState(10);
  const navigate = useNavigate();

  useEffect(() => {
    const fetchKpis = async () => {
      try {
        const API_URL = import.meta.env.VITE_API_URL || 'http://localhost:8000';
        const kpisRes = await fetch(`${API_URL}/kpis`);
        const kpisJson = await kpisRes.json();
        setKpis(kpisJson.data);
        
        const metaRes = await fetch(`${API_URL}/rankings/meta`);
        const metaJson = await metaRes.json();
        setMeta(metaJson);
      } catch (error) {
        console.error("Failed to fetch KPIs:", error);
      } finally {
        setLoadingKpis(false);
      }
    };
    fetchKpis();
  }, []);

  useEffect(() => {
    const fetchRankings = async () => {
      setLoadingRankings(true); 
      try {
        const API_URL = import.meta.env.VITE_API_URL || 'http://localhost:8000';
        const rankingsRes = await fetch(`${API_URL}/rankings?limit=${rankingLimit}`);
        const rankingsJson = await rankingsRes.json();
        setPlayers(rankingsJson.data);
      } catch (error) {
        console.error("Failed to fetch rankings:", error);
      } finally {
        setLoadingRankings(false);
      }
    };
    fetchRankings();
  }, [rankingLimit]); 

  return (
    <main className="content-scroll">
      
      <div className="page-header">
        <div>
          <h1 style={{ fontSize: '1.75rem', color: 'var(--dark-neutral)', marginBottom: '8px' }}>Global Rankings</h1>
          <p style={{ color: 'var(--text-secondary)', fontSize: '0.9rem', fontWeight: 500 }}>
            Rankings as of {meta ? meta.last_updated : '...'}
          </p>
        </div>
        <div style={{ display: 'flex', gap: '12px' }}>
          <button className="btn btn-outline">EXPORT DATA</button>
          <button className="btn btn-primary" onClick={() => alert("Server-side sync will be implemented here.")}>SYNC LIVE</button>
        </div>
      </div>

      {/* KPI Grid */}
      <div className="kpi-grid">
        <div className="kpi-card">
          <div style={{ fontSize: '32px', color: 'var(--primary)' }}>🏆</div>
          <div>
            <div style={{ fontSize: '0.7rem', color: 'var(--text-secondary)', fontWeight: 600, letterSpacing: '0.5px' }}>POINTS LEADER</div>
            <div style={{ fontSize: '1.25rem', fontWeight: 600, color: 'var(--dark-neutral)' }}>
              {loadingKpis ? 'Loading...' : kpis?.points_leader_name}
            </div>
            <div style={{ color: 'var(--primary)', fontWeight: 600, fontSize: '0.9rem' }}>
              {loadingKpis ? '...' : `${kpis?.points_leader_pts.toLocaleString()} PTS`}
            </div>
          </div>
        </div>
        
        <div className="kpi-card">
          <div style={{ fontSize: '32px', color: 'var(--secondary)' }}>📈</div>
          <div>
            <div style={{ fontSize: '0.7rem', color: 'var(--text-secondary)', fontWeight: 600, letterSpacing: '0.5px' }}>BIGGEST MOVER</div>
            <div style={{ fontSize: '1.25rem', fontWeight: 600, color: 'var(--dark-neutral)' }}>
              {loadingKpis ? 'Loading...' : kpis?.biggest_mover_name}
            </div>
            <div style={{ color: 'var(--secondary)', fontWeight: 600, fontSize: '0.9rem' }}>
              {loadingKpis ? '...' : kpis?.biggest_mover_pos}
            </div>
          </div>
        </div>

        <div className="kpi-card dark">
          <div style={{ fontSize: '32px' }}>🗄️</div>
          <div>
            <div style={{ fontSize: '0.7rem', color: '#94A3B8', fontWeight: 600, letterSpacing: '0.5px' }}>ACTIVE DATABASE</div>
            <div style={{ fontSize: '1.25rem', fontWeight: 600 }}>
              {loadingKpis ? 'Loading...' : `${kpis?.active_players.toLocaleString()} Players`}
            </div>
            <div style={{ color: 'var(--secondary)', fontSize: '0.9rem', fontWeight: 500 }}>
              {loadingKpis ? '...' : `${kpis?.tournaments_syncing} Tournaments Tracked`}
            </div>
          </div>
        </div>
      </div>

      {/* Main Grid: Filters & Table */}
      <div className="main-grid">
        {/* Filters Sidebar */}
        <div className="card" style={{ height: 'fit-content' }}>
          <h3 style={{ fontSize: '0.8rem', color: 'var(--text-secondary)', marginBottom: '24px', letterSpacing: '0.5px' }}>FILTERS</h3>
          
          <div style={{ marginBottom: '32px' }}>
            <label style={{ fontSize: '0.75rem', fontWeight: 600, color: 'var(--dark-neutral)', display: 'block', marginBottom: '12px' }}>COUNTRY / REGION</label>
            <select style={{ width: '100%', padding: '10px', borderRadius: '6px', border: '1px solid var(--border-light)', color: 'var(--text-primary)', fontFamily: 'inherit' }}>
              <option>All Regions</option>
            </select>
          </div>

          <div style={{ marginBottom: '32px' }}>
            <label style={{ fontSize: '0.75rem', fontWeight: 600, color: 'var(--dark-neutral)', display: 'block', marginBottom: '12px' }}>RANKING BRACKET</label>
            <div style={{ display: 'grid', gridTemplateColumns: '1fr 1fr', gap: '8px' }}>
              <button 
                className={rankingLimit === 10 ? "btn btn-primary" : "btn btn-outline"} 
                onClick={() => setRankingLimit(10)}
              >
                TOP 10
              </button>
              <button 
                className={rankingLimit === 50 ? "btn btn-primary" : "btn btn-outline"} 
                onClick={() => setRankingLimit(50)}
              >
                TOP 50
              </button>
              <button 
                className={rankingLimit === 100 ? "btn btn-primary" : "btn btn-outline"} 
                onClick={() => setRankingLimit(100)}
              >
                TOP 100
              </button>
              <button className="btn btn-outline">UNRANKED</button>
            </div>
          </div>
        </div>

        {/* Table */}
        <div className="card" style={{ padding: '0', overflow: 'hidden' }}>
          <table className="data-table">
            <thead>
              <tr>
                <th>Rank</th>
                <th>Player / Nationality</th>
                <th>Points</th>
                <th>Age</th>
                <th>Height</th>
              </tr>
            </thead>
            <tbody>
              {loadingRankings ? (
                <tr><td colSpan="5" style={{ textAlign: 'center', padding: '24px' }}>Loading Live Data...</td></tr>
              ) : (
                players.map((player) => (
                  <tr 
                    key={player.rank} 
                    style={{ cursor: 'pointer' }} 
                    onClick={() => navigate(`/player/${player.id}`)}
                    className="table-row-hover"
                  >
                    <td style={{ fontWeight: 700, color: 'var(--primary)' }}>{String(player.rank).padStart(2, '0')}</td>
                    <td>
                      <div style={{ fontWeight: 600, color: 'var(--dark-neutral)' }}>{player.first_name} {player.last_name}</div>
                      <div style={{ fontSize: '0.75rem', color: 'var(--text-secondary)', fontWeight: 500 }}>{player.country}</div>
                    </td>
                    <td style={{ fontWeight: 600, color: 'var(--dark-neutral)' }}>{player.points.toLocaleString()}</td>
                    <td style={{ fontWeight: 500, color: 'var(--dark-neutral)' }}>{player.age}</td>
                    <td style={{ fontWeight: 500, color: 'var(--dark-neutral)' }}>{player.height} cm</td>
                  </tr>
                ))
              )}
            </tbody>
          </table>
        </div>
      </div>

    </main>
  );
}

export default GlobalRankings;
