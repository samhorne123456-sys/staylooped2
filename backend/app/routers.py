from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy.orm import Session
from .db import SessionLocal
from .models import Subscriber, SubscriberTopic, Topic, Article, Delivery, DeliveryItem, Suppression
from .utils import make_token
from .ingestor import ingest_topic
from .emailer import send_email
from .email_template import render_digest_html
import datetime, os

router = APIRouter()

def get_db():
    db = SessionLocal()
    try: yield db
    finally: db.close()

@router.get("/health")
def health(): return {"status":"ok"}

@router.post("/subscribe")
def subscribe(email:str, topics:str, db:Session=Depends(get_db)):
    email=email.strip().lower()
    tlist=[t.strip() for t in topics.split(",") if t.strip()]
    if not email or not tlist: raise HTTPException(status_code=400, detail="Email and topics are required")
    sub=db.query(Subscriber).filter(Subscriber.email==email).first()
    if not sub:
        sub=Subscriber(email=email, token=make_token(), confirmed=0); db.add(sub); db.commit(); db.refresh(sub)
    db.query(SubscriberTopic).filter(SubscriberTopic.subscriber_id==sub.id).delete()
    for name in tlist[:10]:
        db.add(SubscriberTopic(subscriber_id=sub.id, topic_name=name))
        t=db.query(Topic).filter(Topic.name.ilike(name)).first()
        if not t: t=Topic(name=name); db.add(t); db.commit(); db.refresh(t)
        ingest_topic(db, t, max_items=20)
    db.commit()
    base=os.getenv("PUBLIC_BASE_URL","http://localhost:8000")
    confirm_url=f"{base}/confirm?token={sub.token}"
    html=f"""<p>Please confirm your subscription to daily updates on: <b>{', '.join(tlist)}</b></p>
<p><a href="{confirm_url}">Confirm subscription</a></p>"""
    ok=send_email(email, "Confirm your subscription", html)
    return {"ok": ok}

@router.get("/confirm")
def confirm(token:str, db:Session=Depends(get_db)):
    sub=db.query(Subscriber).filter(Subscriber.token==token).first()
    if not sub: raise HTTPException(status_code=404, detail="Invalid token")
    sub.confirmed=1; db.commit()
    return {"ok":True,"message":"Subscription confirmed. You'll get your first digest at the next scheduled time."}

@router.get("/unsubscribe")
def unsubscribe(token:str, db:Session=Depends(get_db)):
    sub=db.query(Subscriber).filter(Subscriber.token==token).first()
    if not sub: raise HTTPException(status_code=404, detail="Invalid token")
    db.delete(sub); db.commit()
    return {"ok":True,"message":"You've been unsubscribed."}

def _collect_digest(db:Session, sub:Subscriber)->dict[str,list[dict]]:
    topics=[st.topic_name for st in db.query(SubscriberTopic).filter(SubscriberTopic.subscriber_id==sub.id).all()]
    items_by_topic={}
    for name in topics:
        t=db.query(Topic).filter(Topic.name.ilike(name)).first()
        if not t: continue
        rows=db.query(Article).filter(Article.topic_id==t.id).order_by(Article.published_at.desc()).limit(5).all()
        items=[{"title":a.title, "summary":a.summary, "url":a.url, "source":a.source, "published_at":a.published_at} for a in rows]
        items_by_topic[name]=items
    return items_by_topic

def send_daily_digests(db:Session):
    subs=db.query(Subscriber).filter(Subscriber.confirmed==1).all()
    suppressed=set(x.email for x in db.query(Suppression).all())
    brand=os.getenv("EMAIL_BRAND","StayLooped")
    base=os.getenv("PUBLIC_BASE_URL","http://localhost:8000")
    for s in subs:
        if s.email in suppressed: continue
        topics=[st.topic_name for st in db.query(SubscriberTopic).filter(SubscriberTopic.subscriber_id==s.id).all()]
        if not topics: continue
        items_by_topic=_collect_digest(db, s)
        delivery=Delivery(subscriber_id=s.id, sent_at=datetime.datetime.utcnow().isoformat(), topics_csv=",".join(topics))
        db.add(delivery); db.commit(); db.refresh(delivery)
        click_map={}
        for tname, items in items_by_topic.items():
            for it in items:
                db.add(DeliveryItem(delivery_id=delivery.id, topic=tname, title=it.get("title","")[:500], url=it.get("url","")[:1000]))
                click_map[it.get("url","")] = f"{base}/t/c?did={delivery.id}&url="+it.get("url","")
        db.commit()
        pixel=f"{base}/t/o?did={delivery.id}"
        html=render_digest_html(brand, s.email, topics, items_by_topic, f"{base}/unsubscribe?token={s.token}", pixel, click_map)
        ok=send_email(s.email, f"{brand}: Your Daily Update", html)
        if ok: s.last_sent_at=delivery.sent_at
    db.commit()
