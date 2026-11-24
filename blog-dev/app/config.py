import os

from pydantic import BaseModel


class Settings(BaseModel):
    app_name: str = "InkStack Dev Blog"
    cms_url: str = os.getenv("CMS_URL", "http://127.0.0.1:8080").rstrip("/")
    generator_url: str = os.getenv("GENERATOR_URL", "http://127.0.0.1:8001").rstrip("/")
    metrics_url: str = os.getenv("METRICS_URL", "http://127.0.0.1:8000").rstrip("/")
    http_timeout_sec: float = 10.0


settings = Settings()
