import React, { useState, useEffect } from 'react';
import { useParams } from 'react-router-dom';
import { AreaChart, Area, XAxis, YAxis, Tooltip, ResponsiveContainer } from 'recharts';

function PlayerProfile() {
  const { id } = useParams(); 
  const [profile, setProfile] = useState(null);
  const [loading, setLoading] = useState(true);
  const [historyMode, setHistoryMode] = useState('MONTH');

  useEffect(() => {
    const fetchProfile = async () => {
      setLoading(true);
      try {
        const fetchId = id || "default";
        const API_URL = import.meta.env.VITE_API_URL || 'http://localhost:8000';
        const res = await fetch(`${API_URL}/player/${fetchId}/full_profile?history=${historyMode}`);
        const json = await res.json();
        setProfile(json.data);
      } catch (err) {
        console.error(err);
      } finally {
        setLoading(false);
      }
    };
    fetchProfile();
  }, [id, historyMode]);

  if (loading && !profile) {
    return (
      <main className="content-scroll">
        <style>{`
          @keyframes pulse {
            0% { opacity: 0.6; }
            50% { opacity: 0.2; }
            100% { opacity: 0.6; }
          }
          .skeleton {
            animation: pulse 1.5s infinite ease-in-out;
            background-color: #CBD5E1;
            border-radius: 8px;
          }
        `}</style>
        <div style={{ display: 'grid', gridTemplateColumns: '1fr 280px', gap: '24px', marginBottom: '24px' }}>
          <div className="skeleton" style={{ height: '284px' }}></div>
          <div style={{ display: 'flex', flexDirection: 'column', gap: '16px' }}>
             <div className="skeleton" style={{ height: '110px' }}></div>
             <div className="skeleton" style={{ height: '158px' }}></div>
          </div>
        </div>
        <div className="skeleton" style={{ height: '364px', marginBottom: '24px' }}></div>
      </main>
    );
  }

  if (!profile) {
    return <main className="content-scroll"><p style={{padding: '32px'}}>Player not found.</p></main>;
  }

  return (
    <main className="content-scroll">
      {/* Top Section: Header & Quick Stats */}
      <div style={{ display: 'grid', gridTemplateColumns: '1fr 280px', gap: '24px', marginBottom: '24px' }}>
        
        {/* Profile Card Left */}
        <div className="card" style={{ display: 'flex', gap: '32px', padding: '32px' }}>
          {/* Picture Box */}
          <div style={{ width: '180px', height: '220px', backgroundColor: '#E2E8F0', borderRadius: '8px', position: 'relative', overflow: 'hidden' }}>
             {profile.image_url ? (
               <img 
                 src={profile.image_url} 
                 alt={`${profile.first_name} ${profile.last_name}`} 
                 style={{ width: '100%', height: '100%', objectFit: 'cover' }} 
                 onError={(e) => { e.target.style.display = 'none'; }}
               />
             ) : null}
             <div style={{ position: 'absolute', bottom: '-12px', left: '-12px', backgroundColor: 'var(--primary)', color: 'white', fontWeight: 700, padding: '8px 12px', fontSize: '1.25rem', zIndex: 10 }}>
               {profile.first_name[0]}{profile.last_name[0]}
             </div>
          </div>
          
          {/* Basic Info */}
          <div style={{ flex: 1, display: 'flex', flexDirection: 'column', justifyContent: 'center' }}>
            <div style={{ display: 'flex', gap: '8px', marginBottom: '12px' }}>
              <span style={{ backgroundColor: 'var(--secondary)', color: 'white', padding: '4px 8px', fontSize: '0.7rem', fontWeight: 700, borderRadius: '4px' }}>RANK #{profile.rank}</span>
              <span style={{ backgroundColor: 'var(--dark-neutral)', color: 'white', padding: '4px 8px', fontSize: '0.7rem', fontWeight: 700, borderRadius: '4px' }}>{profile.country}</span>
            </div>
            
            <h1 style={{ fontSize: '2.5rem', color: 'var(--dark-neutral)', marginBottom: '32px', letterSpacing: '-1px' }}>
              {profile.first_name} {profile.last_name}
            </h1>
            
            <div style={{ display: 'flex', gap: '48px' }}>
              <div>
                <div style={{ fontSize: '0.7rem', color: 'var(--text-secondary)', fontWeight: 600, letterSpacing: '0.5px', marginBottom: '4px' }}>BIRTH DATE</div>
                <div style={{ fontWeight: 600 }}>{profile.birth_date}</div>
              </div>
              <div>
                <div style={{ fontSize: '0.7rem', color: 'var(--text-secondary)', fontWeight: 600, letterSpacing: '0.5px', marginBottom: '4px' }}>HEIGHT</div>
                <div style={{ fontWeight: 600 }}>{profile.height}</div>
              </div>
              <div>
                <div style={{ fontSize: '0.7rem', color: 'var(--text-secondary)', fontWeight: 600, letterSpacing: '0.5px', marginBottom: '4px' }}>PLAYS</div>
                <div style={{ fontWeight: 600 }}>{profile.plays}</div>
              </div>
            </div>
          </div>
        </div>

        {/* Stats Column Right */}
        <div style={{ display: 'flex', flexDirection: 'column', gap: '16px' }}>
          <div className="card" style={{ padding: '20px', display: 'grid', gridTemplateColumns: '1fr 1fr 1fr', gap: '16px', alignItems: 'center' }}>
            <div>
              <div style={{ fontSize: '0.65rem', color: 'var(--text-secondary)', fontWeight: 700, letterSpacing: '0.5px', marginBottom: '4px' }}>HARD (YTD)</div>
              <div style={{ fontSize: '1.25rem', fontWeight: 700, color: 'var(--dark-neutral)' }}>{profile.surface_records?.Hard || '0-0'}</div>
            </div>
            <div style={{ borderLeft: '1px solid var(--border-light)', paddingLeft: '16px' }}>
              <div style={{ fontSize: '0.65rem', color: 'var(--text-secondary)', fontWeight: 700, letterSpacing: '0.5px', marginBottom: '4px' }}>CLAY (YTD)</div>
              <div style={{ fontSize: '1.25rem', fontWeight: 700, color: 'var(--dark-neutral)' }}>{profile.surface_records?.Clay || '0-0'}</div>
            </div>
            <div style={{ borderLeft: '1px solid var(--border-light)', paddingLeft: '16px' }}>
              <div style={{ fontSize: '0.65rem', color: 'var(--text-secondary)', fontWeight: 700, letterSpacing: '0.5px', marginBottom: '4px' }}>GRASS (YTD)</div>
              <div style={{ fontSize: '1.25rem', fontWeight: 700, color: 'var(--dark-neutral)' }}>{profile.surface_records?.Grass || '0-0'}</div>
            </div>
          </div>
          
          <div className="kpi-card dark" style={{ flex: 1, flexDirection: 'column', alignItems: 'flex-start', justifyContent: 'center' }}>
            <div style={{ fontSize: '0.7rem', color: '#94A3B8', fontWeight: 600, letterSpacing: '0.5px', marginBottom: '4px' }}>ATP POINTS</div>
            <div style={{ fontSize: '2.5rem', color: 'var(--secondary)', fontWeight: 700 }}>{profile.points.toLocaleString()}</div>
            <div style={{ alignSelf: 'flex-end', fontSize: '24px' }}>📈</div>
          </div>
        </div>
      </div>

      {/* Chart Section */}
      <div className="card" style={{ marginBottom: '24px', padding: '32px' }}>
        <div style={{ display: 'flex', justifyContent: 'space-between', marginBottom: '24px' }}>
          <h3 style={{ color: 'var(--primary)', fontWeight: 700, letterSpacing: '0.5px' }}>
            RANKING TRAJECTORY {historyMode === 'MONTH' ? '(12M)' : '(CAREER)'}
          </h3>
          <div style={{ display: 'flex', gap: '8px' }}>
             <button 
                onClick={() => setHistoryMode('MONTH')}
                className={`btn ${historyMode === 'MONTH' ? 'btn-primary' : 'btn-outline'}`} 
                style={{ padding: '4px 12px', fontSize: '0.65rem' }}>
                12 MONTHS
             </button>
             <button 
                onClick={() => setHistoryMode('YEAR')}
                className={`btn ${historyMode === 'YEAR' ? 'btn-primary' : 'btn-outline'}`} 
                style={{ padding: '4px 12px', fontSize: '0.65rem' }}>
                CAREER
             </button>
          </div>
        </div>
        
        <div style={{ height: '300px', width: '100%', opacity: loading ? 0.5 : 1, transition: 'opacity 0.2s ease-in-out' }}>
          <ResponsiveContainer width="100%" height="100%">
            <AreaChart data={profile.trajectory}>
              <defs>
                <linearGradient id="colorRank" x1="0" y1="0" x2="0" y2="1">
                  <stop offset="5%" stopColor="var(--primary)" stopOpacity={0.3}/>
                  <stop offset="95%" stopColor="var(--primary)" stopOpacity={0}/>
                </linearGradient>
              </defs>
              <XAxis dataKey="month" stroke="var(--text-secondary)" fontSize={12} tickLine={false} axisLine={false} />
              <YAxis reversed stroke="var(--text-secondary)" fontSize={12} tickLine={false} axisLine={false} domain={[1, 10]}/>
              <Tooltip 
                contentStyle={{ backgroundColor: 'var(--dark-neutral)', color: 'white', borderRadius: '4px', border: 'none' }}
                itemStyle={{ color: 'white' }}
              />
              <Area type="monotone" dataKey="rank" stroke="var(--primary)" strokeWidth={3} fillOpacity={1} fill="url(#colorRank)" />
            </AreaChart>
          </ResponsiveContainer>
        </div>
      </div>

      {/* Bottom Grid */}
      <div style={{ display: 'grid', gridTemplateColumns: '2fr 1fr', gap: '24px' }}>
        
        {/* Last 5 Matches */}
        <div>
           <h3 style={{ fontSize: '0.8rem', color: 'var(--text-secondary)', marginBottom: '16px', letterSpacing: '0.5px' }}>CURRENT FORM (LAST 5)</h3>
           <div style={{ display: 'flex', gap: '12px' }}>
             {profile.last_5.map((match, idx) => (
                <div key={idx} className="card" style={{ flex: 1, padding: '16px', display: 'flex', flexDirection: 'column' }}>
                   <div style={{ display: 'flex', justifyContent: 'space-between', fontSize: '0.65rem', fontWeight: 700, marginBottom: '16px' }}>
                     <span style={{ color: match.result === 'WIN' ? 'var(--secondary)' : 'var(--tertiary)' }}>[{match.result}]</span>
                     <span style={{ color: 'var(--text-secondary)' }}>{match.tournament} - {match.round}</span>
                   </div>
                   <div style={{ fontSize: '0.9rem', fontWeight: 700, color: 'var(--dark-neutral)', marginBottom: '4px' }}>{match.opponent}</div>
                   <div style={{ fontSize: '0.75rem', color: 'var(--secondary)', fontWeight: 600 }}>{match.score}</div>
                </div>
             ))}
           </div>
        </div>

        {/* Perf vs League */}
        <div>
          <h3 style={{ fontSize: '0.8rem', color: 'var(--text-secondary)', marginBottom: '16px', letterSpacing: '0.5px' }}>PERFORMANCE VS LEAGUE AVG</h3>
          <div className="card dark" style={{ padding: '24px', display: 'flex', flexDirection: 'column', gap: '24px' }}>
            
            <div>
              <div style={{ display: 'flex', justifyContent: 'space-between', fontSize: '0.7rem', fontWeight: 600, color: 'white', marginBottom: '8px' }}>
                <span>1ST SERVE %</span>
                <span style={{ color: 'var(--secondary)' }}>{profile.stats?.first_serve_pct}% (AVG {profile.league_avg?.first_serve_pct}%)</span>
              </div>
              <div style={{ width: '100%', backgroundColor: 'rgba(255,255,255,0.1)', height: '6px', borderRadius: '3px' }}>
                <div style={{ width: `${profile.stats?.first_serve_pct || 0}%`, backgroundColor: 'var(--secondary)', height: '100%', borderRadius: '3px' }}></div>
              </div>
            </div>

            <div>
              <div style={{ display: 'flex', justifyContent: 'space-between', fontSize: '0.7rem', fontWeight: 600, color: 'white', marginBottom: '8px' }}>
                <span>RETURN POINTS WON</span>
                <span style={{ color: 'var(--secondary)' }}>{profile.stats?.ret_won_pct}% (AVG {profile.league_avg?.ret_won_pct}%)</span>
              </div>
              <div style={{ width: '100%', backgroundColor: 'rgba(255,255,255,0.1)', height: '6px', borderRadius: '3px' }}>
                <div style={{ width: `${profile.stats?.ret_won_pct || 0}%`, backgroundColor: 'var(--secondary)', height: '100%', borderRadius: '3px' }}></div>
              </div>
            </div>

            <div>
              <div style={{ display: 'flex', justifyContent: 'space-between', fontSize: '0.7rem', fontWeight: 600, color: 'white', marginBottom: '8px' }}>
                <span>BP SAVED %</span>
                <span style={{ color: 'var(--secondary)' }}>{profile.stats?.bp_saved_pct}% (AVG {profile.league_avg?.bp_saved_pct}%)</span>
              </div>
              <div style={{ width: '100%', backgroundColor: 'rgba(255,255,255,0.1)', height: '6px', borderRadius: '3px' }}>
                <div style={{ width: `${profile.stats?.bp_saved_pct || 0}%`, backgroundColor: 'var(--secondary)', height: '100%', borderRadius: '3px' }}></div>
              </div>
            </div>

            <div>
              <div style={{ display: 'flex', justifyContent: 'space-between', fontSize: '0.7rem', fontWeight: 600, color: 'white', marginBottom: '8px' }}>
                <span>TOTAL ACES (YTD)</span>
                <span style={{ color: 'var(--secondary)' }}>{profile.stats?.aces} (AVG {profile.league_avg?.aces})</span>
              </div>
              <div style={{ width: '100%', backgroundColor: 'rgba(255,255,255,0.1)', height: '6px', borderRadius: '3px' }}>
                <div style={{ width: `${Math.min(100, (profile.stats?.aces / (profile.league_avg?.aces * 2 || 1)) * 100)}%`, backgroundColor: 'var(--secondary)', height: '100%', borderRadius: '3px' }}></div>
              </div>
            </div>

          </div>
        </div>

      </div>

    </main>
  );
}

export default PlayerProfile;
