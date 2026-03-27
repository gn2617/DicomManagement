from datetime import date, datetime
from typing import Optional, List, TYPE_CHECKING
from sqlmodel import SQLModel, Field, Relationship

if TYPE_CHECKING:
    from .study import Study
    from .note import Note


class Patient(SQLModel, table=True):
    __tablename__ = "patients"

    id: Optional[int] = Field(default=None, primary_key=True)
    patient_id: str = Field(max_length=64, unique=True, index=True)  # DICOM (0010,0020)
    patient_name: Optional[str] = Field(default=None, max_length=256)  # DICOM (0010,0010)
    birth_date: Optional[date] = Field(default=None)  # DICOM (0010,0030)
    sex: Optional[str] = Field(default=None, max_length=4)  # DICOM (0010,0040)
    created_at: datetime = Field(default_factory=datetime.utcnow)

    studies: List["Study"] = Relationship(back_populates="patient")
    notes: List["Note"] = Relationship(back_populates="patient")


class PatientCreate(SQLModel):
    patient_id: str = Field(max_length=64)
    patient_name: Optional[str] = Field(default=None, max_length=256)
    birth_date: Optional[date] = Field(default=None)
    sex: Optional[str] = Field(default=None, max_length=4)


class PatientUpdate(SQLModel):
    patient_name: Optional[str] = Field(default=None, max_length=256)
    birth_date: Optional[date] = Field(default=None)
    sex: Optional[str] = Field(default=None, max_length=4)


class PatientRead(SQLModel):
    id: int
    patient_id: str
    patient_name: Optional[str]
    birth_date: Optional[date]
    sex: Optional[str]
    created_at: datetime
