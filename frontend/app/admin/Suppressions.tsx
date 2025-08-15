'use client';
import React, { useEffect, useState } from 'react';
const BACKEND = process.env.NEXT_PUBLIC_BACKEND_URL || 'http://localhost:8000';

export default function Suppressions({ token }: { token: string }) {
  const [rows, setRows] = useState<any[]>([]);
  const [email, setEmail] = useState('');

  const load = async () => {
    const data = await fetch(`${BACKEND}/admin/suppressions`, { headers: { Authorization: `Bearer ${token}` } }).then(r=>r.json());
    setRows(data);
  };
  const del = async () => {
    if (!email) return;
    await fetch(`${BACKEND}/admin/suppressions?email=${encodeURIComponent(email)}`, { method: 'DELETE', headers: { Authorization: `Bearer ${token}` } });
    setEmail(''); load();
  };

  useEffect(()=>{ if(token) load(); }, [token]);

  return (
    <div style={{ border:'1px solid #eee', borderRadius:12, padding:12, background:'#fff' }}>
      <div style={{ display:'flex', gap:8, alignItems:'center', marginBottom:8 }}>
        <input placeholder="email to unsuppress" value={email} onChange={e=>setEmail(e.target.value)} style={{ padding:'0.5rem 0.7rem', border:'1px solid #ddd', borderRadius:8 }} />
        <button onClick={del} style={{ padding:'0.5rem 0.7rem', border:'1px solid #000', borderRadius:8, background:'#000', color:'#fff' }}>Unsuppress</button>
      </div>
      <table style={{ width:'100%', borderCollapse:'collapse' }}>
        <thead><tr><th style={th}>Email</th><th style={th}>Provider</th><th style={th}>Reason</th><th style={th}>When</th></tr></thead>
        <tbody>
          {rows.map((r:any, i:number)=>(
            <tr key={i}><td style={td}>{r.email}</td><td style={td}>{r.provider}</td><td style={td}>{r.reason}</td><td style={td}>{r.event_time}</td></tr>
          ))}
        </tbody>
      </table>
    </div>
  );
}
const th = { textAlign:'left', borderBottom:'1px solid #eee', padding:'8px' };
const td = { borderBottom:'1px solid #f3f3f3', padding:'8px', verticalAlign:'top' };
