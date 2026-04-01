from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from sqlalchemy import func, text
from datetime import datetime, timedelta
from .. import models, schemas
from ..dependencies import get_db, get_current_user

router = APIRouter(prefix="/analytics", tags=["analytics"])

@router.get("/{link_id}", response_model=schemas.ClickAnalytics)
def get_link_analytics(
    link_id: int,
    db: Session = Depends(get_db),
    current_user: models.User = Depends(get_current_user)
):
    # Check ownership
    link = db.query(models.Link).filter(models.Link.id == link_id, models.Link.user_id == current_user.id).first()
    if not link:
        raise HTTPException(status_code=404, detail="Link not found")

    # Total clicks
    total = db.query(func.count(models.Click.id)).filter(models.Click.link_id == link_id).scalar() or 0

    # Clicks over time – using raw SQL to ensure date grouping works
    sql = """
        SELECT DATE(timestamp) as date, COUNT(*) as count
        FROM clicks
        WHERE link_id = :link_id
        GROUP BY DATE(timestamp)
        ORDER BY date
    """
    result = db.execute(text(sql), {"link_id": link_id}).fetchall()
    clicks_over_time = [schemas.ClicksOverTime(date=str(row.date), count=row.count) for row in result]

    # Top countries
    top_countries = db.query(
        models.Click.country, func.count(models.Click.id)
    ).filter(models.Click.link_id == link_id).group_by(models.Click.country).order_by(func.count(models.Click.id).desc()).limit(5).all()
    top_countries_list = [schemas.TopCountry(country=c or "Unknown", clicks=cnt) for c, cnt in top_countries]

    # Top referrers
    top_referrers = db.query(
        models.Click.referrer, func.count(models.Click.id)
    ).filter(models.Click.link_id == link_id).group_by(models.Click.referrer).order_by(func.count(models.Click.id).desc()).limit(5).all()
    top_referrers_list = [schemas.TopReferrer(referrer=r or "Direct", clicks=cnt) for r, cnt in top_referrers]

    # Devices
    devices = db.query(
        models.Click.device, func.count(models.Click.id)
    ).filter(models.Click.link_id == link_id).group_by(models.Click.device).all()
    devices_dict = {d: cnt for d, cnt in devices}

    return schemas.ClickAnalytics(
        total_clicks=total,
        clicks_over_time=clicks_over_time,
        top_countries=top_countries_list,
        top_referrers=top_referrers_list,
        devices=devices_dict
    )