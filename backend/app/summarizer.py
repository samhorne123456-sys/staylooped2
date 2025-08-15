import os
def summarize_two_bullets(title:str, description:str, content:str|None)->str:
    api_key=os.getenv("OPENAI_API_KEY")
    text=(content or description or title or "").strip()
    if not text: return "- No details yet.\n- Open the source."
    if not api_key:
        snippet=text[:300].replace("\n"," ").strip()
        return f"- {snippet}\n- Source has more details."
    try:
        from openai import OpenAI
        client=OpenAI(api_key=api_key)
        prompt=f"""Summarize into exactly two concise bullet points. Only use facts in the text.

TEXT:
{title}
{description}
{content or ''}
"""
        resp=client.chat.completions.create(model="gpt-4o-mini", messages=[{"role":"system","content":"You write careful two-bullet summaries."},{"role":"user","content":prompt}], temperature=0.2, max_tokens=120)
        return resp.choices[0].message.content.strip()
    except Exception:
        snippet=text[:300].replace("\n"," ").strip()
        return f"- {snippet}\n- Source has more details."
