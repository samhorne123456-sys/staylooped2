from fastapi import APIRouter, Depends, Response, Query
from sqlalchemy.orm import Session
from .db import SessionLocal
from .models import Delivery, Event
from starlette.responses import RedirectResponse

router = APIRouter(prefix="/t", tags=["tracking"])

def get_db():
    db = SessionLocal()
    try: yield db
    finally: db.close()

PIXEL = bytes.fromhex("89504E470D0A1A0A0000000D49484452000000010000000108060000001F15C4890000000A49444154789C63000100000500010D0A2DB40000000049454E44AE426082")

@router.get("/o")
def open_pixel(did:int=Query(...), db:Session=Depends(get_db)):
    d=db.query(Delivery).filter(Delivery.id==did).first()
    if d: db.add(Event(delivery_id=d.id, type="open", target_url="")); db.commit()
    return Response(content=PIXEL, media_type="image/png")

@router.get("/c")
def click_redirect(did:int=Query(...), url:str=Query(...), db:Session=Depends(get_db)):
    d=db.query(Delivery).filter(Delivery.id==did).first()
    if d: db.add(Event(delivery_id=d.id, type="click", target_url=url)); db.commit()
    return RedirectResponse(url=url)
