import React from 'react';
import { BrowserRouter, Routes, Route, Link, useLocation } from 'react-router-dom';
import GlobalRankings from './pages/GlobalRankings';
import PlayerProfile from './pages/PlayerProfile';
import PerformanceAnalysis from './pages/PerformanceAnalysis';
import MatchPredictor from './pages/MatchPredictor';
import './App.css';

// Small wrapper component to get access to useLocation hook
function Layout() {
  const location = useLocation();

  return (
    <div className="app-layout">
      {/* Sidebar */}
      <aside className="sidebar">
        <div className="sidebar-logo">ACE ANALYTICS</div>
        <div style={{ padding: '0 24px', marginBottom: '32px', fontSize: '0.75rem', color: 'var(--text-secondary)' }}>
          V2.4.0-STABLE
        </div>
        
        <nav style={{ display: 'flex', flexDirection: 'column', gap: '8px' }}>
          <Link to="/" className={`nav-item ${location.pathname === '/' ? 'active' : ''}`}>
            Global Rankings
          </Link>
          <Link to="/player" className={`nav-item ${location.pathname.startsWith('/player') ? 'active' : ''}`}>
            Player Performance
          </Link>
          <Link to="/performance" className={`nav-item ${location.pathname.startsWith('/performance') ? 'active' : ''}`}>
            Performance Analysis
          </Link>
          <Link to="/predict" className={`nav-item ${location.pathname.startsWith('/predict') ? 'active' : ''}`}>
            Match Predictor
          </Link>
          <a className="nav-item">H2H Analysis</a>
          <a className="nav-item">Tournament Data</a>
        </nav>
      </aside>

      {/* Main Area */}
      <div className="main-area">
        {/* Topbar */}
        <header className="topbar">
          <input type="text" className="search-bar" placeholder="Search Player, Tournament, or Stat..." />
          <div style={{ display: 'flex', gap: '16px', alignItems: 'center' }}>
            <span style={{ color: 'var(--text-secondary)' }}>🔔</span>
            <span style={{ color: 'var(--text-secondary)' }}>⚙️</span>
            <div style={{ width: '32px', height: '32px', backgroundColor: 'var(--border-light)', borderRadius: '50%' }}></div>
          </div>
        </header>

        {/* Dynamic Route Content */}
        <Routes>
          <Route path="/" element={<GlobalRankings />} />
          <Route path="/player" element={<PlayerProfile />} />
          <Route path="/player/:id" element={<PlayerProfile />} />
          <Route path="/performance" element={<PerformanceAnalysis />} />
          <Route path="/predict" element={<MatchPredictor />} />
        </Routes>
      </div>
    </div>
  );
}

function App() {
  return (
    <BrowserRouter>
      <Layout />
    </BrowserRouter>
  );
}

export default App;
