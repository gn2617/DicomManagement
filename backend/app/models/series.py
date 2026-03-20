from datetime import date, datetime
from typing import Optional, List, TYPE_CHECKING
from sqlmodel import SQLModel, Field, Relationship

if TYPE_CHECKING:
    from .study import Study
    from .instance import Instance


class Series(SQLModel, table=True):
    __tablename__ = "series"

    id: Optional[int] = Field(default=None, primary_key=True)
    study_id: Optional[int] = Field(default=None, foreign_key="studies.id", index=True)

    series_instance_uid: str = Field(max_length=128, unique=True, index=True)  # DICOM (0020,000E)
    modality: Optional[str] = Field(default=None, max_length=16)               # DICOM (0008,0060)
    series_number: Optional[int] = Field(default=None)                         # DICOM (0020,0011)
    series_description: Optional[str] = Field(default=None, max_length=256)    # DICOM (0008,103E)
    series_date: Optional[date] = Field(default=None)                          # DICOM (0008,0021)
    created_at: datetime = Field(default_factory=datetime.utcnow)

    study: Optional["Study"] = Relationship(back_populates="series_list")
    instances: List["Instance"] = Relationship(back_populates="series")


class SeriesRead(SQLModel):
    id: int
    study_id: Optional[int]
    series_instance_uid: str
    modality: Optional[str]
    series_number: Optional[int]
    series_description: Optional[str]
    series_date: Optional[date]
    created_at: datetime
