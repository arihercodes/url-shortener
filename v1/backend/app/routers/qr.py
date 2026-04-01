from fastapi import APIRouter, Depends, HTTPException, Response
from sqlalchemy.orm import Session
from .. import models
from ..dependencies import get_db
import qrcode
from io import BytesIO
from ..config import settings

router = APIRouter(prefix="/qr", tags=["qr"])

@router.get("/{short_code}")
def generate_qr_code(short_code: str, db: Session = Depends(get_db)):
    link = db.query(models.Link).filter(
        (models.Link.short_code == short_code) | (models.Link.custom_slug == short_code)
    ).first()
    if not link:
        raise HTTPException(status_code=404, detail="Link not found")
    url = f"{settings.BASE_URL}/{short_code}"
    img = qrcode.make(url)
    buf = BytesIO()
    img.save(buf, format="PNG")
    buf.seek(0)
    return Response(content=buf.getvalue(), media_type="image/png")