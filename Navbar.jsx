import React, { useState, useEffect } from 'react';
import { Link, useLocation } from 'react-router-dom';

const styles = {
  nav: {
    position: 'sticky', top: 0, zIndex: 100,
    background: 'rgba(13,5,24,0.85)', backdropFilter: 'blur(20px)',
    borderBottom: '1px solid rgba(255,255,255,0.06)',
    transition: 'all 0.3s ease',
  },
  navScrolled: { boxShadow: '0 4px 30px rgba(0,0,0,0.5)' },
  inner: {
    maxWidth: 1280, margin: '0 auto', padding: '0 24px',
    display: 'flex', alignItems: 'center', justifyContent: 'space-between',
    height: 64,
  },
  logo: {
    display: 'flex', alignItems: 'center', gap: 10,
    textDecoration: 'none',
  },
  logoIcon: {
    width: 36, height: 36, borderRadius: '50%',
    background: 'linear-gradient(135deg,#9b5de5,#e8c97a)',
    display: 'flex', alignItems: 'center', justifyContent: 'center',
    fontSize: 18,
  },
  logoText: {
    fontFamily: 'Cormorant Garamond, serif', fontSize: 20,
    fontWeight: 500, color: '#f0e8d8', letterSpacing: '0.5px',
  },
  logoSub: { fontSize: 10, color: 'rgba(240,232,216,0.45)', letterSpacing: '2px', textTransform: 'uppercase' },
  links: { display: 'flex', alignItems: 'center', gap: 8 },
  link: {
    padding: '8px 18px', borderRadius: 50, fontSize: 14, fontWeight: 400,
    color: 'rgba(240,232,216,0.65)', textDecoration: 'none',
    transition: 'all 0.2s',
  },
  linkActive: {
    background: 'rgba(212,160,255,0.12)', color: '#d4a0ff',
    border: '1px solid rgba(212,160,255,0.2)',
  },
  ctaBtn: {
    padding: '8px 20px', borderRadius: 50, fontSize: 14, fontWeight: 500,
    background: 'linear-gradient(135deg,#9b5de5,#d4a0ff)',
    color: '#fff', textDecoration: 'none',
    boxShadow: '0 2px 12px rgba(155,93,229,0.35)',
    transition: 'all 0.2s',
  },
};

export default function Navbar() {
  const [scrolled, setScrolled] = useState(false);
  const location = useLocation();

  useEffect(() => {
    const onScroll = () => setScrolled(window.scrollY > 20);
    window.addEventListener('scroll', onScroll);
    return () => window.removeEventListener('scroll', onScroll);
  }, []);

  const navStyle = { ...styles.nav, ...(scrolled ? styles.navScrolled : {}) };

  const linkStyle = (path) => ({
    ...styles.link,
    ...(location.pathname === path ? styles.linkActive : {}),
  });

  return (
    <nav style={navStyle}>
      <div style={styles.inner}>
        <Link to="/" style={styles.logo}>
          <div style={styles.logoIcon}>✦</div>
          <div>
            <div style={styles.logoText}>StyleAI</div>
            <div style={styles.logoSub}>Personal Stylist</div>
          </div>
        </Link>
        <div style={styles.links}>
          <Link to="/" style={linkStyle('/')}>Home</Link>
          <Link to="/history" style={linkStyle('/history')}>History</Link>
          <Link to="/" style={styles.ctaBtn}>Analyze Now</Link>
        </div>
      </div>
    </nav>
  );
}
