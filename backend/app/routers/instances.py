from pathlib import Path
from typing import List, Optional

from fastapi import APIRouter, Depends, HTTPException, Query
from fastapi.responses import FileResponse, StreamingResponse
from sqlmodel import Session, select

from ..database import get_session
from ..models.instance import Instance, InstanceRead
from ..models.user import User
from ..core.dependencies import get_current_user

router = APIRouter(prefix="/instances", tags=["instances"])


@router.get("/", response_model=List[InstanceRead])
async def list_instances(
    series_id: Optional[int] = Query(default=None),
    skip: int = Query(default=0, ge=0),
    limit: int = Query(default=200, le=1000),
    session: Session = Depends(get_session),
    _: User = Depends(get_current_user),
):
    """List instances, optionally filtered by series_id."""
    query = select(Instance)
    if series_id is not None:
        query = query.where(Instance.series_id == series_id)
    query = query.order_by(Instance.instance_number).offset(skip).limit(limit)
    return session.exec(query).all()


@router.get("/{instance_id}", response_model=InstanceRead)
async def get_instance(
    instance_id: int,
    session: Session = Depends(get_session),
    _: User = Depends(get_current_user),
):
    instance = session.get(Instance, instance_id)
    if not instance:
        raise HTTPException(status_code=404, detail="Instance not found")
    return instance


@router.get("/{instance_id}/thumbnail")
async def get_thumbnail(
    instance_id: int,
    session: Session = Depends(get_session),
    _: User = Depends(get_current_user),
):
    """
    Serve the PNG thumbnail for a DICOM instance.
    Returns 404 if no thumbnail exists (e.g. SR or KO without pixel data).
    """
    instance = session.get(Instance, instance_id)
    if not instance:
        raise HTTPException(status_code=404, detail="Instance not found")

    if not instance.thumbnail_path:
        raise HTTPException(status_code=404, detail="No thumbnail available for this instance")

    thumbnail = Path(instance.thumbnail_path)
    if not thumbnail.exists():
        raise HTTPException(status_code=404, detail="Thumbnail file not found on server")

    return FileResponse(
        path=str(thumbnail),
        media_type="image/png",
        filename=thumbnail.name,
    )


@router.get("/{instance_id}/download")
async def download_instance(
    instance_id: int,
    session: Session = Depends(get_session),
    _: User = Depends(get_current_user),
):
    """
    Download the raw .dcm file for a single instance.
    The browser will prompt the user to save the file, which they can then
    open in their locally installed DICOM viewer.
    """
    instance = session.get(Instance, instance_id)
    if not instance:
        raise HTTPException(status_code=404, detail="Instance not found")

    dcm_file = Path(instance.file_path)
    if not dcm_file.exists():
        raise HTTPException(status_code=404, detail="DICOM file not found on server")

    return FileResponse(
        path=str(dcm_file),
        media_type="application/dicom",
        filename=dcm_file.name,
        headers={
            "Content-Disposition": f'attachment; filename="{dcm_file.name}"'
        },
    )
