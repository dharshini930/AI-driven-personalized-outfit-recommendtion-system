import React, { useState, useRef, useEffect, useCallback } from 'react';
import { Link } from 'react-router-dom';
import {
  searchPexelsPhoto,
  buildOutfitQuery,
  buildIndianQuery,
  buildColorQuery,
  hasPexelsKey,
} from '../services/pexels';

const cap = s => s ? s[0].toUpperCase() + s.slice(1) : '';
const HAS_PEXELS = hasPexelsKey();

/* ─────────────────────────────────────────────
   PEXELS PHOTO CARD — fetches & displays one photo
───────────────────────────────────────────────*/
function PexelsCard({ query, height = 200, radius = 0, overlay = false }) {
  const [photo, setPhoto]     = useState(null);
  const [loading, setLoading] = useState(true);

  useEffect(() => {
    if (!HAS_PEXELS || !query) { setLoading(false); return; }
    setLoading(true);
    searchPexelsPhoto(query)
      .then(p => { setPhoto(p); setLoading(false); })
      .catch(() => setLoading(false));
  }, [query]);

  if (!HAS_PEXELS) return null;

  return (
    <div style={{
      position: 'relative', width: '100%', height,
      borderRadius: radius, overflow: 'hidden',
      background: 'rgba(255,255,255,0.03)', flexShrink: 0,
    }}>
      {loading && (
        <div style={{ position: 'absolute', inset: 0, display: 'flex', alignItems: 'center', justifyContent: 'center' }}>
          <div style={{ width: 22, height: 22, border: '2px solid rgba(0,229,200,0.15)', borderTopColor: '#00e5c8', borderRadius: '50%', animation: 'spin .7s linear infinite' }} />
        </div>
      )}
      {!loading && photo && (
        <>
          <img src={photo.url} alt={photo.alt}
            style={{ width: '100%', height: '100%', objectFit: 'cover', display: 'block' }} />
          {overlay && (
            <div style={{ position: 'absolute', inset: 0, background: 'linear-gradient(transparent 55%, rgba(8,11,15,0.85))' }} />
          )}
          <a href={photo.pexelsPage} target="_blank" rel="noreferrer"
            style={{ position: 'absolute', bottom: 0, left: 0, right: 0, padding: '10px 8px 5px', fontSize: 10, color: 'rgba(255,255,255,0.5)', textDecoration: 'none', display: 'block', background: photo && !overlay ? 'linear-gradient(transparent,rgba(0,0,0,0.65))' : 'none' }}>
            📷 {photo.photographer} on Pexels
          </a>
        </>
      )}
      {!loading && !photo && (
        <div style={{ position: 'absolute', inset: 0, display: 'flex', flexDirection: 'column', alignItems: 'center', justifyContent: 'center', color: 'rgba(255,255,255,0.18)', fontSize: 11, gap: 5 }}>
          <span style={{ fontSize: 26 }}>🖼</span><span>No photo</span>
        </div>
      )}
    </div>
  );
}

/* ─────────────────────────────────────────────
   PEXELS STATUS BADGE — shown in header
───────────────────────────────────────────────*/
function PexelsBadge() {
  if (HAS_PEXELS) {
    return (
      <div style={{ display: 'inline-flex', alignItems: 'center', gap: 6, padding: '5px 12px', borderRadius: 20, background: 'rgba(0,229,200,0.1)', border: '1px solid rgba(0,229,200,0.25)', fontSize: 11, color: '#00e5c8' }}>
        📸 Real Pexels photos active
      </div>
    );
  }
  return (
    <div style={{ display: 'inline-flex', alignItems: 'center', gap: 6, padding: '5px 12px', borderRadius: 20, background: 'rgba(255,255,255,0.05)', border: '1px solid rgba(255,255,255,0.1)', fontSize: 11, color: 'rgba(255,255,255,0.4)' }}>
      💡 Add <code style={{ fontFamily: 'monospace', color: '#00e5c8' }}>REACT_APP_PEXELS_KEY</code> in <code style={{ fontFamily: 'monospace', color: '#f0c060' }}>frontend/.env</code> for real outfit photos
    </div>
  );
}

