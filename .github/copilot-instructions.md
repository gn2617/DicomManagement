# Copilot Instructions — DICOM Management System

## Architecture Overview

Full-stack self-hosted DICOM image management system. Three Docker services:
- **`postgres`** — PostgreSQL 16 database
- **`backend`** — FastAPI (Python 3.11) REST API on port 8000 + DICOM C-STORE SCP on port 11112
- **`frontend`** — Vue 3 (Vite) SPA served by Nginx on port 8080; Nginx proxies `/api/*` → `backend:8000`

All config lives in a single `.env` at the repo root, consumed by `docker-compose.yml` and `backend/app/config.py` via `pydantic-settings`.

## DICOM Ingestion Pipeline

Two entry points feed one shared `queue.Queue` → one worker thread:

```
[Imaging Machine]
  ├── DICOM C-STORE (port 11112) → dicom_listener.py  ┐
  └── File drop (.dcm)           → watcher.py         ┘→ queue.Queue → worker.py
                                                                         ├── dicom_parser.py  (metadata)
                                                                         ├── thumbnail.py     (PNG via Pillow)
                                                                         ├── file move        → /data/dicom_store/{PatientID}/{StudyDate}/{SeriesUID}/
                                                                         └── DB upsert        (Patient → Study → Series → Instance)
```

All three background services are started in `app/main.py`'s `lifespan` context manager. `worker.py:process_dicom_file` is the single authoritative ingestion function.

## Data Model Hierarchy

`Patient` → `Study` → `Series` → `Instance`

- `Instance.file_path` — absolute container path to the `.dcm` file
- `Instance.thumbnail_path` — absolute container path to the PNG (nullable; absent for SR/KO/PR)
- `Study.is_deleted` — soft-delete flag; all list queries filter `Study.is_deleted == False`
- Hard-delete (`DELETE /studies/{id}/hard`) physically removes `.dcm` and thumbnail files from disk before deleting DB rows

## Backend Patterns

**ORM:** SQLModel (SQLAlchemy 2 + Pydantic). Each model file exports the table class plus `*Read` / `*Update` / `*Create` schemas. Never import ORM models from routers directly — import from `app.models` package `__init__`.

**Auth:** JWT (HS256) via `python-jose`. `create_access_token` embeds `sub` (user id), `role`, `username`, and `type: "access"`. Refresh tokens set `type: "refresh"`. `decode_token` returns `None` on any error.

**RBAC dependencies** in `app/core/dependencies.py`:
- `get_current_user` — validates Bearer token, returns active `User`
- `require_admin`, `require_editor`, `require_uploader`, `require_soft_delete` — convenience shortcuts
- `require_roles(*roles)` — factory for arbitrary role sets

**Database sessions:** Always use `Depends(get_session)` in routers. Direct engine access (e.g. in `worker.py`) uses `with Session(engine) as session`.

**Modality filter on studies** requires a JOIN to `Series` — see `routers/studies.py:list_studies`.

## Frontend Patterns

**API calls:** Always use the `api` instance from `src/api/axios.js` (not raw `axios`). It attaches the JWT automatically and retries once on 401 using the refresh token.

**Auth store** (`src/stores/auth.js`): login sends `application/x-www-form-urlencoded` to `/api/auth/login` (OAuth2 form). User info is persisted to `localStorage`.

**Role-based UI:** Use `auth.isAdmin`, `auth.canUpload`, `auth.canEdit`, `auth.canDelete` computed properties from the auth store — do not check `auth.role` directly in templates.

**Routing:** `DashboardView.vue` is the layout shell (NavBar + `<router-view>`). All protected routes are children of the `/` route with `meta: { requiresAuth: true }`. Admin route also has `meta: { requiresAdmin: true }`.

## Developer Workflows

**Start everything:**
```bash
docker compose up --build
```
Frontend: http://localhost:8080 | API docs: http://localhost:8000/docs | Default admin: `admin` / `Admin1234!`

**Backend-only (local dev):** Requires a running PostgreSQL and `.env` set with `DATABASE_URL` pointing to `localhost`. Run from `backend/`:
```bash
uvicorn app.main:app --reload --port 8000
```

**Schema migrations:** Run inside the `backend` container or locally from `backend/`:
```bash
alembic upgrade head       # apply
alembic revision --autogenerate -m "description"  # generate new
```
Alembic reads `DATABASE_URL` from the environment — it does **not** use `alembic.ini`'s `sqlalchemy.url` directly.

**Seed admin:** `python seed.py` (also runs automatically on every container start via `CMD` in `Dockerfile`).

**Drop a test DICOM file:** Copy any `.dcm` file into `data/hot_folder/` (or the Docker volume mount) — the watcher picks it up within ~2 seconds.

## Key File Locations

| Concern | File |
|---|---|
| App startup & background services | `backend/app/main.py` |
| All env/config | `.env` + `backend/app/config.py` |
| Ingestion pipeline entry | `backend/app/services/worker.py:process_dicom_file` |
| DICOM metadata extraction | `backend/app/services/dicom_parser.py:parse_metadata` |
| Role-checking dependencies | `backend/app/core/dependencies.py` |
| JWT logic | `backend/app/core/security.py` |
| Axios + token refresh | `frontend/src/api/axios.js` |
| Auth Pinia store | `frontend/src/stores/auth.js` |
