from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from .. import models, schemas
from ..dependencies import get_db, get_current_user
import secrets

router = APIRouter(prefix="/auth", tags=["auth"])

@router.post("/api-keys", response_model=schemas.ApiKeyResponse)
def create_api_key(
    key_data: schemas.ApiKeyCreate,
    db: Session = Depends(get_db),
    current_user: models.User = Depends(get_current_user)
):
    raw_key = secrets.token_urlsafe(32)
    api_key = models.ApiKey(
        key=raw_key,
        name=key_data.name,
        rate_limit=key_data.rate_limit,
        user_id=current_user.id
    )
    db.add(api_key)
    db.commit()
    db.refresh(api_key)
    return api_key

@router.get("/api-keys", response_model=list[schemas.ApiKeyResponse])
def list_api_keys(
    db: Session = Depends(get_db),
    current_user: models.User = Depends(get_current_user)
):
    return db.query(models.ApiKey).filter(models.ApiKey.user_id == current_user.id).all()

@router.delete("/api-keys/{key_id}")
def revoke_api_key(
    key_id: int,
    db: Session = Depends(get_db),
    current_user: models.User = Depends(get_current_user)
):
    api_key = db.query(models.ApiKey).filter(
        models.ApiKey.id == key_id,
        models.ApiKey.user_id == current_user.id
    ).first()
    if not api_key:
        raise HTTPException(status_code=404, detail="API key not found")
    db.delete(api_key)
    db.commit()
    return {"message": "API key revoked"}