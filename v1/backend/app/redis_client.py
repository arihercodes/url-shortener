import redis
from .config import settings

redis_client = redis.Redis.from_url(settings.REDIS_URL, decode_responses=True)

def get_cached_original_url(short_code: str) -> str:
    return redis_client.get(f"url:{short_code}")

def set_cached_url(short_code: str, original_url: str, ttl: int = 3600):
    redis_client.setex(f"url:{short_code}", ttl, original_url)

def delete_cached_url(short_code: str):
    redis_client.delete(f"url:{short_code}")