import React from 'react';
import './App.css';

function App() {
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

        {/* Example Glass Panel */}
        <div className="glass-panel" style={{ padding: '32px', textAlign: 'center' }}>
          <h3 style={{ marginBottom: '16px' }}>Ready to load data!</h3>
          <p style={{ color: 'var(--text-secondary)' }}>
            The foundational UI and premium design system are locked in.
          </p>
        </div>
      </main>
    </div>
  );
}

export default App;
