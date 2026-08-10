import React, { useState, useEffect } from 'react';
import { useParams } from 'react-router-dom';
import { BarChart, Bar, ResponsiveContainer, XAxis, Tooltip, Cell } from 'recharts';

function PerformanceAnalysis() {
  const { id } = useParams();
  const [data, setData] = useState(null);
  const [loading, setLoading] = useState(true);

  useEffect(() => {
    const fetchData = async () => {
      try {
        const fetchId = id || "default";
        const API_URL = import.meta.env.VITE_API_URL || 'http://localhost:8000';
        const res = await fetch(`${API_URL}/player/${fetchId}/performance`);
        const json = await res.json();
        setData(json.data);
      } catch (err) {
        console.error(err);
      } finally {
        setLoading(false);
      }
    };
    fetchData();
  }, [id]);

  if (loading) {
    return <main className="content-scroll"><p style={{padding: '32px'}}>Loading Performance Data...</p></main>;
  }

  if (!data) {
    return <main className="content-scroll"><p style={{padding: '32px'}}>Data not found.</p></main>;
  }

  const { surfaces, matrix, chart } = data;

  return (
    <main className="content-scroll" style={{ padding: '32px' }}>
      
      {/* Header */}
      <div style={{ display: 'flex', justifyContent: 'space-between', alignItems: 'flex-start', marginBottom: '32px' }}>
        <div>
          <h1 style={{ fontSize: '2rem', color: 'var(--dark-neutral)', marginBottom: '8px', letterSpacing: '-0.5px', fontWeight: 800 }}>Surface-Specific Performance</h1>
          <p style={{ color: 'var(--text-secondary)', fontSize: '0.9rem', fontWeight: 500 }}>Real-time win probability and efficiency metrics across major court classifications.</p>
        </div>
        <div style={{ display: 'flex', gap: '8px', alignItems: 'center' }}>
          <span style={{ backgroundColor: '#E2E8F0', color: 'var(--text-secondary)', padding: '4px 12px', borderRadius: '16px', fontSize: '0.7rem', fontWeight: 700 }}>SEASON: 2026</span>
          <span style={{ backgroundColor: 'var(--primary)', color: 'white', padding: '4px 12px', borderRadius: '16px', fontSize: '0.7rem', fontWeight: 700 }}>LIVE FEED</span>
        </div>
      </div>

      {/* Surface Cards */}
      <div style={{ display: 'grid', gridTemplateColumns: '1fr 1fr 1fr', gap: '24px', marginBottom: '32px' }}>
        
        {/* Red Clay */}
        <div className="card" style={{ padding: '24px', borderTop: '4px solid #C25934' }}>
          <div style={{ fontSize: '0.65rem', color: '#C25934', fontWeight: 700, letterSpacing: '1px', marginBottom: '4px' }}>RED CLAY EFFICIENCY</div>
          <h3 style={{ fontSize: '1.2rem', color: 'var(--dark-neutral)', marginBottom: '16px', fontWeight: 800 }}>RG: Open Era</h3>
          <div style={{ fontSize: '3rem', fontWeight: 800, color: '#C25934', marginBottom: '4px', display: 'flex', alignItems: 'baseline', gap: '4px' }}>
            {surfaces.Clay.win_pct}<span style={{ fontSize: '1.5rem', color: 'var(--text-secondary)', fontWeight: 600 }}>%</span>
          </div>
          <div style={{ fontSize: '0.7rem', color: 'var(--text-secondary)', fontWeight: 600, marginBottom: '24px', letterSpacing: '0.5px' }}>
            {surfaces.Clay.matches > 0 ? `(${surfaces.Clay.matches} MATCHES YTD)` : '(NO MATCHES YTD)'}
          </div>
          
          <div style={{ marginBottom: '12px' }}>
            <div style={{ display: 'flex', justifyContent: 'space-between', fontSize: '0.7rem', fontWeight: 600, color: 'var(--text-secondary)', marginBottom: '8px' }}>
              <span>{surfaces.Clay.stat1_label}</span>
              <span style={{ color: 'var(--dark-neutral)' }}>{surfaces.Clay.stat1_val}%</span>
            </div>
            <div style={{ width: '100%', backgroundColor: '#F1F5F9', height: '4px', borderRadius: '2px' }}>
              <div style={{ width: `${surfaces.Clay.stat1_val}%`, backgroundColor: '#C25934', height: '100%', borderRadius: '2px' }}></div>
            </div>
          </div>
          <div>
            <div style={{ display: 'flex', justifyContent: 'space-between', fontSize: '0.7rem', fontWeight: 600, color: 'var(--text-secondary)', marginBottom: '8px' }}>
              <span>{surfaces.Clay.stat2_label}</span>
              <span style={{ color: 'var(--dark-neutral)' }}>{surfaces.Clay.stat2_val}</span>
            </div>
            <div style={{ width: '100%', backgroundColor: '#F1F5F9', height: '4px', borderRadius: '2px' }}>
              <div style={{ width: `${Math.min(100, surfaces.Clay.stat2_val * 5)}%`, backgroundColor: '#C25934', height: '100%', borderRadius: '2px' }}></div>
            </div>
          </div>
        </div>

        {/* Natural Grass */}
        <div className="card" style={{ padding: '24px', borderTop: '4px solid #166534' }}>
          <div style={{ fontSize: '0.65rem', color: '#166534', fontWeight: 700, letterSpacing: '1px', marginBottom: '4px' }}>NATURAL GRASS SPEED</div>
          <h3 style={{ fontSize: '1.2rem', color: 'var(--dark-neutral)', marginBottom: '16px', fontWeight: 800 }}>WMB: Traditional</h3>
          <div style={{ fontSize: '3rem', fontWeight: 800, color: '#166534', marginBottom: '4px', display: 'flex', alignItems: 'baseline', gap: '4px' }}>
            {surfaces.Grass.win_pct}<span style={{ fontSize: '1.5rem', color: 'var(--text-secondary)', fontWeight: 600 }}>%</span>
          </div>
          <div style={{ fontSize: '0.7rem', color: 'var(--text-secondary)', fontWeight: 600, marginBottom: '24px', letterSpacing: '0.5px' }}>
            {surfaces.Grass.matches > 0 ? `(${surfaces.Grass.matches} MATCHES YTD)` : '(NO MATCHES YTD)'}
          </div>
          
          <div style={{ marginBottom: '12px' }}>
            <div style={{ display: 'flex', justifyContent: 'space-between', fontSize: '0.7rem', fontWeight: 600, color: 'var(--text-secondary)', marginBottom: '8px' }}>
              <span>{surfaces.Grass.stat1_label}</span>
              <span style={{ color: 'var(--dark-neutral)' }}>{surfaces.Grass.stat1_val}</span>
            </div>
            <div style={{ width: '100%', backgroundColor: '#F1F5F9', height: '4px', borderRadius: '2px' }}>
              <div style={{ width: `${Math.min(100, surfaces.Grass.stat1_val * 5)}%`, backgroundColor: '#166534', height: '100%', borderRadius: '2px' }}></div>
            </div>
          </div>
          <div>
            <div style={{ display: 'flex', justifyContent: 'space-between', fontSize: '0.7rem', fontWeight: 600, color: 'var(--text-secondary)', marginBottom: '8px' }}>
              <span>{surfaces.Grass.stat2_label}</span>
              <span style={{ color: 'var(--dark-neutral)' }}>{surfaces.Grass.stat2_val}</span>
            </div>
            <div style={{ width: '100%', backgroundColor: '#F1F5F9', height: '4px', borderRadius: '2px' }}>
              <div style={{ width: `${Math.min(100, surfaces.Grass.stat2_val * 5)}%`, backgroundColor: '#166534', height: '100%', borderRadius: '2px' }}></div>
            </div>
          </div>
        </div>

        {/* Decoturf Hard */}
        <div className="card" style={{ padding: '24px', borderTop: '4px solid var(--secondary)' }}>
          <div style={{ fontSize: '0.65rem', color: 'var(--secondary)', fontWeight: 700, letterSpacing: '1px', marginBottom: '4px' }}>DECOTURF PERFORMANCE</div>
          <h3 style={{ fontSize: '1.2rem', color: 'var(--dark-neutral)', marginBottom: '16px', fontWeight: 800 }}>USO: High Speed</h3>
          <div style={{ fontSize: '3rem', fontWeight: 800, color: 'var(--secondary)', marginBottom: '4px', display: 'flex', alignItems: 'baseline', gap: '4px' }}>
            {surfaces.Hard.win_pct}<span style={{ fontSize: '1.5rem', color: 'var(--text-secondary)', fontWeight: 600 }}>%</span>
          </div>
          <div style={{ fontSize: '0.7rem', color: 'var(--text-secondary)', fontWeight: 600, marginBottom: '24px', letterSpacing: '0.5px' }}>
            {surfaces.Hard.matches > 0 ? `(${surfaces.Hard.matches} MATCHES YTD)` : '(NO MATCHES YTD)'}
          </div>
          
          <div style={{ marginBottom: '12px' }}>
            <div style={{ display: 'flex', justifyContent: 'space-between', fontSize: '0.7rem', fontWeight: 600, color: 'var(--text-secondary)', marginBottom: '8px' }}>
              <span>{surfaces.Hard.stat1_label}</span>
              <span style={{ color: 'var(--dark-neutral)' }}>{surfaces.Hard.stat1_val}%</span>
            </div>
            <div style={{ width: '100%', backgroundColor: '#F1F5F9', height: '4px', borderRadius: '2px' }}>
              <div style={{ width: `${surfaces.Hard.stat1_val}%`, backgroundColor: 'var(--secondary)', height: '100%', borderRadius: '2px' }}></div>
            </div>
          </div>
          <div>
            <div style={{ display: 'flex', justifyContent: 'space-between', fontSize: '0.7rem', fontWeight: 600, color: 'var(--text-secondary)', marginBottom: '8px' }}>
              <span>{surfaces.Hard.stat2_label}</span>
              <span style={{ color: 'var(--dark-neutral)' }}>{surfaces.Hard.stat2_val}%</span>
            </div>
            <div style={{ width: '100%', backgroundColor: '#F1F5F9', height: '4px', borderRadius: '2px' }}>
              <div style={{ width: `${surfaces.Hard.stat2_val}%`, backgroundColor: 'var(--secondary)', height: '100%', borderRadius: '2px' }}></div>
            </div>
          </div>
        </div>
      </div>

      {/* Matrix and Radar Grid */}
      <div style={{ display: 'grid', gridTemplateColumns: '2fr 1fr', gap: '24px' }}>
        
        {/* Serve & Return Matrix */}
        <div className="card" style={{ padding: '32px' }}>
          <div style={{ display: 'flex', justifyContent: 'space-between', alignItems: 'center', marginBottom: '8px' }}>
            <h2 style={{ fontSize: '1.5rem', color: 'var(--dark-neutral)', letterSpacing: '-0.5px', fontWeight: 800 }}>Serve & Return Matrix</h2>
            <div style={{ display: 'flex', gap: '8px' }}>
              <button className="btn btn-outline" style={{ fontSize: '0.65rem', padding: '4px 12px' }}>EXPORT CSV</button>
              <button className="btn btn-primary" style={{ fontSize: '0.65rem', padding: '4px 12px', backgroundColor: 'var(--primary)', color: 'white' }}>REAL-TIME</button>
            </div>
          </div>
          <div style={{ fontSize: '0.75rem', color: 'var(--text-secondary)', letterSpacing: '1px', marginBottom: '32px', fontWeight: 600 }}>
            VULNERABILITY VS DOMINATION INDICES
          </div>
          
          <div style={{ display: 'grid', gridTemplateColumns: '1fr 1fr', gap: '48px', marginBottom: '32px' }}>
            <div>
              <div style={{ borderBottom: '1px solid var(--border-light)', paddingBottom: '8px', marginBottom: '16px', color: 'var(--secondary)', fontSize: '0.7rem', fontWeight: 700, letterSpacing: '1px' }}>SERVICE DOMINANCE</div>
              {matrix.serve.map((s, idx) => (
                <div key={idx} style={{ display: 'flex', justifyContent: 'space-between', padding: '12px 0', borderBottom: '1px dashed #F1F5F9' }}>
                  <span style={{ fontSize: '0.8rem', fontWeight: 600, color: 'var(--text-secondary)' }}>{s.label}</span>
                  <span style={{ fontSize: '1.1rem', fontWeight: 700, color: (s.label.includes('FAULTS') && parseFloat(s.val) > 3) ? '#C25934' : 'var(--dark-neutral)' }}>{s.val}</span>
                </div>
              ))}
            </div>
            <div>
              <div style={{ borderBottom: '1px solid var(--border-light)', paddingBottom: '8px', marginBottom: '16px', color: '#C25934', fontSize: '0.7rem', fontWeight: 700, letterSpacing: '1px' }}>RETURN VULNERABILITY</div>
              {matrix.return.map((r, idx) => (
                <div key={idx} style={{ display: 'flex', justifyContent: 'space-between', padding: '12px 0', borderBottom: '1px dashed #F1F5F9' }}>
                  <span style={{ fontSize: '0.8rem', fontWeight: 600, color: 'var(--text-secondary)' }}>{r.label}</span>
                  <span style={{ fontSize: '1.1rem', fontWeight: 700, color: 'var(--dark-neutral)' }}>{r.val}</span>
                </div>
              ))}
            </div>
          </div>

          <div style={{ height: '150px', width: '100%', borderRadius: '8px', padding: '16px 0' }}>
             {/* Small Bar Chart replacing the static bars in mockup */}
             <ResponsiveContainer width="100%" height="100%">
               <BarChart data={chart} margin={{top: 0, right: 0, left: 0, bottom: 0}}>
                 <Tooltip cursor={{fill: 'transparent'}} contentStyle={{backgroundColor: 'var(--dark-neutral)', color: 'white', border: 'none', borderRadius: '4px'}} />
                 <Bar dataKey="aces" radius={[4, 4, 0, 0]}>
                    {
                      chart.map((entry, index) => (
                        <Cell key={`cell-${index}`} fill={index % 2 === 0 ? "var(--primary)" : "var(--secondary)"} />
                      ))
                    }
                 </Bar>
               </BarChart>
             </ResponsiveContainer>
             <div style={{ textAlign: 'center', fontSize: '0.65rem', color: 'var(--text-secondary)', fontWeight: 700, marginTop: '8px', letterSpacing: '1px' }}>ACES OVER LAST 10 MATCHES</div>
          </div>
        </div>

        {/* Shot Distribution Placeholder */}
        <div className="card dark" style={{ padding: '24px', display: 'flex', flexDirection: 'column' }}>
          <div style={{ display: 'flex', justifyContent: 'space-between', alignItems: 'flex-start', marginBottom: '24px' }}>
             <div>
               <h3 style={{ fontSize: '1.25rem', color: 'white', letterSpacing: '-0.5px', marginBottom: '4px', fontWeight: 800 }}>Shot Distribution</h3>
               <div style={{ fontSize: '0.65rem', color: 'var(--text-secondary)', fontWeight: 700, letterSpacing: '1px' }}>RADAR FEED // TRACKING ACTIVE</div>
             </div>
          </div>
          
          <div style={{ flex: 1, border: '1px dashed rgba(255,255,255,0.2)', borderRadius: '8px', display: 'flex', alignItems: 'center', justifyContent: 'center', flexDirection: 'column', padding: '24px', textAlign: 'center' }}>
             <span style={{ fontSize: '24px', marginBottom: '12px' }}>🛰️</span>
             <div style={{ color: 'white', fontWeight: 600, fontSize: '0.9rem', marginBottom: '8px' }}>Tracking Data Not Available</div>
             <div style={{ color: 'var(--text-secondary)', fontSize: '0.75rem', lineHeight: '1.5' }}>
               The PostgreSQL schema `matches` table contains aggregate point totals, but does not contain ball tracking coordinates (x,y) required to render radar shot distribution. 
             </div>
          </div>
          
          <div style={{ display: 'flex', gap: '8px', marginTop: '24px' }}>
             <div style={{ backgroundColor: 'white', color: 'black', padding: '4px 12px', borderRadius: '16px', fontSize: '0.6rem', fontWeight: 700 }}>● WINNERS</div>
             <div style={{ backgroundColor: '#CBD5E1', color: 'black', padding: '4px 12px', borderRadius: '16px', fontSize: '0.6rem', fontWeight: 700 }}>● DEFENSIVE</div>
          </div>
        </div>
        
      </div>
      
    </main>
  );
}

export default PerformanceAnalysis;
