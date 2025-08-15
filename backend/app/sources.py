import os, requests
def fetch_newsapi(topic:str, max_items:int=20)->list[dict]:
    key=os.getenv("NEWSAPI_KEY")
    if not key: return []
    r=requests.get("https://newsapi.org/v2/everything", params={"q":topic,"language":"en","sortBy":"publishedAt","pageSize":min(max_items,50),"apiKey":key}, timeout=20)
    r.raise_for_status()
    data=r.json()
    out=[]
    for a in data.get("articles", []):
        out.append({"title":a.get("title"),"description":a.get("description"),"url":a.get("url"),"source":(a.get("source") or {}).get("name"),"publishedAt":a.get("publishedAt"),"content":a.get("content")})
    return out
