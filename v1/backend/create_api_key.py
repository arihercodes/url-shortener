from app.database import SessionLocal
from app.models import ApiKey
import secrets

db = SessionLocal()
raw_key = secrets.token_urlsafe(32)
api_key = ApiKey(key=raw_key, name="my first key", rate_limit=100, user_id=1)
db.add(api_key)
db.commit()
print(f"API key: {raw_key}")
db.close()