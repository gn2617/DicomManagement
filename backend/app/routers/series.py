from typing import List, Optional
from fastapi import APIRouter, Depends, HTTPException, Query
from sqlmodel import Session, select

from ..database import get_session
from ..models.series import Series, SeriesRead
from ..models.user import User
from ..core.dependencies import get_current_user

router = APIRouter(prefix="/series", tags=["series"])


@router.get("/", response_model=List[SeriesRead])
async def list_series(
    study_id: Optional[int] = Query(default=None),
    modality: Optional[str] = Query(default=None),
    skip: int = Query(default=0, ge=0),
    limit: int = Query(default=100, le=500),
    session: Session = Depends(get_session),
    _: User = Depends(get_current_user),
):
    """List series, optionally filtered by study or modality."""
    query = select(Series)
    if study_id is not None:
        query = query.where(Series.study_id == study_id)
    if modality:
        query = query.where(Series.modality.ilike(f"%{modality}%"))
    query = query.offset(skip).limit(limit)
    return session.exec(query).all()


@router.get("/{series_id}", response_model=SeriesRead)
async def get_series(
    series_id: int,
    session: Session = Depends(get_session),
    _: User = Depends(get_current_user),
):
    series = session.get(Series, series_id)
    if not series:
        raise HTTPException(status_code=404, detail="Series not found")
    return series
