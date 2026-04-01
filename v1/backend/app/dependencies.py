from fastapi import Depends, HTTPException, Header
from sqlalchemy.orm import Session
from .database import SessionLocal
from .models import ApiKey
from .redis_client import redis_client

def get_db():
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()

def get_current_user(api_key: str = Header(..., alias="X-API-Key"), db: Session = Depends(get_db)):
    key_obj = db.query(ApiKey).filter(ApiKey.key == api_key).first()
    if not key_obj:
        raise HTTPException(status_code=401, detail="Invalid API key")
    # Rate limit check
    rate_key = f"rate:{api_key}"
    current = redis_client.incr(rate_key)
    if current == 1:
        redis_client.expire(rate_key, 60)
    limit = key_obj.rate_limit
    if current > limit:
        raise HTTPException(status_code=429, detail="Rate limit exceeded")
    return key_obj.owner