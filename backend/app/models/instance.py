from datetime import datetime
from typing import Optional, TYPE_CHECKING
from sqlmodel import SQLModel, Field, Relationship

if TYPE_CHECKING:
    from .series import Series


class Instance(SQLModel, table=True):
    __tablename__ = "instances"

    id: Optional[int] = Field(default=None, primary_key=True)
    series_id: Optional[int] = Field(default=None, foreign_key="series.id", index=True)

    sop_instance_uid: str = Field(max_length=128, unique=True, index=True)  # DICOM (0008,0018)
    sop_class_uid: Optional[str] = Field(default=None, max_length=128)      # DICOM (0008,0016)
    instance_number: Optional[int] = Field(default=None)                    # DICOM (0020,0013)
    rows: Optional[int] = Field(default=None)                               # DICOM (0028,0010)
    columns: Optional[int] = Field(default=None)                            # DICOM (0028,0011)
    window_center: Optional[float] = Field(default=None)                    # DICOM (0028,1050)
    window_width: Optional[float] = Field(default=None)                     # DICOM (0028,1051)

    file_path: str = Field(max_length=512)           # Absolute path of the .dcm file on server
    thumbnail_path: Optional[str] = Field(default=None, max_length=512)  # PNG thumbnail (nullable)
    created_at: datetime = Field(default_factory=datetime.utcnow)

    series: Optional["Series"] = Relationship(back_populates="instances")


class InstanceRead(SQLModel):
    id: int
    series_id: Optional[int]
    sop_instance_uid: str
    sop_class_uid: Optional[str]
    instance_number: Optional[int]
    rows: Optional[int]
    columns: Optional[int]
    window_center: Optional[float]
    window_width: Optional[float]
    file_path: str
    thumbnail_path: Optional[str]
    created_at: datetime
