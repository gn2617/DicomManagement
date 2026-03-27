# DICOM Image Management System — Architecture Plan

## Overview

A self-hosted, single-server DICOM image management web application.
Imaging machines (X-ray, MRI, CT, etc.) deliver DICOM files either via:

1. **Hot folder drop** — machines write `.dcm` files to a watched directory
2. **DICOM network (C-STORE SCP)** — machines send files over the network using the standard DICOM protocol

All files are automatically ingested, metadata extracted, thumbnails generated,
and made available through a secure role-based web interface.

---

## Technology Stack

| Layer                | Technology                    | Reason                                      |
| -------------------- | ----------------------------- | ------------------------------------------- |
| Backend framework    | FastAPI (Python)              | Async, fast, Pydantic, auto OpenAPI docs    |
| DICOM parsing        | pydicom                       | De facto Python DICOM standard              |
| DICOM networking     | pynetdicom                    | C-STORE SCP listener (port 11112)           |
| Hot folder watcher   | watchdog                      | Cross-platform filesystem events            |
| Thumbnail generation | Pillow (PIL)                  | Server-side PNG from pixel array            |
| ORM                  | SQLModel + SQLAlchemy         | FastAPI-native, Pydantic-integrated         |
| DB migrations        | Alembic                       | Version-controlled schema changes           |
| Database             | PostgreSQL                    | Industry standard, JSONB, ACID, self-hosted |
| Authentication       | python-jose + passlib[bcrypt] | JWT tokens + secure password hashing        |
| Frontend framework   | Vue 3 (Vite)                  | As specified                                |
| State management     | Pinia                         | Vue 3 native store                          |
| HTTP client          | Axios                         | Frontend API calls                          |
| Routing              | Vue Router 4                  | SPA navigation                              |
| Containerization     | Docker + Docker Compose       | Easy single-server self-hosting             |
| Reverse proxy        | Nginx                         | Serves Vue build + proxies API              |

---

## Folder Structure

```
DICOM_Management/
├── PLAN.md                          ← This file
├── docker-compose.yml               ← Orchestrates all services
├── .env                             ← All environment variables (single env)
│
├── backend/
│   ├── Dockerfile
│   ├── requirements.txt
│   ├── seed.py                      ← Seeds default admin user on startup
│   ├── alembic.ini
│   ├── alembic/
│   │   ├── env.py
│   │   └── versions/                ← Migration files
│   └── app/
│       ├── main.py                  ← FastAPI app + lifespan startup
│       ├── config.py                ← Settings from .env (pydantic-settings)
│       ├── database.py              ← SQLModel engine + session factory
│       ├── models/
│       │   ├── __init__.py
│       │   ├── user.py              ← User + UserRole enum
│       │   ├── patient.py
│       │   ├── study.py
│       │   ├── series.py
│       │   └── instance.py          ← Stores file_path + thumbnail_path
│       ├── routers/
│       │   ├── __init__.py
│       │   ├── auth.py              ← POST /auth/login, /auth/refresh
│       │   ├── users.py             ← Admin user CRUD
│       │   ├── patients.py
│       │   ├── studies.py
│       │   ├── series.py
│       │   └── instances.py         ← Thumbnail + .dcm download endpoints
│       ├── services/
│       │   ├── __init__.py
│       │   ├── dicom_listener.py    ← pynetdicom C-STORE SCP (port 11112)
│       │   ├── watcher.py           ← watchdog hot folder observer
│       │   ├── worker.py            ← Queue consumer + DB writer
│       │   ├── dicom_parser.py      ← pydicom metadata extraction
│       │   └── thumbnail.py         ← Pillow PNG thumbnail generator
│       └── core/
│           ├── __init__.py
│           ├── security.py          ← JWT encode/decode, password hashing
│           └── dependencies.py      ← get_current_user, require_roles()
│
├── frontend/
│   ├── Dockerfile
│   ├── nginx.conf
│   ├── index.html
│   ├── vite.config.js
│   ├── package.json
│   └── src/
│       ├── main.js
│       ├── App.vue
│       ├── api/
│       │   └── axios.js             ← Axios instance + JWT interceptor
│       ├── router/
│       │   └── index.js
│       ├── stores/
│       │   ├── auth.js              ← Pinia: login, token, role
│       │   └── studies.js           ← Pinia: study list + filters
│       ├── views/
│       │   ├── LoginView.vue
│       │   ├── DashboardView.vue
│       │   ├── StudyListView.vue    ← Paginated worklist + filters
│       │   ├── StudyDetailView.vue  ← Thumbnails; click = .dcm download
│       │   └── AdminView.vue        ← User management (admin only)
│       └── components/
│           ├── NavBar.vue
│           ├── StudyTable.vue
│           ├── DicomThumbnail.vue   ← Thumbnail + download button
│           └── UserForm.vue
│
└── data/
    ├── hot_folder/                  ← Imaging machines drop .dcm files here
    ├── dicom_incoming/              ← C-STORE SCP received files land here
    └── dicom_store/                 ← Organized: {PatientID}/{StudyDate}/{SeriesUID}/
```

