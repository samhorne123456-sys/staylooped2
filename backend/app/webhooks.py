from fastapi import APIRouter, Request, HTTPException
from sqlalchemy.orm import Session
from .db import SessionLocal
from .models import Suppression
import json, datetime

router = APIRouter(prefix="/webhooks", tags=["webhooks"])

def get_db():
    db = SessionLocal()
    try: yield db
    finally: db.close()

@router.post("/sendgrid")
async def sendgrid_events(request: Request):
    try:
        events = await request.json()
        if not isinstance(events, list): raise ValueError("Expected a JSON array")
    except Exception as e:
        raise HTTPException(status_code=400, detail=f"Invalid payload: {e}")
    db = SessionLocal(); suppressed=0
    try:
        for ev in events:
            event_type=(ev.get("event") or "").lower()
            email=(ev.get("email") or "").strip().lower()
            ts=ev.get("timestamp"); ts_iso = datetime.datetime.utcfromtimestamp(ts).isoformat() if isinstance(ts,(int,float)) else (ts or "")
            if event_type in ("bounce","dropped","spamreport","unsubscribe") and email:
                row=db.query(Suppression).filter(Suppression.email==email).first()
                detail=json.dumps(ev)[:1000]
                if not row: db.add(Suppression(email=email, provider="sendgrid", reason=event_type, detail=detail, event_time=ts_iso))
                else: row.reason=event_type; row.detail=detail; row.event_time=ts_iso
                suppressed+=1
        db.commit()
    finally: db.close()
    return {"ok":True,"suppressed":suppressed}
