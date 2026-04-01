from pydantic import BaseModel, HttpUrl
from typing import Optional, List, Dict
from datetime import datetime

# --- new model for clicks over time ---
class ClicksOverTime(BaseModel):
    date: str          # e.g., "2026-04-01"
    count: int         # number of clicks on that day

class TopCountry(BaseModel):
    country: str
    clicks: int

class TopReferrer(BaseModel):
    referrer: str
    clicks: int

class LinkCreate(BaseModel):
    original_url: HttpUrl
    custom_slug: Optional[str] = None
    expires_at: Optional[datetime] = None
    max_clicks: Optional[int] = None
    password: Optional[str] = None
    ab_test_variants: Optional[List[Dict[str, str]]] = None

class LinkResponse(BaseModel):
    id: int
    short_code: str
    short_url: str
    original_url: str
    custom_slug: Optional[str]
    expires_at: Optional[datetime]
    max_clicks: Optional[int]
    is_active: bool
    created_at: datetime
    clicks_count: int

    class Config:
        from_attributes = True

class ClickAnalytics(BaseModel):
    total_clicks: int
    clicks_over_time: List[ClicksOverTime]       # list of {date, count}
    top_countries: List[TopCountry]
    top_referrers: List[TopReferrer]
    devices: Dict[str, int]

class ApiKeyCreate(BaseModel):
    name: str
    rate_limit: Optional[int] = 100

class ApiKeyResponse(BaseModel):
    id: int
    key: str
    name: str
    rate_limit: int
    created_at: datetime