from fastapi import APIRouter, Depends, HTTPException, Request, Response
from sqlalchemy.orm import Session
from datetime import datetime
import random
from ..database import get_db
from ..models import Link, Click, ABTestVariant
from ..redis_client import get_cached_original_url, set_cached_url
from ..tasks import record_click

router = APIRouter(tags=["redirect"])

@router.get("/{code}")
def redirect_to_original(code: str, request: Request, db: Session = Depends(get_db)):
    # Check cache
    cached_url = get_cached_original_url(code)
    if cached_url:
        # We need link ID for analytics; fetch from DB quickly
        link = db.query(Link).filter(
            (Link.short_code == code) | (Link.custom_slug == code)
        ).first()
        if link:
            # Fire async click recording
            record_click.delay(
                link.id,
                request.client.host,
                request.headers.get("referer"),
                request.headers.get("user-agent")
            )
            return Response(status_code=302, headers={"Location": cached_url})

    # Not in cache – retrieve from DB
    link = db.query(Link).filter(
        (Link.short_code == code) | (Link.custom_slug == code)
    ).first()
    if not link:
        raise HTTPException(status_code=404, detail="Link not found")

    # Check expiry
    if link.expires_at and link.expires_at < datetime.utcnow():
        raise HTTPException(status_code=410, detail="Link expired")

    # Check max clicks
    if link.max_clicks:
        click_count = db.query(Click).filter(Click.link_id == link.id).count()
        if click_count >= link.max_clicks:
            raise HTTPException(status_code=410, detail="Max clicks reached")

    # Password protection
    if link.password_hash:
        # For now, just block. Later you can redirect to a password form.
        raise HTTPException(status_code=403, detail="Password required")

    # AB test selection
    variant = None
    if link.ab_test_variants:
        total_weight = sum(v.weight for v in link.ab_test_variants)
        r = random.randint(1, total_weight)
        cumulative = 0
        for v in link.ab_test_variants:
            cumulative += v.weight
            if r <= cumulative:
                variant = v
                break
    destination = variant.destination if variant else link.original_url

    # Record click asynchronously
    record_click.delay(
        link.id,
        request.client.host,
        request.headers.get("referer"),
        request.headers.get("user-agent"),
        variant.id if variant else None,
        dict(request.query_params)   # capture UTM parameters
    )

    # Cache the destination
    set_cached_url(code, destination)

    return Response(status_code=302, headers={"Location": destination})