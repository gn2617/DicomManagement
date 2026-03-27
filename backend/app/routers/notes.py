from typing import List
from datetime import datetime
from fastapi import APIRouter, Depends, HTTPException
from sqlmodel import Session, select

from app.database import get_session
from app.models import Note, NoteCreate, NoteRead, NoteUpdate, User, Patient, Study
from app.core.dependencies import get_current_user, require_roles

router = APIRouter(prefix="/notes", tags=["notes"])


def _build_note_read(note: Note, session: Session) -> NoteRead:
    """Helper to build a NoteRead with the created_by_username denormalized."""
    user = session.get(User, note.created_by_id)
    return NoteRead(
        id=note.id,
        patient_id=note.patient_id,
        study_id=note.study_id,
        content=note.content,
        created_by_id=note.created_by_id,
        created_by_username=user.username if user else "Unknown",
        created_at=note.created_at,
        updated_at=note.updated_at,
    )


@router.post("/patients/{patient_id}/notes", response_model=NoteRead)
def create_patient_note(
    patient_id: int,
    note_data: NoteCreate,
    session: Session = Depends(get_session),
    current_user: User = Depends(require_roles("admin", "radiologist", "technician")),
):
    """Create a new note for a patient."""
    # Verify patient exists
    patient = session.get(Patient, patient_id)
    if not patient:
        raise HTTPException(status_code=404, detail="Patient not found")
    
    note = Note(
        patient_id=patient_id,
        content=note_data.content,
        created_by_id=current_user.id,
    )
    session.add(note)
    session.commit()
    session.refresh(note)
    
    return _build_note_read(note, session)


@router.get("/patients/{patient_id}/notes", response_model=List[NoteRead])
def list_patient_notes(
    patient_id: int,
    session: Session = Depends(get_session),
    current_user: User = Depends(get_current_user),
):
    """List all notes for a patient, ordered by creation date (newest first)."""
    # Verify patient exists
    patient = session.get(Patient, patient_id)
    if not patient:
        raise HTTPException(status_code=404, detail="Patient not found")
    
    statement = (
        select(Note)
        .where(Note.patient_id == patient_id)
        .order_by(Note.created_at.desc())
    )
    notes = session.exec(statement).all()
    
    return [_build_note_read(note, session) for note in notes]


@router.post("/studies/{study_id}/notes", response_model=NoteRead)
def create_study_note(
    study_id: int,
    note_data: NoteCreate,
    session: Session = Depends(get_session),
    current_user: User = Depends(require_roles("admin", "radiologist", "technician")),
):
    """Create a new note for a study."""
    # Verify study exists and is not deleted
    study = session.get(Study, study_id)
    if not study or study.is_deleted:
        raise HTTPException(status_code=404, detail="Study not found")
    
    note = Note(
        study_id=study_id,
        content=note_data.content,
        created_by_id=current_user.id,
    )
    session.add(note)
    session.commit()
    session.refresh(note)
    
    return _build_note_read(note, session)


@router.get("/studies/{study_id}/notes", response_model=List[NoteRead])
def list_study_notes(
    study_id: int,
    session: Session = Depends(get_session),
    current_user: User = Depends(get_current_user),
):
    """List all notes for a study, ordered by creation date (newest first)."""
    # Verify study exists and is not deleted
    study = session.get(Study, study_id)
    if not study or study.is_deleted:
        raise HTTPException(status_code=404, detail="Study not found")
    
    statement = (
        select(Note)
        .where(Note.study_id == study_id)
        .order_by(Note.created_at.desc())
    )
    notes = session.exec(statement).all()
    
    return [_build_note_read(note, session) for note in notes]


@router.put("/{note_id}", response_model=NoteRead)
def update_note(
    note_id: int,
    note_data: NoteUpdate,
    session: Session = Depends(get_session),
    current_user: User = Depends(get_current_user),
):
    """Update a note. Only the creator or admin can edit."""
    note = session.get(Note, note_id)
    if not note:
        raise HTTPException(status_code=404, detail="Note not found")
    
    # Check permissions: only creator or admin can edit
    if note.created_by_id != current_user.id and current_user.role.value != "admin":
        raise HTTPException(status_code=403, detail="Not authorized to edit this note")
    
    note.content = note_data.content
    note.updated_at = datetime.utcnow()
    
    session.add(note)
    session.commit()
    session.refresh(note)
    
    return _build_note_read(note, session)


@router.delete("/{note_id}", status_code=204)
def delete_note(
    note_id: int,
    session: Session = Depends(get_session),
    current_user: User = Depends(get_current_user),
):
    """Delete a note. Only the creator or admin can delete."""
    note = session.get(Note, note_id)
    if not note:
        raise HTTPException(status_code=404, detail="Note not found")
    
    # Check permissions: only creator or admin can delete
    if note.created_by_id != current_user.id and current_user.role.value != "admin":
        raise HTTPException(status_code=403, detail="Not authorized to delete this note")
    
    session.delete(note)
    session.commit()
    
    return None
