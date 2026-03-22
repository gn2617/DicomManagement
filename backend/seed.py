"""
seed.py
Seeds the database with:
  1. Default admin user (credentials from .env) — runs on every startup.
  2. One demo user per non-admin role.
  3. Demo patients, studies, and series for UI development / testing.

All functions are idempotent — safe to call on every container restart.
"""
import logging
from datetime import date, datetime

from sqlmodel import Session, select

from app.database import engine
from app.models.user import User, UserRole
from app.models.patient import Patient
from app.models.study import Study
from app.models.series import Series
from app.core.security import hash_password
from app.config import get_settings

log = logging.getLogger(__name__)


def seed_admin() -> None:
    settings = get_settings()

    with Session(engine) as session:
        existing_admin = session.exec(
            select(User).where(User.role == UserRole.admin)
        ).first()

        if existing_admin:
            log.info("[Seed] Admin user already exists — skipping.")
            return

        admin = User(
            username=settings.admin_username,
            email=settings.admin_email,
            hashed_password=hash_password(settings.admin_password),
            role=UserRole.admin,
            is_active=True,
            created_at=datetime.utcnow(),
            updated_at=datetime.utcnow(),
        )
        session.add(admin)
        session.commit()
        log.info(
            "[Seed] Admin user created: username=%s  email=%s",
            settings.admin_username,
            settings.admin_email,
        )


