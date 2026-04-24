import React, { useState, useCallback } from 'react';
import { useNavigate } from 'react-router-dom';
import { useDropzone } from 'react-dropzone';
import { uploadImage, analyzeImage } from '../services/api';

const OCCASIONS = ['casual','formal','wedding','party','business','date'];
const WEATHERS  = ['moderate','hot','cold','rainy'];
const GENDERS   = ['unspecified','female','male'];

const label = s => s.charAt(0).toUpperCase() + s.slice(1);

export default function HomePage({ onAnalysis }) {
  const navigate = useNavigate();
  const [file, setFile]         = useState(null);
  const [preview, setPreview]   = useState(null);
  const [gender, setGender]     = useState('unspecified');
  const [occasion, setOccasion] = useState('casual');
  const [weather, setWeather]   = useState('moderate');
  const [step, setStep]         = useState('idle'); // idle | uploading | analyzing | done | error
  const [progress, setProgress] = useState(0);
  const [statusMsg, setStatusMsg] = useState('');

  const onDrop = useCallback(accepted => {
    if (!accepted.length) return;
    const f = accepted[0];
    setFile(f);
    setPreview(URL.createObjectURL(f));
    setStep('idle');
  }, []);

  const { getRootProps, getInputProps, isDragActive } = useDropzone({
    onDrop, accept: { 'image/jpeg': [], 'image/png': [], 'image/webp': [] },
    maxSize: 10 * 1024 * 1024, multiple: false,
  });

  const handleAnalyze = async () => {
    if (!file) return;
    try {
      setStep('uploading'); setProgress(0);
      setStatusMsg('Uploading your image...');

      const fd = new FormData();
      fd.append('image', file);
      fd.append('gender', gender);
      fd.append('occasion', occasion);
      fd.append('weather', weather);

      const { data: upData } = await uploadImage(fd, p => setProgress(p));
      const imageId = upData.image_id;

      setStep('analyzing'); setStatusMsg('Detecting face & skin tone...');
      await new Promise(r => setTimeout(r, 600));
      setStatusMsg('Running AI color analysis...');
      await new Promise(r => setTimeout(r, 500));
      setStatusMsg('Generating outfit recommendations...');

      const { data: anaData } = await analyzeImage(imageId);
      onAnalysis(anaData.data);
      setStep('done');
      navigate('/results');
    } catch (err) {
      console.error(err);
      setStep('error');
      setStatusMsg(err.response?.data?.error || 'Analysis failed. Is the backend running?');
    }
  };

  const busy = step === 'uploading' || step === 'analyzing';

  return (
    <div style={{ maxWidth: 1100, margin: '0 auto', padding: '60px 24px' }}>
      {/* Hero */}
      <div style={{ textAlign: 'center', marginBottom: 60 }} className="fade-up">
        <div className="section-label">AI-Powered Fashion</div>
        <h1 className="section-title" style={{ marginBottom: 16 }}>
          Your Personal <em>AI Stylist</em>
        </h1>
        <p style={{ color: 'var(--text-secondary)', fontSize: 17, maxWidth: 540, margin: '0 auto' }}>
          Upload a photo and our AI will analyze your skin tone, detect your face shape, 
          and generate a personalized color palette and outfit recommendations just for you.
        </p>
      </div>

      <div style={{ display: 'grid', gridTemplateColumns: 'minmax(0,1.3fr) minmax(0,1fr)', gap: 28, alignItems: 'start' }}>
        {/* Upload zone */}
        <div className="fade-up fade-up-1">
          <div
            {...getRootProps()}
            style={{
              border: `2px dashed ${isDragActive ? 'var(--accent-1)' : preview ? 'rgba(212,160,255,0.4)' : 'rgba(255,255,255,0.12)'}`,
              borderRadius: 20,
              padding: preview ? 0 : '60px 40px',
              textAlign: 'center',
              cursor: 'pointer',
              background: isDragActive ? 'rgba(212,160,255,0.05)' : 'rgba(255,255,255,0.02)',
              transition: 'all 0.3s',
              overflow: 'hidden',
              minHeight: 380,
              display: 'flex', flexDirection: 'column', alignItems: 'center', justifyContent: 'center',
            }}
          >
            <input {...getInputProps()} />
            {preview ? (
              <div style={{ position: 'relative', width: '100%' }}>
                <img src={preview} alt="preview" style={{
                  width: '100%', maxHeight: 420, objectFit: 'cover', display: 'block',
                  borderRadius: 18,
                }} />
                <div style={{
                  position: 'absolute', bottom: 12, right: 12,
                  background: 'rgba(0,0,0,0.7)', borderRadius: 8,
                  padding: '6px 12px', fontSize: 12, color: 'rgba(240,232,216,0.8)',
                }}>
                  Click to change photo
                </div>
              </div>
            ) : (
              <>
                <div style={{ fontSize: 56, marginBottom: 20 }}>📸</div>
                <p style={{ fontSize: 17, marginBottom: 8, color: 'var(--text-primary)' }}>
                  {isDragActive ? 'Drop your photo here' : 'Drop your photo here'}
                </p>
                <p style={{ fontSize: 14, color: 'var(--text-muted)' }}>or click to browse — JPEG, PNG, WebP up to 10MB</p>
                <div style={{ marginTop: 24, padding: '10px 22px', borderRadius: 50, background: 'rgba(155,93,229,0.12)', border: '1px solid rgba(155,93,229,0.25)', fontSize: 13, color: 'var(--accent-1)' }}>
                  Upload a clear front-facing photo for best results
                </div>
              </>
            )}
          </div>
        </div>

        {/* Options panel */}
        <div className="fade-up fade-up-2" style={{ display: 'flex', flexDirection: 'column', gap: 20 }}>
          <div className="card">
            <h3 style={{ fontFamily: 'var(--font-display)', fontSize: 22, marginBottom: 20 }}>Style Preferences</h3>

            <OptionGroup label="Gender" value={gender} options={GENDERS} onChange={setGender} />
            <OptionGroup label="Occasion" value={occasion} options={OCCASIONS} onChange={setOccasion} />
            <OptionGroup label="Weather" value={weather} options={WEATHERS} onChange={setWeather} />
          </div>

          {/* Status */}
          {busy && (
            <div className="card card-glow" style={{ textAlign: 'center', padding: 28 }}>
              <div style={{ display: 'flex', justifyContent: 'center', marginBottom: 16 }}>
                <div className="spinner" />
              </div>
              <p style={{ color: 'var(--accent-1)', marginBottom: 12, fontSize: 14 }}>{statusMsg}</p>
              {step === 'uploading' && (
                <div className="progress-bar-track">
                  <div className="progress-bar-fill" style={{ width: `${progress}%` }} />
                </div>
              )}
              {step === 'analyzing' && (
                <p style={{ fontSize: 12, color: 'var(--text-muted)', marginTop: 8 }}>
                  This takes 5–15 seconds…
                </p>
              )}
            </div>
          )}

          {step === 'error' && (
            <div className="card" style={{ borderColor: 'rgba(255,100,100,0.3)', background: 'rgba(255,50,50,0.05)' }}>
              <p style={{ color: '#ff7070', fontSize: 14 }}>⚠ {statusMsg}</p>
            </div>
          )}

          <button className="btn btn-primary" style={{ width: '100%', justifyContent: 'center', padding: '16px 28px', fontSize: 16 }}
            onClick={handleAnalyze} disabled={!file || busy}>
            {busy ? 'Analyzing...' : '✦ Analyze My Style'}
          </button>

          {!file && (
            <p style={{ textAlign: 'center', fontSize: 12, color: 'var(--text-muted)' }}>
              Upload a photo above to get started
            </p>
          )}
        </div>
      </div>

      {/* Feature pills */}
      <div style={{ display: 'flex', flexWrap: 'wrap', gap: 12, justifyContent: 'center', marginTop: 64 }} className="fade-up fade-up-4">
        {[
          ['🎨','Color Analysis','K-Means clustering on skin pixels'],
          ['👤','Face Detection','MediaPipe landmark detection'],
          ['💡','Smart Outfits','Occasion & weather-aware pairing'],
          ['🇮🇳','Indian Fashion','Saree, Kurta, Sherwani options'],
          ['📊','Confidence Score','AI match percentage for each look'],
          ['🌿','Seasonal Tips','Season-specific styling advice'],
        ].map(([icon, title, desc]) => (
          <div key={title} className="card" style={{ padding: '14px 20px', display: 'flex', alignItems: 'flex-start', gap: 12, maxWidth: 240 }}>
            <span style={{ fontSize: 22 }}>{icon}</span>
            <div>
              <div style={{ fontSize: 13, fontWeight: 600, marginBottom: 2 }}>{title}</div>
              <div style={{ fontSize: 11, color: 'var(--text-muted)' }}>{desc}</div>
            </div>
          </div>
        ))}
      </div>
    </div>
  );
}

function OptionGroup({ label: lbl, value, options, onChange }) {
  return (
    <div style={{ marginBottom: 18 }}>
      <div style={{ fontSize: 11, letterSpacing: 2, textTransform: 'uppercase', color: 'var(--text-muted)', marginBottom: 8 }}>{lbl}</div>
      <div style={{ display: 'flex', flexWrap: 'wrap', gap: 8 }}>
        {options.map(o => (
          <button key={o} onClick={() => onChange(o)} style={{
            padding: '7px 16px', borderRadius: 50, border: '1px solid',
            fontSize: 13, cursor: 'pointer', transition: 'all 0.2s',
            background: value === o ? 'rgba(155,93,229,0.2)' : 'transparent',
            borderColor: value === o ? 'rgba(155,93,229,0.5)' : 'rgba(255,255,255,0.1)',
            color: value === o ? 'var(--accent-1)' : 'var(--text-secondary)',
            fontFamily: 'var(--font-body)',
          }}>
            {label(o)}
          </button>
        ))}
      </div>
    </div>
  );
}
