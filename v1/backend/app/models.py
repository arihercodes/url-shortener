from sqlalchemy import Column, Integer, String, DateTime, Boolean, ForeignKey, JSON
from sqlalchemy.sql import func
from sqlalchemy.orm import relationship
from .database import Base

class User(Base):
    __tablename__ = "users"
    id = Column(Integer, primary_key=True, index=True)
    email = Column(String(255), unique=True, index=True)          # added length
    hashed_password = Column(String(255))                         # added length
    is_active = Column(Boolean, default=True)
    created_at = Column(DateTime, server_default=func.now())
    links = relationship("Link", back_populates="owner")
    api_keys = relationship("ApiKey", back_populates="owner")

class ApiKey(Base):
    __tablename__ = "api_keys"
    id = Column(Integer, primary_key=True, index=True)
    key = Column(String(255), unique=True, index=True)            # added length
    name = Column(String(100))                                    # added length
    rate_limit = Column(Integer, default=100)
    user_id = Column(Integer, ForeignKey("users.id"))
    created_at = Column(DateTime, server_default=func.now())
    owner = relationship("User", back_populates="api_keys")

class Link(Base):
    __tablename__ = "links"
    id = Column(Integer, primary_key=True, index=True)
    short_code = Column(String(32), unique=True, index=True)      # added length
    original_url = Column(String(2048))                           # added length
    custom_slug = Column(String(255), unique=True, nullable=True) # added length
    user_id = Column(Integer, ForeignKey("users.id"), nullable=True)
    expires_at = Column(DateTime, nullable=True)
    max_clicks = Column(Integer, nullable=True)
    password_hash = Column(String(255), nullable=True)            # added length
    is_active = Column(Boolean, default=True)
    created_at = Column(DateTime, server_default=func.now())
    updated_at = Column(DateTime, onupdate=func.now())
    owner = relationship("User", back_populates="links")
    clicks = relationship("Click", back_populates="link")
    ab_test_variants = relationship("ABTestVariant", back_populates="link")
    webhooks = relationship("Webhook", back_populates="link")
    link_in_bio = relationship("LinkInBio", uselist=False, back_populates="link")

class Click(Base):
    __tablename__ = "clicks"
    id = Column(Integer, primary_key=True, index=True)
    link_id = Column(Integer, ForeignKey("links.id"))
    timestamp = Column(DateTime, server_default=func.now())
    ip = Column(String(45))                                       # added length (max IPv6)
    country = Column(String(100))                                # added length (ISO 2-letter)
    referrer = Column(String(2048))                               # added length
    device = Column(String(20))                                   # added length
    utm_params = Column(JSON, nullable=True)
    ab_variant_id = Column(Integer, ForeignKey("ab_test_variants.id"), nullable=True)
    link = relationship("Link", back_populates="clicks")
    ab_variant = relationship("ABTestVariant")

class ABTestVariant(Base):
    __tablename__ = "ab_test_variants"
    id = Column(Integer, primary_key=True, index=True)
    link_id = Column(Integer, ForeignKey("links.id"))
    name = Column(String(50))                                     # added length
    destination = Column(String(2048))                            # added length
    weight = Column(Integer, default=50)
    created_at = Column(DateTime, server_default=func.now())
    link = relationship("Link", back_populates="ab_test_variants")
    clicks = relationship("Click", back_populates="ab_variant")

class Webhook(Base):
    __tablename__ = "webhooks"
    id = Column(Integer, primary_key=True, index=True)
    link_id = Column(Integer, ForeignKey("links.id"))
    url = Column(String(2048))                                    # added length
    is_active = Column(Boolean, default=True)
    created_at = Column(DateTime, server_default=func.now())
    link = relationship("Link", back_populates="webhooks")

class LinkInBio(Base):
    __tablename__ = "link_in_bio"
    id = Column(Integer, primary_key=True, index=True)
    link_id = Column(Integer, ForeignKey("links.id"), unique=True)
    title = Column(String(255), default="My Links")               # added length
    description = Column(String(500))                             # added length
    theme = Column(String(50), default="dark")                    # added length
    background_color = Column(String(20), default="#000000")      # added length
    links = Column(JSON)                                          # JSON column
    created_at = Column(DateTime, server_default=func.now())
    link = relationship("Link", back_populates="link_in_bio")