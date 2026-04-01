from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from typing import List
import hashlib
from .. import models, schemas
from ..dependencies import get_db, get_current_user
from ..utils.short_code import encode_id
from ..config import settings

router = APIRouter(prefix="/links", tags=["links"])

# --------------------------------------------------------------
# POST /links   - create a new short link
# --------------------------------------------------------------
@router.post("", response_model=schemas.LinkResponse)
def create_link(
    link_data: schemas.LinkCreate,
    db: Session = Depends(get_db),
    current_user: models.User = Depends(get_current_user)
):
    # If custom slug provided, check it's not already used
    if link_data.custom_slug:
        existing = db.query(models.Link).filter(models.Link.short_code == link_data.custom_slug).first()
        if existing:
            raise HTTPException(status_code=400, detail="Custom slug already taken")
        short_code = link_data.custom_slug
    else:
        short_code = None  # will generate after insert

    link = models.Link(
        original_url=str(link_data.original_url),
        custom_slug=link_data.custom_slug,  # store for reference (optional)
        user_id=current_user.id,
        expires_at=link_data.expires_at,
        max_clicks=link_data.max_clicks,
        is_active=True
    )
    if link_data.password:
        link.password_hash = hashlib.sha256(link_data.password.encode()).hexdigest()

    db.add(link)
    db.commit()
    db.refresh(link)

    # Set short_code: use custom slug if given, else encode ID
    if short_code is None:
        link.short_code = encode_id(link.id)
    else:
        link.short_code = short_code
    db.commit()

    # AB test variants (if any)
    if link_data.ab_test_variants:
        for variant in link_data.ab_test_variants:
            ab = models.ABTestVariant(
                link_id=link.id,
                name=variant["name"],
                destination=variant["destination"],
                weight=variant.get("weight", 50)
            )
            db.add(ab)
        db.commit()

    clicks_count = db.query(models.Click).filter(models.Click.link_id == link.id).count()

    return schemas.LinkResponse(
        id=link.id,
        short_code=link.short_code,
        short_url=f"{settings.BASE_URL}/{link.short_code}",
        original_url=link.original_url,
        custom_slug=link.custom_slug,
        expires_at=link.expires_at,
        max_clicks=link.max_clicks,
        is_active=link.is_active,
        created_at=link.created_at,
        clicks_count=clicks_count
    )

# --------------------------------------------------------------
# GET /links   - list all links for the current user
# --------------------------------------------------------------
@router.get("", response_model=List[schemas.LinkResponse])
def get_user_links(
    db: Session = Depends(get_db),
    current_user: models.User = Depends(get_current_user)
):
    links = db.query(models.Link).filter(models.Link.user_id == current_user.id).all()
    result = []
    for link in links:
        clicks_count = db.query(models.Click).filter(models.Click.link_id == link.id).count()
        result.append(schemas.LinkResponse(
            id=link.id,
            short_code=link.short_code,
            short_url=f"{settings.BASE_URL}/{link.short_code}",
            original_url=link.original_url,
            custom_slug=link.custom_slug,
            expires_at=link.expires_at,
            max_clicks=link.max_clicks,
            is_active=link.is_active,
            created_at=link.created_at,
            clicks_count=clicks_count
        ))
    return result