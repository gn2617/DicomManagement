from datetime import date, datetime
from typing import Optional, List, TYPE_CHECKING
from sqlmodel import SQLModel, Field, Relationship

if TYPE_CHECKING:
    from .patient import Patient
    from .series import Series

# Import for nested schema
from .patient import PatientRead


class Study(SQLModel, table=True):
    __tablename__ = "studies"

    id: Optional[int] = Field(default=None, primary_key=True)
    patient_id: Optional[int] = Field(default=None, foreign_key="patients.id", index=True)

    study_instance_uid: str = Field(max_length=128, unique=True, index=True)  # DICOM (0020,000D)
    study_date: Optional[date] = Field(default=None)                          # DICOM (0008,0020)
    study_time: Optional[str] = Field(default=None, max_length=16)            # DICOM (0008,0030)
    study_description: Optional[str] = Field(default=None, max_length=256)    # DICOM (0008,1030)
    accession_number: Optional[str] = Field(default=None, max_length=64)      # DICOM (0008,0050)
    referring_physician: Optional[str] = Field(default=None, max_length=256)  # DICOM (0008,0090)

    is_deleted: bool = Field(default=False)
    created_at: datetime = Field(default_factory=datetime.utcnow)

    patient: Optional["Patient"] = Relationship(back_populates="studies")
    series_list: List["Series"] = Relationship(back_populates="study")


class StudyRead(SQLModel):
    id: int
    patient_id: Optional[int]
    study_instance_uid: str
    study_date: Optional[date]
    study_time: Optional[str]
    study_description: Optional[str]
    accession_number: Optional[str]
    referring_physician: Optional[str]
    is_deleted: bool
    created_at: datetime
    patient: Optional["PatientRead"] = None  # Nested patient data for display


class StudyUpdate(SQLModel):
    study_description: Optional[str] = None
    accession_number: Optional[str] = None
    referring_physician: Optional[str] = None
