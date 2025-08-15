import re, datetime, urllib.parse
SCORES = {"reuters.com":0.95,"bbc.com":0.93,"apnews.com":0.93,"theguardian.com":0.88,"bloomberg.com":0.90,"ft.com":0.90,"wsj.com":0.90,"nytimes.com":0.88,"aljazeera.com":0.85,"techcrunch.com":0.80,"theverge.com":0.78}
CLICKBAIT_PAT = re.compile(r"\b(you won\'t believe|shocking|mind-blowing|one weird trick|what happens next)\b", re.I)
ALLCAPS_PAT = re.compile(r"^[A-Z\s\W]{20,}$")
EXCESS_PUNC_PAT = re.compile(r"[!?]{3,}")
TOKEN_PAT = re.compile(r"[a-z0-9]+")
def domain_of(url:str)->str:
    try:
        netloc = urllib.parse.urlparse(url).netloc.lower()
        return netloc[4:] if netloc.startswith("www.") else netloc
    except: return ""
def tokenize(t:str)->set: return set(TOKEN_PAT.findall((t or "").lower()))
def jaccard(a:set,b:set)->float:
    if not a or not b: return 0.0
    inter=len(a&b); uni=len(a|b)
    return inter/uni if uni else 0.0
def topic_similarity(topic,title,desc): return jaccard(tokenize(topic), tokenize((title or "")+" "+(desc or "")))
def recency_score(piso:str, now:datetime.datetime, horizon:int)->float:
    try:
        if piso.endswith("Z"): piso=piso.replace("Z","+00:00")
        dt=datetime.datetime.fromisoformat(piso)
    except: return 0.0
    age=(now-dt).total_seconds()/3600.0
    if age<0: return 1.0
    horizon=max(1,horizon)
    return max(0.0,1.0-min(age,horizon)/horizon)
def source_score(url:str)->float: return float(SCORES.get(domain_of(url),0.5))
def is_clickbaity(title:str)->bool:
    if not title: return True
    return bool(CLICKBAIT_PAT.search(title) or ALLCAPS_PAT.match(title) or EXCESS_PUNC_PAT.search(title))
def quality_gate(item:dict,cfg:dict)->tuple[bool,dict]:
    url=item.get("url",""); title=item.get("title",""); desc=item.get("description",""); topic=item.get("_topic","")
    now=datetime.datetime.utcnow().replace(tzinfo=datetime.timezone.utc)
    rec=recency_score(item.get("publishedAt",""), now, int(cfg.get("RECENCY_HOURS",72)))
    sscore=source_score(url)
    if sscore<float(cfg.get("MIN_SOURCE_SCORE",0.6)): return (False, {"reason":"low-source"})
    if len((title or "").strip())<30: return (False, {"reason":"short-title"})
    if is_clickbaity(title): return (False, {"reason":"clickbait"})
    sim=topic_similarity(topic,title,desc)
    return (True, {"recency":rec,"source":sscore,"similarity":sim})
