from datetime import datetime
from typing import Optional, TYPE_CHECKING
from sqlmodel import SQLModel, Field, Relationship

if TYPE_CHECKING:
    from .patient import Patient
    from .study import Study
    from .user import User


class Note(SQLModel, table=True):
    __tablename__ = "notes"

    id: Optional[int] = Field(default=None, primary_key=True)
    patient_id: Optional[int] = Field(default=None, foreign_key="patients.id", index=True)
    study_id: Optional[int] = Field(default=None, foreign_key="studies.id", index=True)
    content: str = Field(max_length=5000)  # Increased from 2000
    created_by_id: int = Field(foreign_key="users.id")
    created_at: datetime = Field(default_factory=datetime.utcnow)
    updated_at: Optional[datetime] = Field(default=None)

    # Relationships
    patient: Optional["Patient"] = Relationship(back_populates="notes")
    study: Optional["Study"] = Relationship(back_populates="notes")
    created_by: "User" = Relationship()


class NoteCreate(SQLModel):
    content: str = Field(max_length=5000, min_length=1)


class NoteUpdate(SQLModel):
    content: str = Field(max_length=5000, min_length=1)


class NoteRead(SQLModel):
    id: int
    patient_id: Optional[int]
    study_id: Optional[int]
    content: str
    created_by_id: int
    created_by_username: str  # Denormalized for display
    created_at: datetime
    updated_at: Optional[datetime]
