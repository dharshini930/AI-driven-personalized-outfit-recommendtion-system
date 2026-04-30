import React, { useEffect, useState } from 'react';
import { Link } from 'react-router-dom';
import { getHistory } from '../services/api';

export default function HistoryPage() {
  const [history, setHistory] = useState([]);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState(null);

  useEffect(() => {
    getHistory()
      .then(r => { setHistory(r.data.history); setLoading(false); })
      .catch(e => { setError(e.message); setLoading(false); });
  }, []);

  return (
    <div style={{ maxWidth: 1100, margin: '0 auto', padding: '60px 24px' }}>
      <div className="fade-up" style={{ marginBottom: 40 }}>
        <div className="section-label">Your Analyses</div>
        <h1 className="section-title">Style <em>History</em></h1>
      </div>

      {loading && (
        <div style={{ display: 'flex', justifyContent: 'center', padding: 80 }}>
          <div className="spinner" />
        </div>
      )}

      {error && (
        <div className="card" style={{ borderColor: 'rgba(255,100,100,0.3)', textAlign: 'center', padding: 40 }}>
          <p style={{ color: '#ff7070', marginBottom: 16 }}>Could not load history: {error}</p>
          <p style={{ color: 'var(--text-muted)', fontSize: 13 }}>Make sure the backend is running.</p>
        </div>
      )}

      {!loading && !error && history.length === 0 && (
        <div style={{ textAlign: 'center', padding: '80px 24px' }}>
          <div style={{ fontSize: 64, marginBottom: 20 }}>📸</div>
          <p style={{ color: 'var(--text-secondary)', marginBottom: 24 }}>No analyses yet. Upload a photo to get started!</p>
          <Link to="/" className="btn btn-primary">Analyze Your First Photo</Link>
        </div>
      )}

      {!loading && !error && history.length > 0 && (
        <div className="grid-3 fade-up fade-up-1">
          {history.map(item => (
            <div key={item.id} className="card" style={{ overflow: 'hidden', padding: 0 }}>
              {item.image_url && (
                <img src={item.image_url} alt="" style={{ width: '100%', height: 180, objectFit: 'cover', display: 'block' }} />
              )}
              <div style={{ padding: '16px' }}>
                <div style={{ display: 'flex', gap: 8, flexWrap: 'wrap', marginBottom: 12 }}>
                  {item.skin_tone && (
                    <span className={`badge badge-${item.skin_tone.undertone}`}>
                      {item.skin_tone.undertone}
                    </span>
                  )}
                  <span className="badge" style={{ background: 'rgba(232,201,122,0.1)', color: 'var(--gold)', border: '1px solid rgba(232,201,122,0.2)' }}>
                    {item.occasion}
                  </span>
                </div>
                <div style={{ display: 'flex', justifyContent: 'space-between', alignItems: 'center' }}>
                  <span style={{ fontSize: 12, color: 'var(--text-muted)' }}>
                    {new Date(item.uploaded_at).toLocaleDateString()}
                  </span>
                  {item.confidence_score && (
                    <span style={{ fontSize: 13, color: 'var(--accent-1)', fontWeight: 600 }}>
                      {Math.round(item.confidence_score)}% match
                    </span>
                  )}
                </div>
                {item.skin_tone && (
                  <div style={{ display: 'flex', alignItems: 'center', gap: 8, marginTop: 10 }}>
                    <div style={{ width: 20, height: 20, borderRadius: '50%', background: item.skin_tone.dominant_color_hex, border: '2px solid rgba(255,255,255,0.2)' }} />
                    <span style={{ fontFamily: 'monospace', fontSize: 11, color: 'var(--text-muted)' }}>{item.skin_tone.dominant_color_hex}</span>
                  </div>
                )}
              </div>
            </div>
          ))}
        </div>
      )}
    </div>
  );
}