/* ─────────────────────────────────────────────
   USER PHOTO PANEL — uploaded image with canvas overlay
───────────────────────────────────────────────*/
function PhotoPanel({ imageUrl, skinHex = '#c8a882', recColors = [], label = '' }) {
  const imgRef    = useRef(null);
  const canvasRef = useRef(null);
  const [overlay, setOverlay] = useState(true);
  const [hov, setHov]         = useState(null);
  const [ready, setReady]     = useState(false);

  const hexRgb = h => { const v = parseInt(h.replace('#', ''), 16); return [(v >> 16) & 255, (v >> 8) & 255, v & 255]; };
  const rr = (ctx, x, y, w, h, r) => {
    ctx.beginPath(); ctx.moveTo(x + r, y); ctx.lineTo(x + w - r, y);
    ctx.arcTo(x + w, y, x + w, y + r, r); ctx.lineTo(x + w, y + h - r);
    ctx.arcTo(x + w, y + h, x + w - r, y + h, r); ctx.lineTo(x + r, y + h);
    ctx.arcTo(x, y + h, x, y + h - r, r); ctx.lineTo(x, y + r);
    ctx.arcTo(x, y, x + r, y, r); ctx.closePath();
  };

  const paint = useCallback(() => {
    const cv = canvasRef.current, img = imgRef.current;
    if (!cv || !img) return;
    const W = img.offsetWidth, H = img.offsetHeight;
    if (!W || !H) return;
    cv.width = W; cv.height = H;
    const ctx = cv.getContext('2d');
    ctx.clearRect(0, 0, W, H);
    if (!overlay) return;

    const [r, g, b] = hexRgb(skinHex);
    const gr = ctx.createLinearGradient(0, H * 0.52, 0, H);
    gr.addColorStop(0, `rgba(${r},${g},${b},0)`);
    gr.addColorStop(1, `rgba(${r},${g},${b},0.42)`);
    ctx.fillStyle = gr; ctx.fillRect(0, H * 0.52, W, H * 0.48);

    ctx.globalAlpha = 0.88; ctx.fillStyle = skinHex;
    rr(ctx, 10, H - 46, 150, 33, 7); ctx.fill();
    ctx.globalAlpha = 1;
    const lum = (r * 0.299 + g * 0.587 + b * 0.114) / 255;
    ctx.fillStyle = lum > 0.55 ? '#111' : '#fff';
    ctx.font = '600 11px Inter,sans-serif';
    ctx.fillText(`Skin  ${skinHex.toUpperCase()}`, 18, H - 24);

    recColors.slice(0, 7).forEach((c, i) => {
      const h = c.hex || c.h || '#888';
      ctx.beginPath(); ctx.arc(16 + i * 40, 22, 13, 0, Math.PI * 2);
      ctx.fillStyle = h; ctx.globalAlpha = 0.93; ctx.fill();
      ctx.globalAlpha = 1; ctx.strokeStyle = 'rgba(255,255,255,0.5)'; ctx.lineWidth = 2; ctx.stroke();
    });
    if (label) { ctx.font = '500 10px Inter,sans-serif'; ctx.fillStyle = 'rgba(255,255,255,0.62)'; ctx.fillText(label.toUpperCase(), 10, H - 60); }
  }, [overlay, skinHex, recColors, label]);

  useEffect(() => { if (ready) { const t = setTimeout(paint, 60); return () => clearTimeout(t); } }, [ready, paint]);

  return (
    <div style={{ borderRadius: 13, overflow: 'hidden', background: '#0e1318', lineHeight: 0, position: 'relative' }}>
      <img ref={imgRef} src={imageUrl} alt="Your photo"
        onLoad={() => setReady(true)}
        style={{ width: '100%', maxHeight: 430, objectFit: 'cover', display: 'block', borderRadius: 13 }} />
      <canvas ref={canvasRef} style={{ position: 'absolute', inset: 0, width: '100%', height: '100%', borderRadius: 13, pointerEvents: 'none' }} />
      <button onClick={() => { setOverlay(o => !o); setTimeout(paint, 30); }} style={{
        position: 'absolute', top: 10, right: 10, padding: '5px 11px', borderRadius: 20,
        border: '1px solid rgba(255,255,255,0.22)', backdropFilter: 'blur(8px)',
        background: overlay ? 'rgba(0,229,200,0.22)' : 'rgba(8,11,15,0.6)',
        color: '#fff', fontSize: 10, cursor: 'pointer', fontWeight: 600, fontFamily: 'inherit',
      }}>{overlay ? '✦ Overlay ON' : '○ OFF'}</button>
      <div style={{ position: 'absolute', bottom: 0, left: 0, right: 0, background: 'linear-gradient(transparent,rgba(8,11,15,0.88))', padding: '20px 12px 11px', display: 'flex', alignItems: 'center', gap: 7, flexWrap: 'wrap' }}>
        {recColors.slice(0, 8).map((c, i) => {
          const h = c.hex || c.h;
          return (
            <div key={i} title={`${c.name || c.n} · ${c.score || c.s}%`}
              onMouseEnter={() => setHov(i)} onMouseLeave={() => setHov(null)}
              style={{ width: 24, height: 24, borderRadius: '50%', background: h, border: '2px solid rgba(255,255,255,0.3)', boxShadow: `0 2px 8px ${h}90`, cursor: 'default', flexShrink: 0, transform: hov === i ? 'scale(1.35)' : 'scale(1)', transition: 'transform .15s' }} />
          );
        })}
        {hov !== null && recColors[hov] && (
          <span style={{ fontSize: 11, color: 'rgba(255,255,255,0.7)', marginLeft: 4 }}>
            {recColors[hov].name || recColors[hov].n} · {recColors[hov].score || recColors[hov].s}%
          </span>
        )}
      </div>
    </div>
  );
}

/* ─────────────────────────────────────────────
   OUTFIT CARD — with Pexels photo on the left
───────────────────────────────────────────────*/
function OutfitCard({ outfit: o, recColors, gender, occasion }) {
  const color  = recColors[o.outfit_number - 1] || { hex: '#9b5de5', name: 'Accent', score: 85 };
  const query  = buildOutfitQuery(o.top, gender, occasion);

  return (
    <div className="card" style={{ borderLeft: `3px solid ${color.hex}`, overflow: 'hidden', padding: 0 }}>
      <div style={{ display: 'grid', gridTemplateColumns: HAS_PEXELS ? '130px 1fr' : '1fr' }}>
        {HAS_PEXELS && <PexelsCard query={query} height="100%" radius={0} />}
        <div style={{ padding: 17 }}>
          <div style={{ display: 'flex', justifyContent: 'space-between', alignItems: 'center', marginBottom: 12 }}>
            <span style={{ fontFamily: 'var(--font-display)', fontSize: 18, fontWeight: 600 }}>Look #{o.outfit_number}</span>
            <span style={{ fontSize: 11, padding: '3px 9px', borderRadius: 20, background: 'rgba(155,93,229,0.15)', color: 'var(--accent-1)', border: '1px solid rgba(155,93,229,0.25)', fontWeight: 600 }}>
              {o.match_score}% match
            </span>
          </div>
          {[['👕', 'Top', o.top], ['👖', 'Bottom', o.bottom], ['💍', 'Accessory', o.accessory]].map(([ic, lb, val]) => (
            <div key={lb} style={{ display: 'flex', gap: 9, padding: '6px 0', borderBottom: '1px solid rgba(255,255,255,0.05)', fontSize: 12 }}>
              <span style={{ flexShrink: 0 }}>{ic}</span>
              <span style={{ color: 'var(--text-muted)', minWidth: 64, fontSize: 11 }}>{lb}</span>
              <span style={{ color: 'var(--text-primary)' }}>{val}</span>
            </div>
          ))}
          <div style={{ marginTop: 10, padding: '7px 11px', background: 'rgba(255,255,255,0.03)', borderRadius: 7, display: 'flex', alignItems: 'center', gap: 9 }}>
            <div style={{ width: 20, height: 20, borderRadius: '50%', background: color.hex, flexShrink: 0, border: '2px solid rgba(255,255,255,0.15)', boxShadow: `0 0 8px ${color.hex}80` }} />
            <span style={{ fontSize: 11, color: 'var(--text-muted)' }}>{color.name} · {o.fabric_suggestion}</span>
          </div>
        </div>
      </div>
    </div>
  );
}

/* ─────────────────────────────────────────────
   COLOUR CARD — with optional Pexels reference
───────────────────────────────────────────────*/
function ColorCard({ color: c, undertone }) {
  const query = buildColorQuery(c.name, undertone);
  return (
    <div className="card" style={{ textAlign: 'center', padding: 0, overflow: 'hidden' }}>
      {HAS_PEXELS && (
        <div style={{ position: 'relative', height: 90 }}>
          <PexelsCard query={query} height={90} radius={0} overlay />
        </div>
      )}
      <div style={{ padding: '13px 10px' }}>
        <div style={{ width: 52, height: 52, borderRadius: '50%', background: c.hex, margin: '0 auto 10px', boxShadow: `0 4px 16px ${c.hex}60`, border: '3px solid rgba(255,255,255,0.12)' }} />
        <div style={{ fontSize: 11, fontWeight: 600, marginBottom: 3 }}>{c.name}</div>
        <div style={{ fontFamily: 'monospace', fontSize: 9, color: 'var(--text-muted)' }}>{c.hex}</div>
        <div style={{ marginTop: 5, height: 3, background: 'rgba(255,255,255,0.07)', borderRadius: 2, overflow: 'hidden' }}>
          <div style={{ height: '100%', width: `${c.score}%`, background: 'linear-gradient(90deg,#9b5de5,#d4a0ff)', borderRadius: 2 }} />
        </div>
        <div style={{ fontSize: 9, color: 'var(--accent-1)', marginTop: 3 }}>{c.score}%</div>
      </div>
    </div>
  );
}

