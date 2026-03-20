"""
worker.py
Background worker thread — consumes the shared queue.Queue and processes
each incoming DICOM file path: parse metadata → generate thumbnail →
move file to organized storage → write records to PostgreSQL.

Both the DICOM network listener and the hot folder watcher feed this queue.
"""
from __future__ import annotations
import logging
import queue
import shutil
import threading
from datetime import date
from pathlib import Path
from typing import Optional

log = logging.getLogger(__name__)


def _parse_date(date_str: Optional[str]) -> Optional[date]:
    if not date_str:
        return None
    try:
        from datetime import date as _date
        parts = date_str.split("-")
        return _date(int(parts[0]), int(parts[1]), int(parts[2]))
    except Exception:
        return None


def process_dicom_file(filepath: str, settings) -> None:
    """
    Full ingestion pipeline for a single DICOM file:
      1. Read metadata with pydicom
      2. Generate PNG thumbnail with Pillow
      3. Move file to organized storage tree
      4. Upsert Patient / Study / Series / Instance records in PostgreSQL
    """
    import pydicom
    from sqlmodel import Session, select
    from ..database import engine
    from ..models.patient import Patient
    from ..models.study import Study
    from ..models.series import Series
    from ..models.instance import Instance
    from .dicom_parser import parse_metadata
    from .thumbnail import generate_thumbnail

    try:
        ds = pydicom.dcmread(filepath, force=True)
    except Exception as exc:
        log.error("Cannot read DICOM file %s: %s", filepath, exc)
        return

    meta = parse_metadata(ds)

    # ── Thumbnail ───────────────────────────────────────────────────────
    thumbnail_path = generate_thumbnail(filepath, settings.thumbnail_dir)

    # ── Organize file on disk ────────────────────────────────────────────
    patient_id_str = meta.get("patient_id") or "UNKNOWN_PATIENT"
    study_date_str = (meta.get("study_date") or "UNKNOWN_DATE").replace("-", "")
    series_uid = meta.get("series_instance_uid") or "UNKNOWN_SERIES"
    sop_uid = meta.get("sop_instance_uid") or Path(filepath).stem

    dest_dir = Path(settings.dicom_store) / patient_id_str / study_date_str / series_uid
    dest_dir.mkdir(parents=True, exist_ok=True)
    dest_path = dest_dir / f"{sop_uid}.dcm"

    try:
        shutil.move(filepath, str(dest_path))
    except Exception as exc:
        log.error("Failed to move %s → %s: %s", filepath, dest_path, exc)
        dest_path = Path(filepath)  # keep original path if move fails

    # ── Database upsert ──────────────────────────────────────────────────
    with Session(engine) as session:
        # Patient
        patient = session.exec(
            select(Patient).where(Patient.patient_id == patient_id_str)
        ).first()
        if not patient:
            patient = Patient(
                patient_id=patient_id_str,
                patient_name=meta.get("patient_name"),
                birth_date=_parse_date(meta.get("birth_date")),
                sex=meta.get("sex"),
            )
            session.add(patient)
            session.flush()

        # Study
        study_uid = meta.get("study_instance_uid") or f"UNKNOWN_{sop_uid}"
        study = session.exec(
            select(Study).where(Study.study_instance_uid == study_uid)
        ).first()
        if not study:
            study = Study(
                patient_id=patient.id,
                study_instance_uid=study_uid,
                study_date=_parse_date(meta.get("study_date")),
                study_time=meta.get("study_time"),
                study_description=meta.get("study_description"),
                accession_number=meta.get("accession_number"),
                referring_physician=meta.get("referring_physician"),
            )
            session.add(study)
            session.flush()

        # Series
        series_uid_val = meta.get("series_instance_uid") or f"UNKNOWN_{sop_uid}"
        series = session.exec(
            select(Series).where(Series.series_instance_uid == series_uid_val)
        ).first()
        if not series:
            series = Series(
                study_id=study.id,
                series_instance_uid=series_uid_val,
                modality=meta.get("modality"),
                series_number=meta.get("series_number"),
                series_description=meta.get("series_description"),
                series_date=_parse_date(meta.get("series_date")),
            )
            session.add(series)
            session.flush()

        # Instance
        existing_instance = session.exec(
            select(Instance).where(Instance.sop_instance_uid == sop_uid)
        ).first()
        if not existing_instance:
            instance = Instance(
                series_id=series.id,
                sop_instance_uid=sop_uid,
                sop_class_uid=meta.get("sop_class_uid"),
                instance_number=meta.get("instance_number"),
                rows=meta.get("rows"),
                columns=meta.get("columns"),
                window_center=meta.get("window_center"),
                window_width=meta.get("window_width"),
                file_path=str(dest_path),
                thumbnail_path=thumbnail_path,
            )
            session.add(instance)

        session.commit()

    log.info(
        "Ingested: patient=%s study=%s modality=%s file=%s",
        patient_id_str, study_uid, meta.get("modality"), dest_path.name,
    )


def start_worker(file_queue: queue.Queue, settings) -> None:
    """Start the background worker thread that consumes the shared file queue."""

    def run():
        log.info("[Worker] DICOM ingestion worker started.")
        while True:
            filepath = file_queue.get()
            try:
                process_dicom_file(filepath, settings)
            except Exception as exc:
                log.exception("[Worker] Unhandled error processing %s: %s", filepath, exc)
            finally:
                file_queue.task_done()

    thread = threading.Thread(target=run, daemon=True, name="DicomWorker")
    thread.start()
    log.info("[Worker] Worker thread launched.")
