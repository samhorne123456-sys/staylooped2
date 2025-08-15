import os
from sqlalchemy.orm import Session
from .models import Topic, Article
from .sources import fetch_newsapi
from .quality import quality_gate
from .summarizer import summarize_two_bullets

def cluster_dedupe(items:list[dict])->list[dict]:
    clusters=[]
    def tok(t): return set((t or "").lower().split())
    for it in items:
        placed=False
        tks=tok(it.get("title",""))
        for cl in clusters:
            rep=cl[0]
            sim=len(tks & tok(rep.get("title",""))) / max(1, len(tks | tok(rep.get("title",""))))
            if sim>=0.75: cl.append(it); placed=True; break
        if not placed: clusters.append([it])
    def pick(cl):
        def keyfn(x): return x.get("publishedAt",""), len(x.get("description","") or "")
        return sorted(cl, key=keyfn, reverse=True)[0]
    return [pick(cl) for cl in clusters]

def rank(items:list[dict])->list[dict]:
    RW=float(os.getenv("RANK_RECENCY_WEIGHT",0.40)); SW=float(os.getenv("RANK_SOURCE_WEIGHT",0.30)); TW=float(os.getenv("RANK_SIMILARITY_WEIGHT",0.20)); NW=float(os.getenv("RANK_NOVELTY_WEIGHT",0.10))
    ranked=[]
    def tok(t): return set((t or "").lower().split())
    for it in items:
        comps=it.get("_scores", {}); base=RW*comps.get("recency",0)+SW*comps.get("source",0)+TW*comps.get("similarity",0)
        novelty=1.0
        if ranked:
            tks=tok(it.get("title","")); maxsim=max((len(tks & tok(prev.get("title",""))) / max(1, len(tks | tok(prev.get("title","")))) for prev in ranked), default=0.0)
            novelty=1.0 - maxsim
        it["_final_score"]=base+NW*novelty; ranked.append(it)
    ranked.sort(key=lambda x: x.get("_final_score",0), reverse=True)
    return ranked

def ingest_topic(db:Session, topic_row:Topic, max_items:int=20)->int:
    raw=fetch_newsapi(topic_row.name, max_items=max_items*2)
    cfg={"MIN_SOURCE_SCORE":os.getenv("MIN_SOURCE_SCORE","0.6"),"RECENCY_HOURS":int(os.getenv("RECENCY_HOURS","72"))}
    passed=[]
    for a in raw:
        a["_topic"]=topic_row.name
        ok,scores=quality_gate(a,cfg)
        if ok: a["_scores"]=scores; passed.append(a)
    unique=cluster_dedupe(passed)
    ranked=rank(unique)[:max_items]
    count=0
    for a in ranked:
        url=a.get("url") or ""
        if not url: continue
        exists=db.query(Article).filter(Article.topic_id==topic_row.id, Article.url==url).first()
        if exists: continue
        title=a.get("title") or ""; desc=a.get("description") or ""; content=a.get("content") or ""
        summary=summarize_two_bullets(title, desc, content)
        rec=Article(topic_id=topic_row.id, title=title[:500], description=desc[:5000], summary=summary[:5000], url=url[:1000], source=(a.get("source") or "")[:200], published_at=(a.get("publishedAt") or "")[:50])
        db.add(rec); count+=1
    db.commit(); return count