---

## Database Schema

### users

| Column          | Type                | Notes         |
| --------------- | ------------------- | ------------- |
| id              | INTEGER PK          |               |
| username        | VARCHAR(64) UNIQUE  |               |
| email           | VARCHAR(128) UNIQUE |               |
| hashed_password | VARCHAR(256)        | bcrypt        |
| role            | VARCHAR(32)         | UserRole enum |
| is_active       | BOOLEAN             | default true  |
| created_at      | TIMESTAMPTZ         |               |
| updated_at      | TIMESTAMPTZ         |               |

### patients

| Column       | Type               | Notes                 |
| ------------ | ------------------ | --------------------- |
| id           | INTEGER PK         |                       |
| patient_id   | VARCHAR(64) UNIQUE | DICOM tag (0010,0020) |
| patient_name | VARCHAR(256)       | DICOM tag (0010,0010) |
| birth_date   | DATE               | DICOM tag (0010,0030) |
| sex          | VARCHAR(4)         | DICOM tag (0010,0040) |
| created_at   | TIMESTAMPTZ        |                       |

### studies

| Column              | Type                     | Notes             |
| ------------------- | ------------------------ | ----------------- |
| id                  | INTEGER PK               |                   |
| patient_id          | INTEGER FK → patients.id |                   |
| study_instance_uid  | VARCHAR(128) UNIQUE      | DICOM (0020,000D) |
| study_date          | DATE                     | DICOM (0008,0020) |
| study_time          | VARCHAR(16)              | DICOM (0008,0030) |
| study_description   | VARCHAR(256)             | DICOM (0008,1030) |
| referring_physician | VARCHAR(256)             | DICOM (0008,0090) |
| is_deleted          | BOOLEAN                  | soft-delete flag  |
| created_at          | TIMESTAMPTZ              |                   |

### series

| Column              | Type                    | Notes             |
| ------------------- | ----------------------- | ----------------- |
| id                  | INTEGER PK              |                   |
| study_id            | INTEGER FK → studies.id |                   |
| series_instance_uid | VARCHAR(128) UNIQUE     | DICOM (0020,000E) |
| modality            | VARCHAR(16)             | DICOM (0008,0060) |
| series_number       | INTEGER                 | DICOM (0020,0011) |
| series_description  | VARCHAR(256)            | DICOM (0008,103E) |
| series_date         | DATE                    | DICOM (0008,0021) |
| created_at          | TIMESTAMPTZ             |                   |

### instances

| Column           | Type                   | Notes                         |
| ---------------- | ---------------------- | ----------------------------- |
| id               | INTEGER PK             |                               |
| series_id        | INTEGER FK → series.id |                               |
| sop_instance_uid | VARCHAR(128) UNIQUE    | DICOM (0008,0018)             |
| sop_class_uid    | VARCHAR(128)           | DICOM (0008,0016)             |
| instance_number  | INTEGER                | DICOM (0020,0013)             |
| rows             | INTEGER                | DICOM (0028,0010)             |
| columns          | INTEGER                | DICOM (0028,0011)             |
| window_center    | FLOAT                  | DICOM (0028,1050)             |
| window_width     | FLOAT                  | DICOM (0028,1051)             |
| file_path        | VARCHAR(512)           | Absolute path on server       |
| thumbnail_path   | VARCHAR(512)           | PNG thumbnail path (nullable) |
| created_at       | TIMESTAMPTZ            |                               |

---

## Role-Based Access Control

### Roles

| Role                  | Description                                                 |
| --------------------- | ----------------------------------------------------------- |
| `admin`               | Full system access — manages users, system config, all data |
| `radiologist`         | Read/annotate all studies; soft-delete                      |
| `technician`          | Upload/ingest DICOM; view studies                           |
| `referring_physician` | View-only access (Phase 2: scoped to own patients)          |
| `viewer`              | Read-only; view and download images                         |

### Permissions Matrix

| Action                  | admin | radiologist | technician | referring_physician | viewer |
| ----------------------- | :---: | :---------: | :--------: | :-----------------: | :----: |
| View & download studies |  ✅   |     ✅      |     ✅     |         ✅          |   ✅   |
| Upload / ingest DICOM   |  ✅   |     ✅      |     ✅     |         ❌          |   ❌   |
| Edit study metadata     |  ✅   |     ✅      |     ❌     |         ❌          |   ❌   |
| Soft-delete study       |  ✅   |     ✅      |     ❌     |         ❌          |   ❌   |
| Hard-delete study       |  ✅   |     ❌      |     ❌     |         ❌          |   ❌   |
| Manage users            |  ✅   |     ❌      |     ❌     |         ❌          |   ❌   |

---

## DICOM Ingestion Pipeline

