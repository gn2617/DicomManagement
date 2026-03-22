import io
import zipfile
from datetime import date
from pathlib import Path
from typing import List, Optional

from fastapi import APIRouter, Depends, HTTPException, Query, status
from fastapi.responses import StreamingResponse
from sqlmodel import Session, select
from sqlalchemy.orm import selectinload

from ..database import get_session
from ..models.study import Study, StudyRead, StudyUpdate
from ..models.series import Series
from ..models.instance import Instance
from ..models.patient import Patient
from ..models.user import User
from ..core.dependencies import get_current_user, require_editor, require_soft_delete, require_admin

router = APIRouter(prefix="/studies", tags=["studies"])


@router.get("/", response_model=List[StudyRead])
async def list_studies(
    patient_id: Optional[int] = Query(default=None),
    modality: Optional[str] = Query(default=None),
    date_from: Optional[date] = Query(default=None),
    date_to: Optional[date] = Query(default=None),
    description: Optional[str] = Query(default=None),
    skip: int = Query(default=0, ge=0),
    limit: int = Query(default=50, le=200),
    session: Session = Depends(get_session),
    _: User = Depends(get_current_user),
):
    """List studies with optional filters. Excludes soft-deleted studies."""
    query = select(Study).where(Study.is_deleted == False).options(selectinload(Study.patient))

    if patient_id is not None:
        query = query.where(Study.patient_id == patient_id)
    if date_from:
        query = query.where(Study.study_date >= date_from)
    if date_to:
        query = query.where(Study.study_date <= date_to)
    if description:
        query = query.where(Study.study_description.ilike(f"%{description}%"))
    if modality:
        # Filter by modality requires a join to Series
        query = (
            query
            .join(Series, Series.study_id == Study.id)
            .where(Series.modality.ilike(f"%{modality}%"))
            .distinct()
        )

    query = query.order_by(Study.study_date.desc()).offset(skip).limit(limit)
    return session.exec(query).all()


@router.get("/{study_id}", response_model=StudyRead)
async def get_study(
    study_id: int,
    session: Session = Depends(get_session),
    _: User = Depends(get_current_user),
):
    # Eagerly load patient relationship
    query = select(Study).where(Study.id == study_id).options(selectinload(Study.patient))
    study = session.exec(query).first()
    if not study or study.is_deleted:
        raise HTTPException(status_code=404, detail="Study not found")
    return study


@router.put("/{study_id}", response_model=StudyRead)
async def update_study(
    study_id: int,
    study_in: StudyUpdate,
    session: Session = Depends(get_session),
    _: User = Depends(require_editor),
):
    """Edit study metadata. admin + radiologist only."""
    study = session.get(Study, study_id)
    if not study or study.is_deleted:
        raise HTTPException(status_code=404, detail="Study not found")

    if study_in.study_description is not None:
        study.study_description = study_in.study_description
    if study_in.accession_number is not None:
        study.accession_number = study_in.accession_number
    if study_in.referring_physician is not None:
        study.referring_physician = study_in.referring_physician

    session.add(study)
    session.commit()
    session.refresh(study)
    return study


@router.delete("/{study_id}", status_code=status.HTTP_204_NO_CONTENT)
async def soft_delete_study(
    study_id: int,
    session: Session = Depends(get_session),
    _: User = Depends(require_soft_delete),
):
    """Soft-delete a study (sets is_deleted=True). admin + radiologist only."""
    study = session.get(Study, study_id)
    if not study:
        raise HTTPException(status_code=404, detail="Study not found")
    study.is_deleted = True
    session.add(study)
    session.commit()


@router.delete("/{study_id}/hard", status_code=status.HTTP_204_NO_CONTENT)
async def hard_delete_study(
    study_id: int,
    session: Session = Depends(get_session),
    _: User = Depends(require_admin),
):
    """
    Permanently delete a study and all its files from disk. admin only.
    Cascades: deletes all Series → Instances and their .dcm + thumbnail files.
    """
    study = session.get(Study, study_id)
    if not study:
        raise HTTPException(status_code=404, detail="Study not found")

    series_list = session.exec(select(Series).where(Series.study_id == study_id)).all()
    for series in series_list:
        instances = session.exec(select(Instance).where(Instance.series_id == series.id)).all()
        for instance in instances:
            # Delete .dcm file
            try:
                dcm = Path(instance.file_path)
                if dcm.exists():
                    dcm.unlink()
            except Exception:
                pass
            # Delete thumbnail
            try:
                if instance.thumbnail_path:
                    t = Path(instance.thumbnail_path)
                    if t.exists():
                        t.unlink()
            except Exception:
                pass
            session.delete(instance)
        session.delete(series)

    session.delete(study)
    session.commit()


@router.get("/{study_id}/download")
async def download_study(
    study_id: int,
    session: Session = Depends(get_session),
    _: User = Depends(get_current_user),
):
    """
    Stream all .dcm files in a study as a ZIP archive.
    Clicking this in the frontend downloads the ZIP; users open it in their
    locally installed DICOM viewer.
    """
    study = session.get(Study, study_id)
    if not study or study.is_deleted:
        raise HTTPException(status_code=404, detail="Study not found")

    # Collect all instance file paths for this study
    series_list = session.exec(select(Series).where(Series.study_id == study_id)).all()
    file_paths = []
    for series in series_list:
        instances = session.exec(
            select(Instance).where(Instance.series_id == series.id)
        ).all()
        for instance in instances:
            if Path(instance.file_path).exists():
                file_paths.append(instance.file_path)

    if not file_paths:
        raise HTTPException(status_code=404, detail="No DICOM files found for this study")

    def zip_stream():
        buf = io.BytesIO()
        with zipfile.ZipFile(buf, "w", zipfile.ZIP_DEFLATED) as zf:
            for fp in file_paths:
                zf.write(fp, arcname=Path(fp).name)
        buf.seek(0)
        yield buf.read()

    study_label = (study.accession_number or str(study_id)).replace(" ", "_")
    return StreamingResponse(
        zip_stream(),
        media_type="application/zip",
        headers={"Content-Disposition": f'attachment; filename="study_{study_label}.zip"'},
    )
