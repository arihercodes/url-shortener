from celery import Celery
from .config import settings
from .database import SessionLocal
from .models import Click, Link
from .utils.geolocation import get_country_from_ip
from .utils.device_parser import parse_device
import requests

celery_app = Celery(
    "url_shortener",
    broker=settings.CELERY_BROKER_URL,
    backend=settings.CELERY_RESULT_BACKEND
)

@celery_app.task
def record_click(link_id: int, ip: str, referrer: str, user_agent: str, ab_variant_id: int = None, utm_params: dict = None):
    db = SessionLocal()
    try:
        country = get_country_from_ip(ip)
        device = parse_device(user_agent)
        click = Click(
            link_id=link_id,
            ip=ip,
            country=country,
            referrer=referrer,
            device=device,
            ab_variant_id=ab_variant_id,
            utm_params=utm_params
        )
        db.add(click)
        db.commit()
        # Trigger webhooks
        link = db.query(Link).filter(Link.id == link_id).first()
        if link and link.webhooks:
            for webhook in link.webhooks:
                if webhook.is_active:
                    fire_webhook.delay(webhook.url, click.id)
    finally:
        db.close()

@celery_app.task
def fire_webhook(url: str, click_id: int):
    data = {"click_id": click_id}
    try:
        requests.post(url, json=data, timeout=5)
    except Exception:
        pass