```
[Imaging Machine]
    │
    ├─── Network (DICOM C-STORE) ──→ dicom_listener.py (port 11112)
    │                                       │
    └─── File Drop ──────────────→ watcher.py (hot_folder/)
                                            │
                                    queue.Queue (shared)
                                            │
                                       worker.py
                                            │
                          ┌─────────────────┼─────────────────┐
                          │                 │                  │
                   dicom_parser.py    thumbnail.py        file move
                   (extract metadata) (generate PNG)  (→ dicom_store/)
                          │                 │                  │
                          └─────────────────┴──────────────────┘
                                            │
                                       PostgreSQL
                                  (patients/studies/series/instances)
```

### Key DICOM Metadata Extracted

- **Patient:** PatientName, PatientID, PatientBirthDate, PatientSex
- **Study:** StudyInstanceUID, StudyDate, StudyTime, StudyDescription, ReferringPhysicianName
- **Series:** SeriesInstanceUID, Modality, SeriesNumber, SeriesDescription, SeriesDate
- **Instance:** SOPInstanceUID, SOPClassUID, InstanceNumber, Rows, Columns, WindowCenter, WindowWidth

---

## API Endpoints

| Method | Path                        | Role Required      | Description                          |
| ------ | --------------------------- | ------------------ | ------------------------------------ |
| POST   | `/auth/login`               | Public             | Login, returns JWT                   |
| POST   | `/auth/refresh`             | Authenticated      | Refresh access token                 |
| GET    | `/users`                    | admin              | List all users                       |
| POST   | `/users`                    | admin              | Create user                          |
| PUT    | `/users/{id}`               | admin              | Update user                          |
| DELETE | `/users/{id}`               | admin              | Delete user                          |
| GET    | `/patients`                 | all                | List patients (paginated)            |
| GET    | `/studies`                  | all                | List studies (paginated, filterable) |
| PUT    | `/studies/{id}`             | admin, radiologist | Edit study metadata                  |
| DELETE | `/studies/{id}`             | admin, radiologist | Soft-delete study                    |
| DELETE | `/studies/{id}/hard`        | admin              | Hard-delete study                    |
| GET    | `/studies/{id}/download`    | all                | Download study as .zip               |
| GET    | `/series`                   | all                | List series                          |
| GET    | `/instances`                | all                | List instances for a series          |
| GET    | `/instances/{id}/thumbnail` | all                | Serve PNG thumbnail                  |
| GET    | `/instances/{id}/download`  | all                | Download raw .dcm file               |

---

## Docker Compose Services

| Service    | Image       | Ports           | Purpose                             |
| ---------- | ----------- | --------------- | ----------------------------------- |
| `postgres` | postgres:16 | 5432 (internal) | PostgreSQL database                 |
| `backend`  | ./backend   | 8000, 11112     | FastAPI + DICOM listener + watchdog |
| `frontend` | ./frontend  | 80              | Nginx serving Vue build + API proxy |

---

## Environment Variables (.env)

```
# Database
DATABASE_URL=postgresql+psycopg2://dicom_user:dicom_pass@postgres:5432/dicom_db
POSTGRES_USER=dicom_user
POSTGRES_PASSWORD=dicom_pass
POSTGRES_DB=dicom_db

# Security
SECRET_KEY=change-this-to-a-long-random-secret-key
ACCESS_TOKEN_EXPIRE_MINUTES=60
REFRESH_TOKEN_EXPIRE_DAYS=7

# Seed Admin
ADMIN_USERNAME=admin
ADMIN_EMAIL=admin@hospital.local
ADMIN_PASSWORD=Admin1234!

# DICOM Listener
DICOM_AE_TITLE=DICOM_MGR
DICOM_PORT=11112

# File Paths
HOT_FOLDER=/data/hot_folder
DICOM_INCOMING=/data/dicom_incoming
DICOM_STORE=/data/dicom_store
THUMBNAIL_DIR=/data/thumbnails
```

---

## Phase 2 Roadmap

- **Referring Physician scoping** — Row-level filtering so referring physicians only see their own patients' studies
- **Audit log** — Track who viewed/downloaded/deleted each study
- **DICOM worklist (MWL)** — Allow modalities to query scheduled procedures
- **DICOM C-FIND / C-MOVE** — Full PACS query/retrieve support
- **Report writing** — Radiologist structured report entry attached to studies
- **Multi-site / multi-server** — Scale beyond single server

---

## Implementation Status

- [ ] PLAN.md written
- [ ] Backend scaffolded
- [ ] Database models created
- [ ] Auth & RBAC core built
- [ ] Auth & user routers built
- [ ] DICOM ingestion pipeline built
- [ ] Patient/study/series/instance routers built
- [ ] main.py + lifespan + seed wired up
- [ ] Alembic migrations set up
- [ ] Vue 3 frontend scaffolded
- [ ] Docker Compose & Dockerfiles built
