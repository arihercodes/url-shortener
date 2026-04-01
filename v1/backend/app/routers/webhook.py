from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from .. import models
from ..dependencies import get_db, get_current_user

router = APIRouter(prefix="/webhooks", tags=["webhooks"])

@router.post("/{link_id}")
def create_webhook(link_id: int, webhook_url: str, db: Session = Depends(get_db), current_user: models.User = Depends(get_current_user)):
    link = db.query(models.Link).filter(models.Link.id == link_id, models.Link.user_id == current_user.id).first()
    if not link:
        raise HTTPException(status_code=404, detail="Link not found")
    webhook = models.Webhook(link_id=link_id, url=webhook_url)
    db.add(webhook)
    db.commit()
    return {"message": "Webhook created"}