def seed_demo_data() -> None:
    """Seed one demo user per non-admin role, plus patients, studies, and series."""

    # ── Demo users ────────────────────────────────────────────────────────
    _DEMO_USERS = [
        {
            "username": "radiologist",
            "email": "radiologist@dicom.local",
            "password": "Radiologist1!",
            "role": UserRole.radiologist,
        },
        {
            "username": "technician",
            "email": "technician@dicom.local",
            "password": "Technician1!",
            "role": UserRole.technician,
        },
        {
            "username": "physician",
            "email": "physician@dicom.local",
            "password": "Physician1!",
            "role": UserRole.referring_physician,
        },
        {
            "username": "viewer",
            "email": "viewer@dicom.local",
            "password": "Viewer1234!",
            "role": UserRole.viewer,
        },
    ]

    # ── Demo patients ─────────────────────────────────────────────────────
    _DEMO_PATIENTS = [
        {
            "patient_id": "PAT-DEMO-001",
            "patient_name": "Wilson James Edward",
            "birth_date": date(1958, 3, 12),
            "sex": "M",
        },
        {
            "patient_id": "PAT-DEMO-002",
            "patient_name": "Chen Linda Mei",
            "birth_date": date(1972, 6, 25),
            "sex": "F",
        },
        {
            "patient_id": "PAT-DEMO-003",
            "patient_name": "Davis Robert Alan",
            "birth_date": date(1945, 11, 8),
            "sex": "M",
        },
        {
            "patient_id": "PAT-DEMO-004",
            "patient_name": "Garcia Maria Elena",
            "birth_date": date(1989, 1, 30),
            "sex": "F",
        },
        {
            "patient_id": "PAT-DEMO-005",
            "patient_name": "Anderson Thomas Lee",
            "birth_date": date(1963, 9, 15),
            "sex": "M",
        },
    ]

    # ── Demo studies (keyed by patient_id) ───────────────────────────────
    # UIDs use a private root: 1.2.826.0.1.3680043.8.498.<sequence>
    _DEMO_STUDIES = {
        "PAT-DEMO-001": [
            {
                "study_instance_uid": "1.2.826.0.1.3680043.8.498.10010001",
                "study_date": date(2025, 11, 3),
                "study_time": "083012",
                "study_description": "Chest CT — Pulmonary Follow-up",
                "accession_number": "ACC-2025-001",
                "referring_physician": "Webb Marcus",
            },
            {
                "study_instance_uid": "1.2.826.0.1.3680043.8.498.10010002",
                "study_date": date(2026, 1, 14),
                "study_time": "141530",
                "study_description": "Abdomen MRI — Liver Lesion Evaluation",
                "accession_number": "ACC-2026-002",
                "referring_physician": "Webb Marcus",
            },
        ],
        "PAT-DEMO-002": [
            {
                "study_instance_uid": "1.2.826.0.1.3680043.8.498.10020001",
                "study_date": date(2025, 8, 19),
                "study_time": "093045",
                "study_description": "Mammography — Bilateral Screening",
                "accession_number": "ACC-2025-003",
                "referring_physician": "Morgan Patricia",
            },
            {
                "study_instance_uid": "1.2.826.0.1.3680043.8.498.10020002",
                "study_date": date(2026, 2, 7),
                "study_time": "104500",
                "study_description": "Brain MRI — Migraine Workup",
                "accession_number": "ACC-2026-004",
                "referring_physician": "Morgan Patricia",
            },
        ],
        "PAT-DEMO-003": [
            {
                "study_instance_uid": "1.2.826.0.1.3680043.8.498.10030001",
                "study_date": date(2025, 5, 22),
                "study_time": "115500",
                "study_description": "Chest X-Ray — Post-op Monitoring",
                "accession_number": "ACC-2025-005",
                "referring_physician": "Collins Henry",
            },
            {
                "study_instance_uid": "1.2.826.0.1.3680043.8.498.10030002",
                "study_date": date(2025, 12, 1),
                "study_time": "080000",
                "study_description": "Hip X-Ray — Right Hip Pain",
                "accession_number": "ACC-2025-006",
                "referring_physician": "Collins Henry",
            },
        ],
        "PAT-DEMO-004": [
            {
                "study_instance_uid": "1.2.826.0.1.3680043.8.498.10040001",
                "study_date": date(2026, 1, 5),
                "study_time": "130000",
                "study_description": "Pelvis Ultrasound — Routine OB",
                "accession_number": "ACC-2026-007",
                "referring_physician": "Torres Isabel",
            },
            {
                "study_instance_uid": "1.2.826.0.1.3680043.8.498.10040002",
                "study_date": date(2026, 3, 10),
                "study_time": "092200",
                "study_description": "Thyroid Ultrasound — Nodule Assessment",
                "accession_number": "ACC-2026-008",
                "referring_physician": "Torres Isabel",
            },
        ],
        "PAT-DEMO-005": [
            {
                "study_instance_uid": "1.2.826.0.1.3680043.8.498.10050001",
                "study_date": date(2025, 7, 11),
                "study_time": "075000",
                "study_description": "Cardiac CT — Coronary Artery Assessment",
                "accession_number": "ACC-2025-009",
                "referring_physician": "Webb Marcus",
            },
            {
                "study_instance_uid": "1.2.826.0.1.3680043.8.498.10050002",
                "study_date": date(2026, 2, 28),
                "study_time": "161000",
                "study_description": "Lumbar Spine MRI — Low Back Pain",
                "accession_number": "ACC-2026-010",
                "referring_physician": "Collins Henry",
            },
        ],
    }

    # ── Demo series (keyed by study_instance_uid) ────────────────────────
    _DEMO_SERIES = {
        "1.2.826.0.1.3680043.8.498.10010001": [
            {"series_instance_uid": "1.2.826.0.1.3680043.8.498.20010001", "modality": "CT",  "series_number": 1, "series_description": "Axial — Lung Window",         "series_date": date(2025, 11, 3)},
            {"series_instance_uid": "1.2.826.0.1.3680043.8.498.20010002", "modality": "CT",  "series_number": 2, "series_description": "Axial — Mediastinal Window",   "series_date": date(2025, 11, 3)},
        ],
        "1.2.826.0.1.3680043.8.498.10010002": [
            {"series_instance_uid": "1.2.826.0.1.3680043.8.498.20010003", "modality": "MR",  "series_number": 1, "series_description": "T1 Pre-contrast",               "series_date": date(2026, 1, 14)},
            {"series_instance_uid": "1.2.826.0.1.3680043.8.498.20010004", "modality": "MR",  "series_number": 2, "series_description": "T1 Post-contrast",              "series_date": date(2026, 1, 14)},
        ],
        "1.2.826.0.1.3680043.8.498.10020001": [
            {"series_instance_uid": "1.2.826.0.1.3680043.8.498.20020001", "modality": "MG",  "series_number": 1, "series_description": "CC Bilateral",                  "series_date": date(2025, 8, 19)},
            {"series_instance_uid": "1.2.826.0.1.3680043.8.498.20020002", "modality": "MG",  "series_number": 2, "series_description": "MLO Bilateral",                 "series_date": date(2025, 8, 19)},
        ],
        "1.2.826.0.1.3680043.8.498.10020002": [
            {"series_instance_uid": "1.2.826.0.1.3680043.8.498.20020003", "modality": "MR",  "series_number": 1, "series_description": "FLAIR Axial",                   "series_date": date(2026, 2, 7)},
            {"series_instance_uid": "1.2.826.0.1.3680043.8.498.20020004", "modality": "MR",  "series_number": 2, "series_description": "T2 Sagittal",                   "series_date": date(2026, 2, 7)},
        ],
        "1.2.826.0.1.3680043.8.498.10030001": [
            {"series_instance_uid": "1.2.826.0.1.3680043.8.498.20030001", "modality": "CR",  "series_number": 1, "series_description": "PA Chest",                      "series_date": date(2025, 5, 22)},
            {"series_instance_uid": "1.2.826.0.1.3680043.8.498.20030002", "modality": "CR",  "series_number": 2, "series_description": "Lateral Chest",                 "series_date": date(2025, 5, 22)},
        ],
        "1.2.826.0.1.3680043.8.498.10030002": [
            {"series_instance_uid": "1.2.826.0.1.3680043.8.498.20030003", "modality": "CR",  "series_number": 1, "series_description": "AP Pelvis",                     "series_date": date(2025, 12, 1)},
            {"series_instance_uid": "1.2.826.0.1.3680043.8.498.20030004", "modality": "CR",  "series_number": 2, "series_description": "Lateral Right Hip",             "series_date": date(2025, 12, 1)},
        ],
        "1.2.826.0.1.3680043.8.498.10040001": [
            {"series_instance_uid": "1.2.826.0.1.3680043.8.498.20040001", "modality": "US",  "series_number": 1, "series_description": "Transabdominal Pelvis",          "series_date": date(2026, 1, 5)},
        ],
        "1.2.826.0.1.3680043.8.498.10040002": [
            {"series_instance_uid": "1.2.826.0.1.3680043.8.498.20040002", "modality": "US",  "series_number": 1, "series_description": "Thyroid Transverse",             "series_date": date(2026, 3, 10)},
            {"series_instance_uid": "1.2.826.0.1.3680043.8.498.20040003", "modality": "US",  "series_number": 2, "series_description": "Thyroid Longitudinal",           "series_date": date(2026, 3, 10)},
        ],
        "1.2.826.0.1.3680043.8.498.10050001": [
            {"series_instance_uid": "1.2.826.0.1.3680043.8.498.20050001", "modality": "CT",  "series_number": 1, "series_description": "Axial Cardiac — Non-contrast",  "series_date": date(2025, 7, 11)},
            {"series_instance_uid": "1.2.826.0.1.3680043.8.498.20050002", "modality": "CT",  "series_number": 2, "series_description": "Axial Cardiac — Contrast",      "series_date": date(2025, 7, 11)},
        ],
        "1.2.826.0.1.3680043.8.498.10050002": [
            {"series_instance_uid": "1.2.826.0.1.3680043.8.498.20050003", "modality": "MR",  "series_number": 1, "series_description": "Sagittal T2",                   "series_date": date(2026, 2, 28)},
            {"series_instance_uid": "1.2.826.0.1.3680043.8.498.20050004", "modality": "MR",  "series_number": 2, "series_description": "Axial T1",                      "series_date": date(2026, 2, 28)},
        ],
    }

    with Session(engine) as session:
        # ── Users ─────────────────────────────────────────────────────────
        for u in _DEMO_USERS:
            exists = session.exec(
                select(User).where(User.username == u["username"])
            ).first()
            if not exists:
                session.add(User(
                    username=u["username"],
                    email=u["email"],
                    hashed_password=hash_password(u["password"]),
                    role=u["role"],
                    is_active=True,
                    created_at=datetime.utcnow(),
                    updated_at=datetime.utcnow(),
                ))
                log.info("[Seed] Demo user created: %s (%s)", u["username"], u["role"])
        session.commit()

        # ── Patients ──────────────────────────────────────────────────────
        patient_map: dict[str, Patient] = {}
        for p in _DEMO_PATIENTS:
            existing = session.exec(
                select(Patient).where(Patient.patient_id == p["patient_id"])
            ).first()
            if existing:
                patient_map[p["patient_id"]] = existing
            else:
                patient = Patient(**p)
                session.add(patient)
                session.flush()  # populate patient.id before referencing it
                patient_map[p["patient_id"]] = patient
                log.info("[Seed] Demo patient created: %s", p["patient_id"])
        session.commit()

        # ── Studies ───────────────────────────────────────────────────────
        study_map: dict[str, Study] = {}
        for pat_id, studies in _DEMO_STUDIES.items():
            patient = patient_map[pat_id]
            for s in studies:
                existing = session.exec(
                    select(Study).where(Study.study_instance_uid == s["study_instance_uid"])
                ).first()
                if existing:
                    study_map[s["study_instance_uid"]] = existing
                else:
                    study = Study(patient_id=patient.id, **s)
                    session.add(study)
                    session.flush()
                    study_map[s["study_instance_uid"]] = study
                    log.info("[Seed] Demo study created: %s", s["accession_number"])
        session.commit()

        # ── Series ────────────────────────────────────────────────────────
        for study_uid, series_list in _DEMO_SERIES.items():
            study = study_map.get(study_uid)
            if study is None:
                continue
            for sr in series_list:
                exists = session.exec(
                    select(Series).where(Series.series_instance_uid == sr["series_instance_uid"])
                ).first()
                if not exists:
                    session.add(Series(study_id=study.id, **sr))
                    log.info("[Seed] Demo series created: %s", sr["series_description"])
        session.commit()

    log.info("[Seed] Demo data seeding complete.")


if __name__ == "__main__":
    # Can also be run standalone: python seed.py
    logging.basicConfig(level=logging.INFO)
    seed_admin()
    seed_demo_data()
