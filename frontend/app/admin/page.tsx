'use client';
import React, { useState } from 'react';
import Suppressions from './Suppressions';
const BACKEND = process.env.NEXT_PUBLIC_BACKEND_URL || 'http://localhost:8000';

export default function Admin() {
  const [token, setToken] = useState('');
  const [metrics, setMetrics] = useState<any>(null);
  const [subs, setSubs] = useState<any[]>([]);
  const [error, setError] = useState<string|null>(null);

  const load = async () => {
    setError(null);
    try {
      const m = await fetch(`${BACKEND}/admin/metrics`, { headers: { Authorization: `Bearer ${token}` } }).then(r=>r.json());
      if (m.detail) throw new Error(m.detail);
      setMetrics(m);
      const s = await fetch(`${BACKEND}/admin/subscribers`, { headers: { Authorization: `Bearer ${token}` } }).then(r=>r.json());
      if (s.detail) throw new Error(s.detail);
      setSubs(s);
    } catch (e:any) { setError(e.message || 'Failed to load'); }
  };

  return (
    <main style={{ maxWidth: 900, margin: '2rem auto', padding: '0 1rem', fontFamily:'Inter, ui-sans-serif, system-ui, -apple-system' }}>
      <h1 style={{ margin:0 }}>Admin Dashboard</h1>
      <p style={{ color:'#555' }}>Paste your admin token to view metrics.</p>
      <input placeholder="ADMIN_TOKEN" value={token} onChange={e=>setToken(e.target.value)} style={{ padding:'0.6rem 0.8rem', border:'1px solid #ddd', borderRadius:8, width:'100%', maxWidth:380 }} />
      <div style={{ marginTop:8 }}><button onClick={load} style={{ padding:'0.6rem 0.8rem', border:'1px solid #000', borderRadius:8, background:'#000', color:'#fff', cursor:'pointer' }}>Load</button></div>
      {error && <p style={{ color:'crimson' }}>{error}</p>}

      {metrics && (
        <section style={{ marginTop:16 }}>
          <h3 style={{ marginTop:0 }}>Metrics (last 7 days)</h3>
          <div style={{ display:'grid', gridTemplateColumns:'repeat(3, 1fr)', gap:12 }}>
            <Card label="Total subscribers" value={metrics.total_subscribers} />
            <Card label="Confirmed subscribers" value={metrics.confirmed_subscribers} />
            <Card label="Deliveries" value={metrics.deliveries_last7} />
            <Card label="Opens" value={metrics.opens_last7} />
            <Card label="Clicks" value={metrics.clicks_last7} />
          </div>
          <h4>Top Topics</h4>
          <ul>{metrics.top_topics.map((t:any)=> <li key={t.topic}>{t.topic} — {t.count}</li>)}</ul>
          <h4>Daily Deliveries</h4>
          <ul>{metrics.daily_deliveries.map((d:any)=> <li key={d.date}>{d.date}: {d.deliveries}</li>)}</ul>
        </section>
      )}

      <section style={{ marginTop:16 }}>
        <h3 style={{ marginTop:0 }}>Subscribers (latest 500)</h3>
        <div style={{ border:'1px solid #eee', borderRadius:12, padding:12, background:'#fff' }}>
          <table style={{ width:'100%', borderCollapse:'collapse' }}>
            <thead><tr><th style={th}>Email</th><th style={th}>Confirmed</th><th style={th}>Topics</th><th style={th}>Last sent</th></tr></thead>
            <tbody>
              {subs.map((s:any, i:number)=>(
                <tr key={i}>
                  <td style={td}>{s.email}</td>
                  <td style={td}>{s.confirmed ? 'Yes' : 'No'}</td>
                  <td style={td}>{(s.topics||[]).join(', ')}</td>
                  <td style={td}>{s.last_sent_at || '-'}</td>
                </tr>
              ))}
            </tbody>
          </table>
        </div>
      </section>

      <section style={{ marginTop:16 }}>
        <h3 style={{ marginTop:0 }}>Suppressions</h3>
        <Suppressions token={token} />
      </section>
    </main>
  );
}

function Card({label, value}:{label:string, value:any}){
  return (
    <div style={{ border:'1px solid #eee', borderRadius:12, padding:12, background:'#fff' }}>
      <div style={{ color:'#666', fontSize:13 }}>{label}</div>
      <div style={{ fontSize:22, fontWeight:600 }}>{value}</div>
    </div>
  );
}

const th = { textAlign:'left', borderBottom:'1px solid #eee', padding:'8px' };
const td = { borderBottom:'1px solid #f3f3f3', padding:'8px', verticalAlign:'top' };
