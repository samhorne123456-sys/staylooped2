from fastapi import APIRouter, Depends, HTTPException, Header
from sqlalchemy.orm import Session
from .db import SessionLocal
from .models import Subscriber, SubscriberTopic, Delivery, DeliveryItem, Event, Suppression
from sqlalchemy import func
import os, datetime

router = APIRouter(prefix="/admin", tags=["admin"])

def get_db():
    db = SessionLocal()
    try: yield db
    finally: db.close()

def require_admin(authorization: str | None = Header(None)):
    token = os.getenv("ADMIN_TOKEN","")
    if not token: raise HTTPException(status_code=500, detail="Admin token not set")
    if not authorization: raise HTTPException(status_code=401, detail="Missing Authorization")
    parts = authorization.split()
    if len(parts)!=2 or parts[0].lower()!="bearer" or parts[1]!=token: raise HTTPException(status_code=403, detail="Invalid token")
    return True

@router.get("/metrics")
def metrics(db:Session=Depends(get_db), ok:bool=Depends(require_admin)):
    total=db.query(func.count(Subscriber.id)).scalar() or 0
    confirmed=db.query(func.count(Subscriber.id)).filter(Subscriber.confirmed==1).scalar() or 0
    last7=datetime.datetime.utcnow()-datetime.timedelta(days=7)
    deliveries=db.query(func.count(Delivery.id)).filter(Delivery.sent_at>=last7.isoformat()).scalar() or 0
    opens=db.query(func.count(Event.id)).filter(Event.type=="open", Event.created_at>=last7).scalar() or 0
    clicks=db.query(func.count(Event.id)).filter(Event.type=="click", Event.created_at>=last7).scalar() or 0
    top_topics=db.query(SubscriberTopic.topic_name, func.count(SubscriberTopic.id).label("cnt")).group_by(SubscriberTopic.topic_name).order_by(func.count(SubscriberTopic.id).desc()).limit(10).all()
    top_topics=[{"topic":t,"count":c} for (t,c) in top_topics]
    rows=db.query(Delivery.sent_at).all(); daily={}
    for (sent_at,) in rows:
        if not sent_at: continue
        day=sent_at[:10]; daily[day]=daily.get(day,0)+1
    last7days=[{"date":(datetime.datetime.utcnow()-datetime.timedelta(days=6-i)).date().isoformat(),"deliveries":daily.get((datetime.datetime.utcnow()-datetime.timedelta(days=6-i)).date().isoformat(),0)} for i in range(7)]
    return {"total_subscribers":total,"confirmed_subscribers":confirmed,"deliveries_last7":deliveries,"opens_last7":opens,"clicks_last7":clicks,"top_topics":top_topics,"daily_deliveries":last7days}

@router.get("/subscribers")
def subscribers(db:Session=Depends(get_db), ok:bool=Depends(require_admin)):
    subs=db.query(Subscriber).order_by(Subscriber.created_at.desc()).limit(500).all()
    out=[]
    for s in subs:
        topics=[t.topic_name for t in db.query(SubscriberTopic).filter(SubscriberTopic.subscriber_id==s.id).all()]
        out.append({"email":s.email,"confirmed":s.confirmed,"topics":topics,"last_sent_at":s.last_sent_at})
    return out

@router.get("/suppressions")
def suppressions(db:Session=Depends(get_db), ok:bool=Depends(require_admin)):
    rows=db.query(Suppression).all()
    return [{"email":r.email,"provider":r.provider,"reason":r.reason,"event_time":r.event_time} for r in rows]

@router.delete("/suppressions")
def unsuppress(email:str, db:Session=Depends(get_db), ok:bool=Depends(require_admin)):
    row=db.query(Suppression).filter(Suppression.email==email.strip().lower()).first()
    if not row: raise HTTPException(status_code=404, detail="Not found")
    db.delete(row); db.commit(); return {"ok":True}