/* ─────────────────────────────────────────────
   INDIAN CARD — with Pexels traditional outfit photo
───────────────────────────────────────────────*/
function IndianCard({ outfit, index, gender }) {
  const query = buildIndianQuery(outfit, gender);
  return (
    <div className="card" style={{ padding: 0, overflow: 'hidden' }}>
      {HAS_PEXELS && <PexelsCard query={query} height={180} radius={0} />}
      <div style={{ padding: 14, display: 'flex', gap: 12, alignItems: 'flex-start' }}>
        <div style={{ width: 42, height: 42, borderRadius: 10, background: 'linear-gradient(135deg,#ff9933,#138808,#000080)', display: 'flex', alignItems: 'center', justifyContent: 'center', fontSize: 20, flexShrink: 0 }}>🥻</div>
        <div>
          <div style={{ fontSize: 9, letterSpacing: 2, color: 'var(--text-muted)', textTransform: 'uppercase', marginBottom: 4 }}>Look {index + 1}</div>
          <div style={{ fontSize: 13, lineHeight: 1.55 }}>{outfit}</div>
        </div>
      </div>
    </div>
  );
}

/* ─────────────────────────────────────────────
   MAKEUP TAB COMPONENT
───────────────────────────────────────────────*/
function MakeupTab({ makeup, skinHex, imageUrl, recColors, gender, pexelsKey }) {
  const [activeSection, setActiveSection] = useState('look');

  const sections = [
    { id: 'look',       label: '✨ Look',        icon: '✨' },
    { id: 'lip',        label: '💋 Lips',        icon: '💋' },
    { id: 'blush',      label: '🌸 Blush',       icon: '🌸' },
    { id: 'eyeshadow',  label: '👁 Eyes',        icon: '👁' },
    { id: 'foundation', label: '🧴 Foundation',  icon: '🧴' },
    { id: 'highlight',  label: '✦ Highlight',    icon: '✦' },
    { id: 'contour',    label: '◐ Contour',      icon: '◐' },
    { id: 'nail',       label: '💅 Nails',       icon: '💅' },
  ];

  if (!makeup || Object.keys(makeup).length === 0) {
    return (
      <div style={{ textAlign: 'center', padding: '60px 24px', color: 'var(--text-secondary)' }}>
        <div style={{ fontSize: 48, marginBottom: 16 }}>💄</div>
        <p>Makeup suggestions are available after skin analysis.</p>
      </div>
    );
  }

  const occ   = makeup.occasion_look || {};
  const lip   = makeup.lip || {};
  const blush = makeup.blush || {};
  const eye   = makeup.eyeshadow || {};
  const found = makeup.foundation || {};
  const hi    = makeup.highlight || {};
  const con   = makeup.contour || {};
  const nail  = makeup.nail || {};

  return (
    <div style={{ display: 'grid', gridTemplateColumns: '300px 1fr', gap: 24, alignItems: 'start' }}>
      {/* Left — photo + skin tone */}
      <div style={{ position: 'sticky', top: 76 }}>
        {imageUrl && (
          <PhotoPanel imageUrl={imageUrl} skinHex={skinHex} recColors={recColors} label="Makeup Profile" />
        )}
        <div style={{ marginTop: 14 }}>
          {/* Skin swatch */}
          <div className="card" style={{ display: 'flex', alignItems: 'center', gap: 14, padding: '14px 16px' }}>
            <div style={{ width: 48, height: 48, borderRadius: '50%', background: skinHex, border: '3px solid rgba(255,255,255,0.15)', boxShadow: `0 0 20px ${skinHex}60`, flexShrink: 0 }} />
            <div>
              <div style={{ fontSize: 9, letterSpacing: 2, color: 'var(--text-muted)', textTransform: 'uppercase', marginBottom: 3 }}>Your Skin Tone</div>
              <div style={{ fontSize: 13, fontWeight: 600, textTransform: 'capitalize' }}>{cap(makeup.undertone_label)} · {cap(makeup.depth_label)}</div>
              <div style={{ fontFamily: 'monospace', fontSize: 11, color: 'var(--accent-1)', marginTop: 2 }}>{skinHex}</div>
            </div>
          </div>
          {/* Occasion look pill */}
          {occ.look_name && (
            <div className="card" style={{ marginTop: 10, padding: '12px 16px' }}>
              <div style={{ fontSize: 9, letterSpacing: 2, color: 'var(--text-muted)', textTransform: 'uppercase', marginBottom: 6 }}>Occasion Look</div>
              <div style={{ fontSize: 15, fontFamily: 'var(--font-display)', fontWeight: 600, marginBottom: 4, color: 'var(--gold)' }}>{occ.look_name}</div>
              <div style={{ display: 'flex', gap: 8, flexWrap: 'wrap' }}>
                <span style={{ fontSize: 10, padding: '3px 9px', borderRadius: 20, background: 'rgba(155,93,229,0.15)', color: 'var(--accent-1)', border: '1px solid rgba(155,93,229,0.25)' }}>
                  ⏱ {occ.time}
                </span>
                <span style={{ fontSize: 10, padding: '3px 9px', borderRadius: 20, background: 'rgba(232,201,122,0.1)', color: 'var(--gold)', border: '1px solid rgba(232,201,122,0.22)' }}>
                  {occ.intensity}
                </span>
              </div>
            </div>
          )}
        </div>
      </div>

      {/* Right — makeup sections */}
      <div>
        <h2 style={{ fontFamily: 'var(--font-display)', fontSize: 26, marginBottom: 6 }}>
          Makeup <em style={{ fontStyle: 'italic', color: 'var(--gold)' }}>Recommendations</em>
        </h2>
        <p style={{ color: 'var(--text-secondary)', fontSize: 13, marginBottom: 20 }}>
          Personalised for your <strong style={{ color: 'var(--text-primary)' }}>{cap(makeup.undertone_label)} {cap(makeup.depth_label)}</strong> skin tone.
        </p>

        {/* Section nav pills */}
        <div style={{ display: 'flex', gap: 6, flexWrap: 'wrap', marginBottom: 22, borderBottom: '1px solid rgba(255,255,255,0.07)', paddingBottom: 14 }}>
          {sections.map(s => (
            <button key={s.id} onClick={() => setActiveSection(s.id)} style={{
              padding: '6px 14px', borderRadius: 20, border: '1px solid',
              fontSize: 11, fontWeight: 500, cursor: 'pointer',
              fontFamily: 'var(--font-body)', transition: 'all .2s',
              background: activeSection === s.id ? 'linear-gradient(135deg,#c71585,#ff69b4)' : 'transparent',
              borderColor: activeSection === s.id ? 'transparent' : 'rgba(255,255,255,0.1)',
              color: activeSection === s.id ? '#fff' : 'var(--text-secondary)',
              boxShadow: activeSection === s.id ? '0 3px 12px rgba(199,21,133,0.3)' : 'none',
            }}>{s.label}</button>
          ))}
        </div>

        {/* ── OCCASION LOOK ── */}
        {activeSection === 'look' && occ.look_name && (
          <div style={{ display: 'flex', flexDirection: 'column', gap: 14 }}>
            <div className="card" style={{ borderLeft: '3px solid var(--gold)', padding: '20px 22px' }}>
              <div style={{ fontSize: 10, letterSpacing: 2, color: 'var(--text-muted)', textTransform: 'uppercase', marginBottom: 8 }}>Complete Look</div>
              <div style={{ fontFamily: 'var(--font-display)', fontSize: 22, fontWeight: 600, marginBottom: 10, color: 'var(--gold)' }}>{occ.look_name}</div>
              <p style={{ fontSize: 13, color: 'var(--text-secondary)', lineHeight: 1.75, marginBottom: 16 }}>{occ.description}</p>
              <div style={{ display: 'flex', gap: 8, marginBottom: 16, flexWrap: 'wrap' }}>
                <span style={{ fontSize: 11, padding: '4px 12px', borderRadius: 20, background: 'rgba(155,93,229,0.15)', color: 'var(--accent-1)', border: '1px solid rgba(155,93,229,0.25)' }}>
                  ⏱ {occ.time}
                </span>
                <span style={{ fontSize: 11, padding: '4px 12px', borderRadius: 20, background: 'rgba(232,201,122,0.1)', color: 'var(--gold)', border: '1px solid rgba(232,201,122,0.22)' }}>
                  Intensity: {occ.intensity}
                </span>
              </div>
              <div style={{ fontSize: 10, letterSpacing: 2, color: 'var(--text-muted)', textTransform: 'uppercase', marginBottom: 10 }}>Key Products</div>
              <div style={{ display: 'flex', flexWrap: 'wrap', gap: 8 }}>
                {(occ.key_products || []).map((p, i) => (
                  <div key={i} style={{ padding: '6px 13px', borderRadius: 20, background: 'rgba(255,105,180,0.1)', border: '1px solid rgba(255,105,180,0.2)', fontSize: 12, color: '#ff69b4' }}>
                    {p}
                  </div>
                ))}
              </div>
            </div>
          </div>
        )}

        {/* ── LIP ── */}
        {activeSection === 'lip' && (
          <div style={{ display: 'flex', flexDirection: 'column', gap: 14 }}>
            <div className="card">
              <div style={{ fontSize: 10, letterSpacing: 2, color: 'var(--text-muted)', textTransform: 'uppercase', marginBottom: 12 }}>Best Lip Colours for You</div>
              <div style={{ display: 'grid', gridTemplateColumns: 'repeat(auto-fill,minmax(130px,1fr))', gap: 12, marginBottom: 18 }}>
                {(lip.colors || []).map((c, i) => (
                  <div key={i} style={{ textAlign: 'center' }}>
                    <div style={{ width: 50, height: 50, borderRadius: '50%', background: c.hex, margin: '0 auto 8px', border: '3px solid rgba(255,255,255,0.15)', boxShadow: `0 4px 16px ${c.hex}60` }} />
                    <div style={{ fontSize: 11, fontWeight: 600, marginBottom: 2 }}>{c.name}</div>
                    <div style={{ fontFamily: 'monospace', fontSize: 9, color: 'var(--text-muted)', marginBottom: 4 }}>{c.hex}</div>
                    <div style={{ fontSize: 10, color: 'var(--text-muted)', lineHeight: 1.4 }}>{c.desc}</div>
                  </div>
                ))}
              </div>
              {lip.tip && (
                <div style={{ padding: '12px 14px', background: 'rgba(255,105,180,0.08)', borderRadius: 9, border: '1px solid rgba(255,105,180,0.18)', fontSize: 13, color: 'var(--text-secondary)', lineHeight: 1.6 }}>
                  💋 <strong>Pro tip:</strong> {lip.tip}
                </div>
              )}
            </div>
            {(lip.avoid || []).length > 0 && (
              <div className="card" style={{ borderColor: 'rgba(255,50,50,0.2)', background: 'rgba(255,50,50,0.04)' }}>
                <div style={{ fontSize: 10, letterSpacing: 2, color: 'var(--text-muted)', textTransform: 'uppercase', marginBottom: 10 }}>⚠ Shades to Avoid</div>
                <div style={{ display: 'flex', flexWrap: 'wrap', gap: 8 }}>
                  {lip.avoid.map((a, i) => (
                    <div key={i} style={{ padding: '5px 12px', borderRadius: 20, background: 'rgba(255,77,109,0.1)', border: '1px solid rgba(255,77,109,0.2)', fontSize: 12, color: '#ff4d6d' }}>
                      ✕ {a}
                    </div>
                  ))}
                </div>
              </div>
            )}
          </div>
        )}

        {/* ── BLUSH ── */}
        {activeSection === 'blush' && (
          <div style={{ display: 'flex', flexDirection: 'column', gap: 14 }}>
            <div className="card">
              <div style={{ fontSize: 10, letterSpacing: 2, color: 'var(--text-muted)', textTransform: 'uppercase', marginBottom: 12 }}>Best Blush Shades</div>
              <div style={{ display: 'flex', flexWrap: 'wrap', gap: 18, marginBottom: 18 }}>
                {(blush.colors || []).map((c, i) => (
                  <div key={i} style={{ display: 'flex', alignItems: 'center', gap: 12, padding: '11px 16px', background: 'rgba(255,255,255,0.03)', borderRadius: 10, border: '1px solid rgba(255,255,255,0.07)', flex: '1 1 calc(50% - 9px)' }}>
                    <div style={{ width: 40, height: 40, borderRadius: '50%', background: c.hex, flexShrink: 0, border: '2px solid rgba(255,255,255,0.15)', boxShadow: `0 2px 12px ${c.hex}60` }} />
                    <div>
                      <div style={{ fontSize: 13, fontWeight: 600, marginBottom: 2 }}>{c.name}</div>
                      <div style={{ fontFamily: 'monospace', fontSize: 9, color: 'var(--text-muted)', marginBottom: 3 }}>{c.hex}</div>
                      <div style={{ fontSize: 11, color: 'var(--text-muted)' }}>{c.desc}</div>
                    </div>
                  </div>
                ))}
              </div>
              {blush.tip && (
                <div style={{ padding: '12px 14px', background: 'rgba(255,105,180,0.08)', borderRadius: 9, border: '1px solid rgba(255,105,180,0.18)', fontSize: 13, color: 'var(--text-secondary)', lineHeight: 1.6 }}>
                  🌸 <strong>Application tip:</strong> {blush.tip}
                </div>
              )}
            </div>
          </div>
        )}

        {/* ── EYESHADOW ── */}
        {activeSection === 'eyeshadow' && (
          <div style={{ display: 'flex', flexDirection: 'column', gap: 14 }}>
            <div className="card">
              <div style={{ fontSize: 10, letterSpacing: 2, color: 'var(--text-muted)', textTransform: 'uppercase', marginBottom: 12 }}>Recommended Eye Palettes</div>
              <div style={{ display: 'flex', flexDirection: 'column', gap: 14, marginBottom: 16 }}>
                {(eye.palettes || []).map((p, i) => (
                  <div key={i} style={{ padding: '14px 16px', background: 'rgba(255,255,255,0.03)', borderRadius: 10, border: '1px solid rgba(255,255,255,0.07)', display: 'flex', alignItems: 'center', gap: 14 }}>
                    <div style={{ width: 44, height: 44, borderRadius: 8, background: p.hex, flexShrink: 0, border: '2px solid rgba(255,255,255,0.15)', boxShadow: `0 2px 12px ${p.hex}60` }} />
                    <div style={{ flex: 1 }}>
                      <div style={{ fontSize: 13, fontWeight: 600, marginBottom: 6 }}>{p.name}</div>
                      <div style={{ display: 'flex', flexWrap: 'wrap', gap: 5 }}>
                        {(p.shades || []).map((s, si) => (
                          <span key={si} style={{ padding: '2px 8px', borderRadius: 10, background: 'rgba(255,255,255,0.06)', fontSize: 10, color: 'var(--text-secondary)' }}>{s}</span>
                        ))}
                      </div>
                    </div>
                  </div>
                ))}
              </div>
              {eye.tip && (
                <div style={{ padding: '12px 14px', background: 'rgba(255,105,180,0.08)', borderRadius: 9, border: '1px solid rgba(255,105,180,0.18)', fontSize: 13, color: 'var(--text-secondary)', lineHeight: 1.6, marginBottom: 10 }}>
                  👁 <strong>Eye tip:</strong> {eye.tip}
                </div>
              )}
              {eye.liner && (
                <div style={{ padding: '12px 14px', background: 'rgba(0,229,200,0.06)', borderRadius: 9, border: '1px solid rgba(0,229,200,0.15)', fontSize: 13, color: 'var(--text-secondary)', lineHeight: 1.6 }}>
                  ✏ <strong>Liner tip:</strong> {eye.liner}
                </div>
              )}
            </div>
          </div>
        )}

        {/* ── FOUNDATION ── */}
        {activeSection === 'foundation' && (
          <div style={{ display: 'flex', flexDirection: 'column', gap: 14 }}>
            <div className="card" style={{ borderLeft: `3px solid ${skinHex}` }}>
              <div style={{ fontSize: 10, letterSpacing: 2, color: 'var(--text-muted)', textTransform: 'uppercase', marginBottom: 12 }}>Foundation Guide</div>
              <div style={{ padding: '12px 14px', background: 'rgba(255,255,255,0.03)', borderRadius: 9, marginBottom: 14, fontSize: 13, color: 'var(--text-secondary)', lineHeight: 1.7 }}>
                🧴 {found.shade_tip}
              </div>
              {(found.shade_examples || []).length > 0 && (
                <>
                  <div style={{ fontSize: 10, letterSpacing: 2, color: 'var(--text-muted)', textTransform: 'uppercase', marginBottom: 10 }}>Your Shade Range</div>
                  <div style={{ display: 'flex', flexWrap: 'wrap', gap: 8, marginBottom: 14 }}>
                    {found.shade_examples.map((s, i) => (
                      <div key={i} style={{ padding: '6px 14px', borderRadius: 20, background: 'rgba(232,201,122,0.1)', border: '1px solid rgba(232,201,122,0.22)', fontSize: 12, color: 'var(--gold)' }}>
                        {s}
                      </div>
                    ))}
                  </div>
                </>
              )}
              <div style={{ fontSize: 10, letterSpacing: 2, color: 'var(--text-muted)', textTransform: 'uppercase', marginBottom: 10 }}>Best Finishes</div>
              <div style={{ display: 'flex', flexWrap: 'wrap', gap: 8 }}>
                {(found.finishes || []).map((f, i) => (
                  <div key={i} style={{ padding: '6px 14px', borderRadius: 20, background: 'rgba(0,229,200,0.08)', border: '1px solid rgba(0,229,200,0.2)', fontSize: 12, color: 'var(--accent-1)' }}>
                    ✓ {f}
                  </div>
                ))}
              </div>
            </div>
          </div>
        )}

        {/* ── HIGHLIGHT ── */}
        {activeSection === 'highlight' && (
          <div style={{ display: 'flex', flexDirection: 'column', gap: 14 }}>
            <div className="card">
              <div style={{ fontSize: 10, letterSpacing: 2, color: 'var(--text-muted)', textTransform: 'uppercase', marginBottom: 12 }}>Highlight Shades</div>
              <div style={{ display: 'flex', alignItems: 'center', gap: 16, marginBottom: 16, padding: '14px', background: 'rgba(255,255,255,0.03)', borderRadius: 10 }}>
                <div style={{ width: 60, height: 60, borderRadius: '50%', background: hi.hex || '#F5DEB3', flexShrink: 0, border: '3px solid rgba(255,255,255,0.15)', boxShadow: `0 0 24px ${hi.hex || '#F5DEB3'}60` }} />
                <div>
                  <div style={{ display: 'flex', flexWrap: 'wrap', gap: 7, marginBottom: 8 }}>
                    {(hi.shades || []).map((s, i) => (
                      <span key={i} style={{ padding: '4px 11px', borderRadius: 20, background: 'rgba(232,201,122,0.12)', border: '1px solid rgba(232,201,122,0.25)', fontSize: 11, color: 'var(--gold)' }}>{s}</span>
                    ))}
                  </div>
                  <p style={{ fontSize: 13, color: 'var(--text-secondary)', lineHeight: 1.6 }}>✦ {hi.tip}</p>
                </div>
              </div>
            </div>
          </div>
        )}

        {/* ── CONTOUR ── */}
        {activeSection === 'contour' && (
          <div style={{ display: 'flex', flexDirection: 'column', gap: 14 }}>
            <div className="card">
              <div style={{ fontSize: 10, letterSpacing: 2, color: 'var(--text-muted)', textTransform: 'uppercase', marginBottom: 12 }}>Contouring Guide</div>
              <div style={{ display: 'flex', alignItems: 'center', gap: 16, marginBottom: 16, padding: '14px', background: 'rgba(255,255,255,0.03)', borderRadius: 10 }}>
                <div style={{ width: 60, height: 60, borderRadius: '50%', background: con.hex || '#9A8070', flexShrink: 0, border: '3px solid rgba(255,255,255,0.15)' }} />
                <div>
                  <div style={{ fontSize: 13, fontWeight: 600, marginBottom: 6, color: 'var(--text-primary)' }}>Shade: {con.shade}</div>
                  <p style={{ fontSize: 13, color: 'var(--text-secondary)', lineHeight: 1.6 }}>◐ {con.tip}</p>
                </div>
              </div>
            </div>
          </div>
        )}

        {/* ── NAIL ── */}
        {activeSection === 'nail' && (
          <div style={{ display: 'flex', flexDirection: 'column', gap: 14 }}>
            <div className="card">
              <div style={{ fontSize: 10, letterSpacing: 2, color: 'var(--text-muted)', textTransform: 'uppercase', marginBottom: 14 }}>💅 Best Nail Colours</div>
              <div style={{ display: 'grid', gridTemplateColumns: 'repeat(auto-fill,minmax(100px,1fr))', gap: 14, marginBottom: 18 }}>
                {(nail.colors || []).map((c, i) => (
                  <div key={i} style={{ textAlign: 'center' }}>
                    <div style={{ width: 48, height: 48, borderRadius: '50%', background: c.hex, margin: '0 auto 8px', border: '3px solid rgba(255,255,255,0.15)', boxShadow: `0 4px 14px ${c.hex}60` }} />
                    <div style={{ fontSize: 11, fontWeight: 600, marginBottom: 2 }}>{c.name}</div>
                    <div style={{ fontFamily: 'monospace', fontSize: 9, color: 'var(--text-muted)' }}>{c.hex}</div>
                  </div>
                ))}
              </div>
              {nail.tip && (
                <div style={{ padding: '12px 14px', background: 'rgba(255,105,180,0.08)', borderRadius: 9, border: '1px solid rgba(255,105,180,0.18)', fontSize: 13, color: 'var(--text-secondary)', lineHeight: 1.6 }}>
                  💅 {nail.tip}
                </div>
              )}
            </div>
          </div>
        )}
      </div>
    </div>
  );
}

