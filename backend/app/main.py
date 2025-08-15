from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from .db import Base, engine
from .routers import router
from .admin import router as admin_router
from .tracking import router as tracking_router
from .webhooks import router as webhooks_router
from .scheduler import start_scheduler

app = FastAPI(title="StayLooped Email Backend", version="0.2.0")

app.add_middleware(CORSMiddleware, allow_origins=["*"], allow_credentials=True, allow_methods=["*"], allow_headers=["*"])

Base.metadata.create_all(bind=engine)

app.include_router(router)
app.include_router(admin_router)
app.include_router(tracking_router)
app.include_router(webhooks_router)

@app.on_event("startup")
def _startup(): start_scheduler()
