"""
dicom_parser.py
Extracts structured metadata from a DICOM dataset using pydicom.
Returns a dict that maps directly to the Patient/Study/Series/Instance models.
"""
from __future__ import annotations
from typing import Optional
import logging

log = logging.getLogger(__name__)


def _safe_str(tag_value) -> Optional[str]:
    """Convert a pydicom tag value to a plain string, or None if absent."""
    if tag_value is None:
        return None
    return str(tag_value).strip() or None


def _safe_int(tag_value) -> Optional[int]:
    try:
        return int(tag_value)
    except (TypeError, ValueError):
        return None


def _safe_float(tag_value) -> Optional[float]:
    """Handle single value or DS sequence (e.g. WindowCenter can be multi-valued)."""
    try:
        v = tag_value
        # Multi-value sequences — take the first element
        if hasattr(v, "__iter__") and not isinstance(v, str):
            v = list(v)[0]
        return float(v)
    except (TypeError, ValueError, IndexError):
        return None


def _safe_date(tag_value) -> Optional[str]:
    """Return DICOM date string as 'YYYY-MM-DD', or None."""
    raw = _safe_str(tag_value)
    if not raw or len(raw) < 8:
        return None
    try:
        return f"{raw[0:4]}-{raw[4:6]}-{raw[6:8]}"
    except Exception:
        return None


def parse_metadata(ds) -> dict:
    """
    Parse a pydicom FileDataset and return a flat dict with all metadata
    needed to populate Patient / Study / Series / Instance records.
    """
    return {
        # ── Patient ──────────────────────────────────────────────────────
        "patient_id": _safe_str(ds.get("PatientID")),
        "patient_name": _safe_str(ds.get("PatientName")),
        "birth_date": _safe_date(ds.get("PatientBirthDate")),
        "sex": _safe_str(ds.get("PatientSex")),

        # ── Study ─────────────────────────────────────────────────────────
        "study_instance_uid": _safe_str(ds.get("StudyInstanceUID")),
        "study_date": _safe_date(ds.get("StudyDate")),
        "study_time": _safe_str(ds.get("StudyTime")),
        "study_description": _safe_str(ds.get("StudyDescription")),
        "accession_number": _safe_str(ds.get("AccessionNumber")),
        "referring_physician": _safe_str(ds.get("ReferringPhysicianName")),

        # ── Series ────────────────────────────────────────────────────────
        "series_instance_uid": _safe_str(ds.get("SeriesInstanceUID")),
        "modality": _safe_str(ds.get("Modality")),
        "series_number": _safe_int(ds.get("SeriesNumber")),
        "series_description": _safe_str(ds.get("SeriesDescription")),
        "series_date": _safe_date(ds.get("SeriesDate")),

        # ── Instance ──────────────────────────────────────────────────────
        "sop_instance_uid": _safe_str(ds.get("SOPInstanceUID")),
        "sop_class_uid": _safe_str(ds.get("SOPClassUID")),
        "instance_number": _safe_int(ds.get("InstanceNumber")),
        "rows": _safe_int(ds.get("Rows")),
        "columns": _safe_int(ds.get("Columns")),
        "window_center": _safe_float(ds.get("WindowCenter")),
        "window_width": _safe_float(ds.get("WindowWidth")),
    }
