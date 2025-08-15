from apscheduler.schedulers.background import BackgroundScheduler
from apscheduler.triggers.cron import CronTrigger
from .db import SessionLocal
from .models import Topic
from .ingestor import ingest_topic
from .routers import send_daily_digests
from .config import settings
import pytz, os

scheduler = BackgroundScheduler()

def job_digest():
    db = SessionLocal()
    try: send_daily_digests(db)
    finally: db.close()

def job_refresh_topics():
    db = SessionLocal()
    try:
        topics = db.query(Topic).all()
        for t in topics: ingest_topic(db, t, max_items=20)
    finally: db.close()

def start_scheduler():
    tz = pytz.timezone(settings.TZ or "Europe/Oslo")
    hour = int(os.getenv("DIGEST_HOUR_LOCAL","8"))
    scheduler.add_job(job_digest, CronTrigger(hour=hour, minute=0, timezone=tz), id="digest")
    scheduler.add_job(job_refresh_topics, CronTrigger(minute="*/30", timezone=tz), id="refresh")
    scheduler.start()
