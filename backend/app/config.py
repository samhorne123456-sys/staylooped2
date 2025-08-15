import os
class Settings:
    APP_ENV = os.getenv("APP_ENV","cloud")
    TZ = os.getenv("TZ","Europe/Oslo")
    PUBLIC_BASE_URL = os.getenv("PUBLIC_BASE_URL", "http://localhost:8000")
settings = Settings()
