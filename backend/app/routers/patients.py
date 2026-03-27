from typing import List, Optional
from fastapi import APIRouter, Depends, HTTPException, Query
from sqlmodel import Session, select

from ..database import get_session
from ..models.patient import Patient, PatientCreate, PatientRead, PatientUpdate
from ..models.study import Study, StudyRead
from ..models.user import User
from ..core.dependencies import get_current_user, require_editor

router = APIRouter(prefix="/patients", tags=["patients"])


@router.get("/", response_model=List[PatientRead])
async def list_patients(
    name: Optional[str] = Query(default=None, description="Filter by patient name (partial match)"),
    patient_id: Optional[str] = Query(default=None, description="Filter by DICOM Patient ID"),
    skip: int = Query(default=0, ge=0),
    limit: int = Query(default=50, le=200),
    session: Session = Depends(get_session),
    _: User = Depends(get_current_user),
):
    """List patients with optional name/ID filter. All authenticated roles."""
    query = select(Patient)
    if name:
        query = query.where(Patient.patient_name.ilike(f"%{name}%"))
    if patient_id:
        query = query.where(Patient.patient_id.ilike(f"%{patient_id}%"))
    query = query.offset(skip).limit(limit)
    return session.exec(query).all()


@router.post("/", response_model=PatientRead, status_code=201)
async def create_patient(
    payload: PatientCreate,
    session: Session = Depends(get_session),
    _: User = Depends(require_editor),
):
    """Create a new patient record. Requires editor role (admin or radiologist)."""
    existing = session.exec(
        select(Patient).where(Patient.patient_id == payload.patient_id)
    ).first()
    if existing:
        raise HTTPException(
            status_code=409,
            detail=f"Patient with ID '{payload.patient_id}' already exists",
        )
    patient = Patient.model_validate(payload)
    session.add(patient)
    session.commit()
    session.refresh(patient)
    return patient


@router.get("/{patient_id}", response_model=PatientRead)
async def get_patient(
    patient_id: int,
    session: Session = Depends(get_session),
    _: User = Depends(get_current_user),
):
    """Get a single patient by DB ID."""
    patient = session.get(Patient, patient_id)
    if not patient:
        raise HTTPException(status_code=404, detail="Patient not found")
    return patient


@router.get("/{patient_id}/studies", response_model=List[StudyRead])
async def get_patient_studies(
    patient_id: int,
    skip: int = Query(default=0, ge=0),
    limit: int = Query(default=200, le=500),
    session: Session = Depends(get_session),
    _: User = Depends(get_current_user),
):
    """List all non-deleted studies for a given patient."""
    patient = session.get(Patient, patient_id)
    if not patient:
        raise HTTPException(status_code=404, detail="Patient not found")
    query = (
        select(Study)
        .where(Study.patient_id == patient_id)
        .where(Study.is_deleted == False)
        .order_by(Study.study_date.desc())
        .offset(skip)
        .limit(limit)
    )
    return session.exec(query).all()


@router.patch("/{patient_id}", response_model=PatientRead)
async def update_patient(
    patient_id: int,
    payload: PatientUpdate,
    session: Session = Depends(get_session),
    _: User = Depends(require_editor),
):
    """Update patient information (notes, name, etc.). Requires editor role."""
    patient = session.get(Patient, patient_id)
    if not patient:
        raise HTTPException(status_code=404, detail="Patient not found")
    
    # Update only provided fields
    update_data = payload.model_dump(exclude_unset=True)
    for key, value in update_data.items():
        setattr(patient, key, value)
    
    session.add(patient)
    session.commit()
    session.refresh(patient)
    return patient
