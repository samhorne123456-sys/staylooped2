'use client';
import React, { useState } from 'react';
const BACKEND = process.env.NEXT_PUBLIC_BACKEND_URL || 'http://localhost:8000';

export default function Home() {
  const [email, setEmail] = useState('');
  const [topics, setTopics] = useState('AI policy, Norway energy');
  const [status, setStatus] = useState<string|null>(null);
  const [loading, setLoading] = useState(false);

  const subscribe = async () => {
    setLoading(true); setStatus(null);
    const params = new URLSearchParams({ email, topics });
    const r = await fetch(`${BACKEND}/subscribe?${params.toString()}`, { method: 'POST' });
    if (r.ok) setStatus('Almost done! Check your inbox to confirm your subscription.');
    else {
      const data = await r.json().catch(()=>({detail:'Something went wrong'}));
      setStatus(data.detail || 'Something went wrong');
    }
    setLoading(false);
  };

  return (
    <main style={styles.wrap}>
      <header style={styles.header}>
        <h1 style={styles.title}>StayLooped</h1>
        <p style={styles.tagline}>Get a clean, legit news briefing every morning at 08:00 (Oslo).</p>
      </header>

      <section style={styles.card}>
        <label style={styles.label}>Email</label>
        <input style={styles.input} type="email" placeholder="you@example.com" value={email} onChange={e=>setEmail(e.target.value)} />

        <label style={styles.label}>Topics (comma separated)</label>
        <input style={styles.input} placeholder="e.g., AI policy, Norway energy" value={topics} onChange={e=>setTopics(e.target.value)} />

        <button onClick={subscribe} disabled={loading || !email || !topics} style={styles.primaryBtn}>
          {loading ? 'Submitting…' : 'Subscribe'}
        </button>

        {status && <p style={styles.status}>{status}</p>}
      </section>

      <section style={styles.faq}>
        <h3 style={{marginTop:0}}>What you'll get</h3>
        <ul>
          <li>Top legit stories only (clickbait filtered)</li>
          <li>Two-bullet summaries (source-faithful)</li>
          <li>One email per day, unsubscribe anytime</li>
        </ul>
      </section>

      <footer style={styles.footer}><small>© {new Date().getFullYear()} StayLooped</small></footer>
    </main>
  );
}

const styles: {[k:string]: any} = {
  wrap: { maxWidth: 680, margin: '3rem auto', padding: '0 1rem' },
  header: { textAlign:'center', marginBottom: 18 },
  title: { fontSize: '2rem', margin: 0, letterSpacing: -0.5 },
  tagline: { color: '#555', marginTop: 6 },
  card: { background:'#fff', border:'1px solid #eee', borderRadius: 14, padding: 18 },
  label: { display:'block', fontSize:14, color:'#333', marginTop:12, marginBottom:6 },
  input: { width:'100%', padding:'0.9rem 1rem', border:'1px solid #ddd', borderRadius:12, outlineOffset: 2 },
  primaryBtn: { marginTop:14, width:'100%', padding:'0.9rem 1rem', borderRadius:12, border:'1px solid #000', background:'#000', color:'#fff', cursor:'pointer' },
  status: { marginTop:12, color:'#333' },
  faq: { marginTop: 18, color: '#444', background:'#fafafa', border:'1px solid #f0f0f0', borderRadius: 12, padding: 18 },
  footer: { textAlign:'center', color:'#777', marginTop: 28 }
};
