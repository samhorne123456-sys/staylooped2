def render_digest_html(brand:str, email:str, topics:list[str], items_by_topic:dict[str,list[dict]], unsub_url:str, pixel_url:str, click_map:dict[str,str])->str:
    blocks=[]
    for t in topics:
        items=items_by_topic.get(t,[])[:5]
        if not items: continue
        lis=[]
        for a in items:
            lis.append(f'''
              <tr>
                <td style="padding:10px 0;border-bottom:1px solid #eee">
                  <a href="{click_map.get(a["url"], a["url"])}" style="font-size:16px;line-height:1.3;color:#111;text-decoration:none">{a["title"]}</a>
                  <div style="color:#666;font-size:12px;margin-top:4px">{a["source"]} • {a["published_at"]}</div>
                  <div style="white-space:pre-wrap;color:#222;font-size:14px;margin-top:6px">{a["summary"]}</div>
                </td>
              </tr>''')
        blocks.append(f'''<tr><td style="padding:14px 0 6px"><h2 style="margin:0 0 6px 0;font-size:18px">{t}</h2></td></tr>{''.join(lis)}''')
    body=''.join(blocks) or '<tr><td>No fresh stories yet. You will receive updates as soon as we find legit ones.</td></tr>'
    return f'''<!doctype html><html><head><meta name="viewport" content="width=device-width, initial-scale=1"><meta charSet="utf-8"></head>
<body style="margin:0;padding:0;background:#f6f7f9;font-family:system-ui,-apple-system,Segoe UI,Roboto,Arial">
  <table role="presentation" width="100%" cellspacing="0" cellpadding="0" style="background:#f6f7f9;padding:20px 0">
    <tr><td align="center">
      <table role="presentation" width="620" cellspacing="0" cellpadding="0" style="background:#fff;border:1px solid #eee;border-radius:12px;padding:18px">
        <tr><td>
          <h1 style="margin:0 0 6px 0;font-size:22px">{brand} — Your Daily Update</h1>
          <div style="color:#666;font-size:13px;margin-bottom:10px">To: {email}</div>
          <table role="presentation" width="100%" cellspacing="0" cellpadding="0">{body}</table>
          <div style="color:#777;font-size:12px;margin-top:16px">You’re receiving this because you subscribed to updates on: {', '.join(topics)}</div>
          <div style="color:#999;font-size:12px;margin-top:8px"><a href="{unsub_url}" style="color:#555">Unsubscribe</a></div>
        </td></tr>
      </table>
      <img src="{pixel_url}" width="1" height="1" alt=""/>
    </td></tr>
  </table>
</body></html>'''
