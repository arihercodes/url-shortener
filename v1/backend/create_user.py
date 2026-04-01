from app.database import SessionLocal
from app.models import User
import hashlib

db = SessionLocal()

email = "admin@example.com"
plain_password = "admin123"   # dummy password

# Create a SHA256 hash of the password (for demonstration only)
hashed = hashlib.sha256(plain_password.encode()).hexdigest()

user = User(email=email, hashed_password=hashed)
db.add(user)
db.commit()
db.refresh(user)

print(f"User created with ID: {user.id}")
db.close()