/* ─────────────────────────────────────────────
   MAIN RESULTS PAGE
───────────────────────────────────────────────*/
export default function ResultsPage({ data }) {
  const [activeTab, setActiveTab] = useState('overview');

  if (!data) {
    return (
      <div style={{ textAlign: 'center', padding: '100px 24px' }}>
        <p style={{ color: 'var(--text-secondary)', marginBottom: 24 }}>No analysis data found.</p>
        <Link to="/" className="btn btn-primary">← Analyze a Photo</Link>
      </div>
    );
  }

  const { skin_tone, recommendation, image_url, gender, occasion, weather } = data;
  if (!skin_tone || !recommendation) {
    return (
      <div style={{ textAlign: 'center', padding: '100px 24px' }}>
        <p style={{ color: 'var(--text-secondary)', marginBottom: 24 }}>Analysis incomplete.</p>
        <Link to="/" className="btn btn-primary">← Try Again</Link>
      </div>
    );
  }

  const skinHex   = skin_tone.dominant_color_hex || '#c8a882';
  const recColors = recommendation.recommended_colors || [];
  const tabs      = ['overview', 'outfits', 'colors', 'indian', 'makeup', 'tips'];
  const tabLabels = { overview: '✦ Overview', outfits: '👗 Outfits', colors: '🎨 Colors', indian: '🇮🇳 Indian', makeup: '💄 Makeup', tips: '💡 Tips' };

  // Reusable sticky side panel showing user's uploaded photo
  const sidePhoto = (lbl = '') => image_url ? (
    <div style={{ position: 'sticky', top: 76 }}>
      <PhotoPanel imageUrl={image_url} skinHex={skinHex} recColors={recColors} label={lbl} />
      <div style={{ display: 'grid', gridTemplateColumns: '1fr 1fr', gap: 8, marginTop: 10 }}>
        {[['Undertone', cap(skin_tone.undertone)], ['Depth', cap(skin_tone.depth)], ['Occasion', cap(occasion)], ['Match', `${Math.round(recommendation.confidence_score)}%`]].map(([k, v]) => (
          <div key={k} className="card" style={{ padding: '8px 12px', textAlign: 'center' }}>
            <div style={{ fontSize: 9, letterSpacing: 2, color: 'var(--text-muted)', textTransform: 'uppercase', marginBottom: 2 }}>{k}</div>
            <div style={{ fontSize: 14, fontWeight: 700, color: 'var(--accent-1)' }}>{v}</div>
          </div>
        ))}
      </div>
    </div>
  ) : null;

  return (
    <div style={{ maxWidth: 1280, margin: '0 auto', padding: '48px 24px' }}>

      {/* ── Header ── */}
      <div style={{ display: 'flex', alignItems: 'center', gap: 16, marginBottom: 24, flexWrap: 'wrap' }} className="fade-up">
        <Link to="/" className="btn btn-secondary" style={{ flexShrink: 0 }}>← New Analysis</Link>
        <div style={{ flex: 1 }}>
          <div className="section-label">Analysis Complete</div>
          <h1 className="section-title">Your Style <em>Profile</em></h1>
        </div>
        <PexelsBadge />
      </div>

      {/* ── Summary Hero ── */}
      <div className="card card-glow fade-up fade-up-1" style={{ marginBottom: 26, padding: 26 }}>
        <div style={{ display: 'grid', gridTemplateColumns: 'auto 1fr auto', gap: 24, alignItems: 'center' }}>
          <div style={{ display: 'flex', flexDirection: 'column', alignItems: 'center', gap: 7 }}>
            <div style={{ width: 86, height: 86, borderRadius: '50%', background: skinHex, boxShadow: `0 0 40px ${skinHex}70`, border: '3px solid rgba(255,255,255,0.15)' }} />
            <span style={{ fontSize: 10, color: 'var(--text-muted)' }}>Skin Tone</span>
            <span style={{ fontFamily: 'monospace', fontSize: 12, color: 'var(--accent-1)' }}>{skinHex}</span>
          </div>
          <div>
            <div style={{ display: 'flex', gap: 8, flexWrap: 'wrap', marginBottom: 12 }}>
              <span className={`badge badge-${skin_tone.undertone}`}>{cap(skin_tone.undertone)} Undertone</span>
              <span className={`badge badge-${skin_tone.depth}`}>{cap(skin_tone.depth)} Depth</span>
              {skin_tone.face_shape && skin_tone.face_shape !== 'unknown' && (
                <span className="badge" style={{ background: 'rgba(125,232,208,0.1)', color: 'var(--accent-3)', border: '1px solid rgba(125,232,208,0.25)' }}>{cap(skin_tone.face_shape)} Face</span>
              )}
              <span className="badge" style={{ background: 'rgba(232,201,122,0.1)', color: 'var(--gold)', border: '1px solid rgba(232,201,122,0.25)' }}>{cap(occasion)} · {cap(weather)}</span>
            </div>
            <p style={{ color: 'var(--text-secondary)', fontSize: 13, lineHeight: 1.75 }}>{recommendation.summary}</p>
          </div>
          <div style={{ textAlign: 'center', minWidth: 90 }}>
            <div style={{ width: 82, height: 82, borderRadius: '50%', margin: '0 auto 8px', background: `conic-gradient(#9b5de5 ${recommendation.confidence_score * 3.6}deg, rgba(255,255,255,0.05) 0deg)`, display: 'flex', alignItems: 'center', justifyContent: 'center' }}>
              <div style={{ width: 64, height: 64, borderRadius: '50%', background: 'var(--bg-mid)', display: 'flex', alignItems: 'center', justifyContent: 'center' }}>
                <span style={{ fontSize: 16, fontWeight: 700, color: 'var(--accent-1)' }}>{Math.round(recommendation.confidence_score)}%</span>
              </div>
            </div>
            <div style={{ fontSize: 9, color: 'var(--text-muted)', letterSpacing: 2 }}>AI MATCH</div>
          </div>
        </div>
      </div>

      {/* ── Tabs ── */}
      <div style={{ display: 'flex', gap: 7, marginBottom: 24, flexWrap: 'wrap' }} className="fade-up fade-up-2">
        {tabs.map(t => (
          <button key={t} onClick={() => setActiveTab(t)} style={{
            padding: '7px 18px', borderRadius: 50, border: '1px solid',
            fontSize: 12, cursor: 'pointer', fontFamily: 'var(--font-body)', transition: 'all .2s',
            background: activeTab === t ? 'linear-gradient(135deg,#9b5de5,#d4a0ff)' : 'transparent',
            borderColor: activeTab === t ? 'transparent' : 'rgba(255,255,255,0.1)',
            color: activeTab === t ? '#fff' : 'var(--text-secondary)',
            fontWeight: activeTab === t ? 600 : 400,
            boxShadow: activeTab === t ? '0 3px 14px rgba(155,93,229,0.32)' : 'none',
          }}>{tabLabels[t]}</button>
        ))}
      </div>

      {/* ══ OVERVIEW ══ */}
      {activeTab === 'overview' && (
        <div className="fade-up" style={{ display: 'grid', gridTemplateColumns: '320px 1fr', gap: 24, alignItems: 'start' }}>
          {sidePhoto('Your Analysis')}
          <div style={{ display: 'flex', flexDirection: 'column', gap: 16 }}>
            <div className="card">
              <div className="section-label">Skin Profile</div>
              <div style={{ display: 'grid', gridTemplateColumns: '1fr 1fr', gap: 12, marginTop: 12 }}>
                {[['Undertone', cap(skin_tone.undertone)], ['Depth', cap(skin_tone.depth)], ['Face Shape', cap(skin_tone.face_shape)], ['Face Detected', skin_tone.face_detected ? 'Yes ✓' : 'Fallback'], ['AI Confidence', `${skin_tone.analysis_confidence}%`], ['Hex Code', skinHex]].map(([k, v]) => (
                  <div key={k}>
                    <div style={{ fontSize: 9, letterSpacing: 2, color: 'var(--text-muted)', textTransform: 'uppercase', marginBottom: 3 }}>{k}</div>
                    <div style={{ fontSize: 13, fontWeight: 500, textTransform: 'capitalize' }}>{v}</div>
                  </div>
                ))}
              </div>
            </div>
            <div className="card">
              <div className="section-label" style={{ marginBottom: 12 }}>Your Colour Picks</div>
              <div style={{ display: 'flex', flexWrap: 'wrap', gap: 10 }}>
                {recColors.slice(0, 7).map(c => (
                  <div key={c.hex} title={`${c.name} · ${c.score}%`}
                    style={{ width: 46, height: 46, borderRadius: '50%', background: c.hex, border: '2px solid rgba(255,255,255,0.15)', boxShadow: `0 2px 14px ${c.hex}60`, transition: 'transform .15s', cursor: 'default' }}
                    onMouseEnter={e => e.currentTarget.style.transform = 'scale(1.18)'}
                    onMouseLeave={e => e.currentTarget.style.transform = 'scale(1)'} />
                ))}
              </div>
            </div>
            {/* Overview Pexels reference */}
            {HAS_PEXELS && (
              <div className="card" style={{ padding: 0, overflow: 'hidden' }}>
                <div style={{ padding: '12px 16px 10px', borderBottom: '1px solid rgba(255,255,255,0.07)' }}>
                  <div className="section-label">Fashion Reference · Pexels</div>
                </div>
                <PexelsCard query={`${cap(skin_tone.undertone)} skin tone ${cap(occasion)} fashion outfit ${gender === 'female' ? 'women' : 'men'}`} height={200} radius={0} />
              </div>
            )}
            <div className="card">
              <div className="section-label">Seasonal Advice</div>
              <p style={{ fontSize: 13, color: 'var(--text-secondary)', lineHeight: 1.75, marginTop: 8 }}>{recommendation.seasonal_tips}</p>
            </div>
          </div>
        </div>
      )}

      {/* ══ OUTFITS ══ */}
      {activeTab === 'outfits' && (
        <div className="fade-up" style={{ display: 'grid', gridTemplateColumns: '300px 1fr', gap: 24, alignItems: 'start' }}>
          {sidePhoto(`${cap(occasion)} · ${cap(weather)}`)}
          <div>
            <h2 style={{ fontFamily: 'var(--font-display)', fontSize: 26, marginBottom: HAS_PEXELS ? 8 : 18 }}>
              Complete Outfit <em style={{ color: 'var(--gold)', fontStyle: 'italic' }}>Combinations</em>
            </h2>
            {HAS_PEXELS && (
              <div style={{ fontSize: 11, color: 'rgba(255,255,255,0.35)', marginBottom: 14, display: 'flex', alignItems: 'center', gap: 6 }}>
                <span style={{ color: '#00e5c8' }}>📸</span> Real fashion photos from Pexels
              </div>
            )}
            <div style={{ display: 'flex', flexDirection: 'column', gap: 14 }}>
              {recommendation.full_outfits.map(o => (
                <OutfitCard key={o.outfit_number} outfit={o} recColors={recColors} gender={gender} occasion={occasion} />
              ))}
            </div>
            <div style={{ display: 'grid', gridTemplateColumns: 'repeat(auto-fit,minmax(190px,1fr))', gap: 12, marginTop: 20 }}>
              {[['👕 Top Wear', recommendation.top_wear], ['👖 Bottom Wear', recommendation.bottom_wear], ['💍 Accessories', recommendation.accessories]].map(([title, items]) => (
                <div key={title} className="card">
                  <div className="section-label" style={{ marginBottom: 8 }}>{title}</div>
                  {(items || []).map((t, i) => (
                    <div key={i} style={{ display: 'flex', gap: 8, padding: '6px 0', borderBottom: '1px solid rgba(255,255,255,0.04)', fontSize: 12, color: 'var(--text-secondary)' }}>
                      <span style={{ color: 'var(--accent-1)' }}>▸</span><span>{t}</span>
                    </div>
                  ))}
                </div>
              ))}
            </div>
          </div>
        </div>
      )}

      {/* ══ COLORS ══ */}
      {activeTab === 'colors' && (
        <div className="fade-up" style={{ display: 'grid', gridTemplateColumns: '300px 1fr', gap: 24, alignItems: 'start' }}>
          {sidePhoto('Colour Profile')}
          <div>
            <h2 style={{ fontFamily: 'var(--font-display)', fontSize: 26, marginBottom: 6 }}>Your Colour <em style={{ fontStyle: 'italic', color: 'var(--gold)' }}>Palette</em></h2>
            <p style={{ color: 'var(--text-secondary)', marginBottom: 22, fontSize: 13 }}>Matched to your undertone and depth.</p>
            <div className="section-label" style={{ marginBottom: 12 }}>✅ Recommended Colors</div>
            <div style={{ display: 'grid', gridTemplateColumns: 'repeat(auto-fill,minmax(140px,1fr))', gap: 12, marginBottom: 28 }}>
              {recColors.map(c => <ColorCard key={c.hex} color={c} undertone={skin_tone.undertone} />)}
            </div>
            <div className="section-label" style={{ marginBottom: 12 }}>⚠ Colors to Avoid</div>
            <div style={{ display: 'flex', flexWrap: 'wrap', gap: 9 }}>
              {(recommendation.avoid_colors || []).map(c => (
                <div key={c.hex} style={{ display: 'flex', alignItems: 'center', gap: 9, padding: '8px 13px', background: 'rgba(255,50,50,0.05)', border: '1px solid rgba(255,50,50,0.15)', borderRadius: 9 }}>
                  <div style={{ width: 24, height: 24, borderRadius: '50%', background: c.hex, border: '2px solid rgba(255,80,80,0.3)', position: 'relative', flexShrink: 0 }}>
                    <span style={{ position: 'absolute', top: -7, right: -5, fontSize: 11, color: '#ff4d6d', fontWeight: 700 }}>✕</span>
                  </div>
                  <span style={{ fontSize: 13, color: 'var(--text-secondary)' }}>{c.name}</span>
                </div>
              ))}
            </div>
          </div>
        </div>
      )}

      {/* ══ INDIAN ══ */}
      {activeTab === 'indian' && (
        <div className="fade-up" style={{ display: 'grid', gridTemplateColumns: '300px 1fr', gap: 24, alignItems: 'start' }}>
          {sidePhoto('Indian Styling')}
          <div>
            <h2 style={{ fontFamily: 'var(--font-display)', fontSize: 26, marginBottom: 8 }}>🇮🇳 Indian <em style={{ fontStyle: 'italic', color: 'var(--gold)' }}>Outfit Suggestions</em></h2>
            <p style={{ color: 'var(--text-secondary)', marginBottom: 24, fontSize: 13 }}>Traditional wear curated for your skin tone.</p>
            <div style={{ display: 'grid', gridTemplateColumns: 'repeat(auto-fit,minmax(270px,1fr))', gap: 16 }}>
              {(recommendation.indian_outfits || []).map((outfit, i) => (
                <IndianCard key={i} outfit={outfit} index={i} gender={gender} />
              ))}
            </div>
          </div>
        </div>
      )}

      {/* ══ MAKEUP ══ */}
      {activeTab === 'makeup' && (
        <div className="fade-up">
          <MakeupTab
            makeup={recommendation.makeup_suggestions || {}}
            skinHex={skinHex}
            imageUrl={image_url}
            recColors={recColors}
            gender={gender}
            pexelsKey={HAS_PEXELS}
          />
        </div>
      )}

      {/* ══ TIPS ══ */}
      {activeTab === 'tips' && (
        <div className="fade-up" style={{ display: 'grid', gridTemplateColumns: '300px 1fr', gap: 24, alignItems: 'start' }}>
          {sidePhoto('Styling Tips')}
          <div style={{ display: 'flex', flexDirection: 'column', gap: 16 }}>
            <h2 style={{ fontFamily: 'var(--font-display)', fontSize: 26 }}>Styling <em style={{ fontStyle: 'italic', color: 'var(--gold)' }}>Tips</em> &amp; Advice</h2>
            {(recommendation.styling_tips || []).length > 0 && (
              <div className="card card-glow">
                <div className="section-label">Face Shape Styling ({cap(skin_tone.face_shape)})</div>
                {recommendation.styling_tips.map((tip, i) => (
                  <div key={i} style={{ display: 'flex', gap: 11, padding: '9px 0', borderBottom: i < recommendation.styling_tips.length - 1 ? '1px solid rgba(255,255,255,0.06)' : 'none' }}>
                    <span style={{ color: 'var(--accent-1)', flexShrink: 0 }}>✦</span>
                    <p style={{ fontSize: 13, color: 'var(--text-secondary)', lineHeight: 1.65 }}>{tip}</p>
                  </div>
                ))}
              </div>
            )}
            {recommendation.weather_tips && (
              <div className="card">
                <div className="section-label">Weather &amp; Fabric Advice</div>
                {[['💡 Main Tip', recommendation.weather_tips.tip], ['✅ Best Fabrics', recommendation.weather_tips.fabrics?.join(', ')], ['⚠ Avoid', recommendation.weather_tips.avoid], ['🧥 Layering', recommendation.weather_tips.layers]].map(([lb, val]) => val && (
                  <div key={lb} style={{ padding: '9px 0', borderBottom: '1px solid rgba(255,255,255,0.06)' }}>
                    <div style={{ fontSize: 9, color: 'var(--text-muted)', marginBottom: 4, letterSpacing: 1 }}>{lb}</div>
                    <p style={{ fontSize: 13, color: 'var(--text-secondary)' }}>{val}</p>
                  </div>
                ))}
              </div>
            )}
            <div className="card">
              <div className="section-label">Seasonal Recommendations</div>
              <p style={{ fontSize: 13, color: 'var(--text-secondary)', lineHeight: 1.8, marginTop: 9 }}>{recommendation.seasonal_tips}</p>
            </div>
          </div>
        </div>
      )}

      {/* Pexels attribution */}
      {HAS_PEXELS && (
        <div style={{ textAlign: 'center', marginTop: 48, fontSize: 11, color: 'rgba(255,255,255,0.22)' }}>
          Fashion photos provided by{' '}
          <a href="https://www.pexels.com" target="_blank" rel="noreferrer" style={{ color: 'rgba(0,229,200,0.45)' }}>Pexels</a>
        </div>
      )}
    </div>
  );
}
