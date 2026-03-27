# Backend Documentation — DICOM Management System

## Overview

The backend is a **FastAPI** (Python 3.11) application that exposes a REST API on port **8000** and a DICOM C-STORE SCP listener on port **11112**. It manages the full lifecycle of DICOM files — from network/file-system ingestion through metadata extraction, thumbnail generation, organized storage, and PostgreSQL persistence — while enforcing JWT-based role-based access control on every endpoint.

The backend runs as a Docker service (`backend`) and communicates with a `postgres` service. All configuration is read from a single `.env` file at the repo root via `pydantic-settings`.

---

## Table of Contents

1. [Project Structure](#project-structure)
2. [Configuration — `app/config.py`](#configuration)
3. [Application Entry Point — `app/main.py`](#application-entry-point)
4. [Database — `app/database.py`](#database)
5. [Data Models — `app/models/`](#data-models)
6. [Core Utilities — `app/core/`](#core-utilities)
7. [Services — `app/services/`](#services)
8. [API Routers — `app/routers/`](#api-routers)
9. [Seed Script — `seed.py`](#seed-script)
10. [DICOM Ingestion Pipeline](#dicom-ingestion-pipeline)
11. [Role-Based Access Control](#role-based-access-control)
12. [Dependencies & Requirements](#dependencies--requirements)

---

## Project Structure

```
backend/
├── alembic.ini
├── Dockerfile
├── requirements.txt
├── seed.py                        # Admin user seeder
├── alembic/
│   ├── env.py
│   └── versions/
│       └── 0001_initial.py
└── app/
    ├── __init__.py
    ├── config.py                  # Settings loaded from .env
    ├── database.py                # Engine, session factory, table creation
    ├── main.py                    # FastAPI app, lifespan, router registration
    ├── core/
    │   ├── __init__.py
    │   ├── dependencies.py        # FastAPI auth/RBAC dependencies
    │   └── security.py            # JWT and password utilities
    ├── models/
    │   ├── __init__.py            # Re-exports all models
    │   ├── user.py
    │   ├── patient.py
    │   ├── study.py
    │   ├── series.py
    │   └── instance.py
    ├── routers/
    │   ├── __init__.py
    │   ├── auth.py
    │   ├── users.py
    │   ├── patients.py
    │   ├── studies.py
    │   ├── series.py
    │   └── instances.py
    └── services/
        ├── __init__.py
        ├── dicom_listener.py      # C-STORE SCP (pynetdicom)
        ├── dicom_parser.py        # DICOM metadata extraction (pydicom)
        ├── thumbnail.py           # PNG thumbnail generation (Pillow)
        ├── watcher.py             # Hot folder file watcher (watchdog)
        └── worker.py              # Background ingestion worker
```

---

## Configuration

**File:** `app/config.py`

### `Settings` (class)

Inherits from `pydantic_settings.BaseSettings`. All fields are read from environment variables (or `.env`). Provides a single source of truth for all runtime configuration.

| Field                         | Type  | Default                  | Description                                       |
| ----------------------------- | ----- | ------------------------ | ------------------------------------------------- |
| `database_url`                | `str` | —                        | PostgreSQL connection string                      |
| `secret_key`                  | `str` | —                        | JWT signing key                                   |
| `access_token_expire_minutes` | `int` | `60`                     | Access token TTL (minutes)                        |
| `refresh_token_expire_days`   | `int` | `7`                      | Refresh token TTL (days)                          |
| `admin_username`              | `str` | `"admin"`                | Default admin username for seeding                |
| `admin_email`                 | `str` | `"admin@hospital.local"` | Default admin email                               |
| `admin_password`              | `str` | `"Admin1234!"`           | Default admin password                            |
| `dicom_ae_title`              | `str` | `"DICOM_MGR"`            | AE title for the C-STORE SCP                      |
| `dicom_port`                  | `int` | `11112`                  | Port for the DICOM listener                       |
| `hot_folder`                  | `str` | `"/data/hot_folder"`     | Directory watched for dropped `.dcm` files        |
| `dicom_incoming`              | `str` | `"/data/dicom_incoming"` | Temporary landing zone for C-STORE received files |
| `dicom_store`                 | `str` | `"/data/dicom_store"`    | Organized permanent storage root                  |
| `thumbnail_dir`               | `str` | `"/data/thumbnails"`     | Directory for generated PNG thumbnails            |

### `get_settings()` (function)

```python
def get_settings() -> Settings
```

Returns a cached `Settings` instance (using `@lru_cache`). Import and call this wherever settings are needed to avoid re-parsing the environment on every access.

---

## Application Entry Point

**File:** `app/main.py`

### `lifespan(app)` (async context manager)

Manages the full startup and shutdown sequence of the application:

**Startup sequence:**

1. Calls `create_db_and_tables()` to ensure all ORM-defined tables exist.
2. Calls `seed_admin()` to create the default admin user if none exists.
3. Calls `start_worker(dicom_queue, settings)` — launches the background ingestion worker.
4. Calls `start_watcher(settings.hot_folder, dicom_queue)` — starts the hot-folder file watcher.
5. Calls `start_dicom_listener(...)` — starts the DICOM C-STORE SCP.

**Shutdown:** Logs shutdown and allows daemon threads to exit naturally.

### `dicom_queue` (module-level)

```python
dicom_queue: queue.Queue = queue.Queue()
```

The shared `queue.Queue` instance that feeds both the hot-folder watcher and the DICOM listener into the single worker thread. This is the central handoff point for the entire ingestion pipeline.

### `app` (FastAPI instance)

The top-level FastAPI application. CORS middleware is applied with `allow_origins=["*"]` (intended to be tightened in production). All six routers are registered via `app.include_router(...)`.

### `GET /health`

Returns `{"status": "ok"}`. No authentication required. Used for Docker health checks.

---

## Database

**File:** `app/database.py`

### `engine`

A SQLAlchemy engine created from `settings.database_url` with `pool_pre_ping=True` to handle stale connections automatically.

### `create_db_and_tables()` (function)

```python
def create_db_and_tables() -> None
```

Calls `SQLModel.metadata.create_all(engine)` to create all tables declared via SQLModel if they do not already exist. Idempotent — safe to call on every startup.

### `get_session()` (generator function / FastAPI dependency)

```python
def get_session() -> Generator[Session, None, None]
```

A FastAPI dependency that yields an open `Session` for the duration of a request and ensures it is closed afterwards. Always inject this via `Depends(get_session)` in router endpoints.

---

## Data Models

**Directory:** `app/models/`

All models are defined using **SQLModel**, combining SQLAlchemy table definitions with Pydantic validation schemas. The `app/models/__init__.py` re-exports every model and schema so routers always import from `app.models`.

### Data Hierarchy

```
Patient (1) ──< Study (1) ──< Series (1) ──< Instance
```

---

### `Patient` — `app/models/patient.py`

ORM table `patients`. Represents a single patient identity sourced from DICOM tags.

| Field          | Type           | DICOM Tag     | Notes                               |
| -------------- | -------------- | ------------- | ----------------------------------- |
| `id`           | `int`          | —             | Primary key                         |
| `patient_id`   | `str`          | `(0010,0020)` | Unique, indexed                     |
| `patient_name` | `str \| None`  | `(0010,0010)` |                                     |
| `birth_date`   | `date \| None` | `(0010,0030)` |                                     |
| `sex`          | `str \| None`  | `(0010,0040)` |                                     |
| `notes`        | `str \| None`  | —             | Custom notes field (max 2000 chars) |
| `created_at`   | `datetime`     | —             | Auto-set on insert                  |

**Relationship:** `studies` → `List[Study]`

**Schema:** `PatientRead` — used for all patient API responses. `PatientCreate` — request body for `POST /patients/` (fields: `patient_id` required; `patient_name`, `birth_date`, `sex`, `notes` optional). `PatientUpdate` — request body for `PATCH /patients/{id}` (all fields optional; only provided fields are updated).

---

### `Study` — `app/models/study.py`

ORM table `studies`. Represents a DICOM study (imaging encounter).

| Field                 | Type           | DICOM Tag     | Notes                               |
| --------------------- | -------------- | ------------- | ----------------------------------- |
| `id`                  | `int`          | —             | Primary key                         |
| `patient_id`          | `int \| None`  | —             | FK → `patients.id`, indexed         |
| `study_instance_uid`  | `str`          | `(0020,000D)` | Unique, indexed                     |
| `study_date`          | `date \| None` | `(0008,0020)` |                                     |
| `study_time`          | `str \| None`  | `(0008,0030)` |                                     |
| `study_description`   | `str \| None`  | `(0008,1030)` |                                     |
| `referring_physician` | `str \| None`  | `(0008,0090)` |                                     |
| `notes`               | `str \| None`  | —             | Custom notes field (max 2000 chars) |
| `is_deleted`          | `bool`         | —             | Soft-delete flag; default `False`   |
| `created_at`          | `datetime`     | —             | Auto-set on insert                  |

**Relationships:** `patient` → `Patient`, `series_list` → `List[Series]`

**Schemas:**

- `StudyRead` — API response shape. Includes nested `patient` field (optional `PatientRead`) for displaying patient information without additional queries.
- `StudyUpdate` — Partial update payload. Only `study_description`, `referring_physician`, and `notes` are mutable via the API.

---

### `Series` — `app/models/series.py`

ORM table `series`. Represents a DICOM series within a study.

| Field                 | Type           | DICOM Tag     | Notes                      |
| --------------------- | -------------- | ------------- | -------------------------- |
| `id`                  | `int`          | —             | Primary key                |
| `study_id`            | `int \| None`  | —             | FK → `studies.id`, indexed |
| `series_instance_uid` | `str`          | `(0020,000E)` | Unique, indexed            |
| `modality`            | `str \| None`  | `(0008,0060)` | e.g. `CT`, `MR`, `DX`      |
| `series_number`       | `int \| None`  | `(0020,0011)` |                            |
| `series_description`  | `str \| None`  | `(0008,103E)` |                            |
| `series_date`         | `date \| None` | `(0008,0021)` |                            |
| `created_at`          | `datetime`     | —             | Auto-set on insert         |

**Relationships:** `study` → `Study`, `instances` → `List[Instance]`

**Schema:** `SeriesRead` — API response shape.

---

### `Instance` — `app/models/instance.py`

ORM table `instances`. Represents a single DICOM SOP instance (one `.dcm` file).

| Field              | Type            | DICOM Tag     | Notes                                                  |
| ------------------ | --------------- | ------------- | ------------------------------------------------------ |
| `id`               | `int`           | —             | Primary key                                            |
| `series_id`        | `int \| None`   | —             | FK → `series.id`, indexed                              |
| `sop_instance_uid` | `str`           | `(0008,0018)` | Unique, indexed                                        |
| `sop_class_uid`    | `str \| None`   | `(0008,0016)` |                                                        |
| `instance_number`  | `int \| None`   | `(0020,0013)` |                                                        |
| `rows`             | `int \| None`   | `(0028,0010)` | Image height in pixels                                 |
| `columns`          | `int \| None`   | `(0028,0011)` | Image width in pixels                                  |
| `window_center`    | `float \| None` | `(0028,1050)` | Windowing for display                                  |
| `window_width`     | `float \| None` | `(0028,1051)` | Windowing for display                                  |
| `file_path`        | `str`           | —             | Absolute container path to `.dcm` file                 |
| `thumbnail_path`   | `str \| None`   | —             | Absolute container path to PNG (nullable for SR/KO/PR) |
| `created_at`       | `datetime`      | —             | Auto-set on insert                                     |

**Relationship:** `series` → `Series`

**Schema:** `InstanceRead` — API response shape.

---

### `User` — `app/models/user.py`

ORM table `users`. Represents a system user with an assigned role.

| Field             | Type       | Notes                                              |
| ----------------- | ---------- | -------------------------------------------------- |
| `id`              | `int`      | Primary key                                        |
| `username`        | `str`      | Unique, indexed                                    |
| `email`           | `str`      | Unique, indexed                                    |
| `role`            | `UserRole` | Enum; default `viewer`                             |
| `is_active`       | `bool`     | Default `True`; inactive users cannot authenticate |
| `hashed_password` | `str`      | bcrypt hash                                        |
| `created_at`      | `datetime` | Auto-set                                           |
| `updated_at`      | `datetime` | Updated manually on `PUT /users/{id}`              |

### `UserRole` (enum)

```python
class UserRole(str, enum.Enum):
    admin              = "admin"
    radiologist        = "radiologist"
    technician         = "technician"
    referring_physician = "referring_physician"
    viewer             = "viewer"
```

**Schemas:**

- `UserCreate` — registration payload (includes `password`).
- `UserRead` — API response (excludes `hashed_password`).
- `UserUpdate` — partial update payload for admin-managed edits.

---

## Core Utilities

**Directory:** `app/core/`

---

### `app/core/security.py`

Provides all password hashing and JWT token utilities.

#### `hash_password(plain_password)` → `str`

Hashes a plain-text password using **bcrypt** via `passlib`. Always call this before persisting a password.

#### `verify_password(plain_password, hashed_password)` → `bool`

Verifies a plain-text password against a stored bcrypt hash. Used in the login endpoint.

#### `create_access_token(data)` → `str`

Creates a short-lived JWT access token (HS256). Sets `type: "access"` in the payload and expires after `settings.access_token_expire_minutes`. The `data` dict should contain `sub` (user ID as string), `role`, and `username`.

#### `create_refresh_token(data)` → `str`

Creates a long-lived JWT refresh token (HS256). Sets `type: "refresh"` and expires after `settings.refresh_token_expire_days`. Same payload structure as the access token.

#### `decode_token(token)` → `dict | None`

Decodes and validates a JWT token. Returns the payload dict on success, or `None` on any error (expired, invalid signature, malformed). Callers must check the `type` field to distinguish access from refresh tokens.

---

### `app/core/dependencies.py`

FastAPI dependency functions used to enforce authentication and RBAC across all protected endpoints.

#### `get_current_user(token, session)` → `User`

The primary authentication dependency. Validates the Bearer token using `decode_token`, checks `type == "access"`, resolves the `sub` claim to a `User` row, and ensures the user is active. Raises `HTTP 401` on any failure.

#### `require_roles(*roles)` → dependency factory

Returns a FastAPI dependency function that enforces the authenticated user has one of the given `UserRole` values. Raises `HTTP 403` otherwise. Use for arbitrary role combinations.

```python
# Example usage in a router:
Depends(require_roles(UserRole.admin, UserRole.radiologist))
```

#### `require_admin(current_user)` → `User`

Shortcut dependency — allows only `UserRole.admin`. Raises `HTTP 403` otherwise.

#### `require_uploader(current_user)` → `User`

Shortcut dependency — allows `admin`, `radiologist`, `technician`. Intended for upload-related endpoints.

#### `require_editor(current_user)` → `User`

Shortcut dependency — allows `admin`, `radiologist`. Used for study metadata edits.

#### `require_soft_delete(current_user)` → `User`

Shortcut dependency — allows `admin`, `radiologist`. Used for soft-delete operations.

---

## Services

**Directory:** `app/services/`

Services are background modules that handle all non-HTTP work. They communicate with each other only through the shared `queue.Queue` defined in `main.py`.

---

### `app/services/dicom_parser.py`

Extracts structured metadata from a `pydicom.FileDataset` object and returns a flat `dict` compatible with all four ORM model schemas.

#### Helper functions (module-private)

| Function                 | Purpose                                                                                     |
| ------------------------ | ------------------------------------------------------------------------------------------- |
| `_safe_str(tag_value)`   | Converts a pydicom tag value to a stripped string, or `None`                                |
| `_safe_int(tag_value)`   | Converts to `int` or `None` on failure                                                      |
| `_safe_float(tag_value)` | Converts to `float` or `None`; handles multi-value DS sequences by taking the first element |
| `_safe_date(tag_value)`  | Converts a DICOM 8-digit date string to `"YYYY-MM-DD"` format, or `None`                    |

#### `parse_metadata(ds)` → `dict`

```python
def parse_metadata(ds: pydicom.FileDataset) -> dict
```

Parses a fully-loaded pydicom dataset. Returns a flat dictionary with the following keys:

- **Patient:** `patient_id`, `patient_name`, `birth_date`, `sex`
- **Study:** `study_instance_uid`, `study_date`, `study_time`, `study_description`, `referring_physician`, `notes`
- **Series:** `series_instance_uid`, `modality`, `series_number`, `series_description`, `series_date`
- **Instance:** `sop_instance_uid`, `sop_class_uid`, `instance_number`, `rows`, `columns`, `window_center`, `window_width`

All values use the safe helper functions and will be `None` if the tag is absent or unparseable.

---

### `app/services/thumbnail.py`

Generates a 256×256 grayscale PNG thumbnail from a DICOM file's pixel data.

#### `generate_thumbnail(dcm_path, thumbnail_dir)` → `str | None`

```python
def generate_thumbnail(dcm_path: str, thumbnail_dir: str) -> Optional[str]
```

Processing steps:

1. Reads the DICOM file with `pydicom`.
2. Returns `None` immediately if the dataset has no `pixel_array` (e.g. SR, KO, PR objects).
3. For multi-frame datasets, selects the middle frame.
4. Applies window/level from `WindowCenter`/`WindowWidth` tags if available; falls back to min/max normalization.
5. Normalizes the pixel data to 8-bit (0–255).
6. Creates a grayscale `PIL.Image`, resizes to `THUMBNAIL_SIZE` (256×256) using Lanczos resampling.
7. Saves the image as `{thumbnail_dir}/{sop_instance_uid}.png`.

Returns the absolute path string to the saved PNG, or `None` if any step fails.

**Constant:** `THUMBNAIL_SIZE = (256, 256)`

---

### `app/services/dicom_listener.py`

Runs a **DICOM C-STORE SCP** using `pynetdicom` to receive DICOM files sent over the network from imaging equipment.

#### `_build_handler(incoming_dir, file_queue)` → `callable`

Factory that returns a `EVT_C_STORE` handler function. When triggered, the handler:

1. Saves the received encoded DICOM dataset to `incoming_dir/{uuid4()}.dcm`.
2. Puts the file path onto `file_queue`.
3. Returns DICOM status `0x0000` (Success) or `0xC001` (Failure) on error.

#### `start_dicom_listener(ae_title, port, incoming_dir, file_queue)` → `None`

```python
def start_dicom_listener(
    ae_title: str,
    port: int,
    incoming_dir: str,
    file_queue: queue.Queue,
) -> None
```

Starts a `pynetdicom` AE server in a background **daemon thread** named `"DicomListener"`. The server:

- Accepts all standard DICOM storage SOP classes with all transfer syntaxes (`AllStoragePresentationContexts`).
- Listens on `0.0.0.0:{port}` (default: `11112`).
- Blocks inside the daemon thread (`block=True`).

---

### `app/services/watcher.py`

Monitors the **hot folder** directory for new `.dcm` files dropped by users or automated systems.

#### `_wait_for_stable(path, wait, polls)` → `bool`

Polls the file's size every `wait` seconds (default `2.0 s`) until it has remained unchanged for `polls` consecutive checks (default `3`). Returns `True` when stable (or after 20 polls as a fallback), `False` if the file disappears. Prevents processing partially-written files.

#### `DicomEventHandler` (class)

Extends `watchdog.FileSystemEventHandler`.

- **`on_created(event)`** — Triggered by watchdog on file creation. Ignores directories and non-`.dcm` files. Spawns a short-lived daemon thread that calls `_wait_for_stable` and, if the file is stable, puts the path onto the queue.

#### `start_watcher(hot_folder, file_queue)` → `Observer`

```python
def start_watcher(hot_folder: str, file_queue: queue.Queue) -> Observer
```

Creates the hot folder if absent, schedules a `DicomEventHandler` on it (non-recursive), starts the `watchdog.Observer`, and returns it. The observer runs in its own daemon threads.

---

### `app/services/worker.py`

The single authoritative ingestion function and its managing thread. All DICOM file processing flows through here.

#### `_parse_date(date_str)` → `date | None`

Module-private helper. Parses a `"YYYY-MM-DD"` string (as returned by `dicom_parser._safe_date`) into a Python `datetime.date` object.

#### `process_dicom_file(filepath, settings)` → `None`

```python
def process_dicom_file(filepath: str, settings: Settings) -> None
```

The **complete ingestion pipeline** for a single DICOM file:

1. **Read** — Loads the file with `pydicom.dcmread(filepath, force=True)`. Logs and returns early on read failure.
2. **Parse** — Calls `dicom_parser.parse_metadata(ds)` to extract all metadata.
3. **Thumbnail** — Calls `thumbnail.generate_thumbnail(filepath, settings.thumbnail_dir)`. Stores the resulting path (or `None`).
4. **Organize** — Computes `dest_path = {dicom_store}/{PatientID}/{StudyDate}/{SeriesUID}/{SopInstanceUID}.dcm` and moves the file using `shutil.move`. Falls back to the original path if the move fails.
5. **DB upsert** (inside a single `Session`):
   - **Patient** — look up by `patient_id`; create if absent.
   - **Study** — look up by `study_instance_uid`; create if absent.
   - **Series** — look up by `series_instance_uid`; create if absent.
   - **Instance** — look up by `sop_instance_uid`; create if absent (skips duplicate SOPs).
   - Commits the transaction after all four levels are resolved.

#### `start_worker(file_queue, settings)` → `None`

```python
def start_worker(file_queue: queue.Queue, settings: Settings) -> None
```

Starts a background **daemon thread** named `"DicomWorker"` that loops forever, pulling file paths from `file_queue` and calling `process_dicom_file`. Catches and logs all unhandled exceptions so the worker never crashes. Calls `file_queue.task_done()` after each item regardless of success or failure.

---

## API Routers

**Directory:** `app/routers/`

All routers require a valid JWT Bearer token (via `get_current_user`) unless otherwise noted. Routes are registered under the `/api` proxy path by Nginx in production.

---

### `app/routers/auth.py` — prefix `/auth`

| Method | Path            | Auth                   | Description                                                                                                  |
| ------ | --------------- | ---------------------- | ------------------------------------------------------------------------------------------------------------ |
| `POST` | `/auth/login`   | None                   | Authenticate with `application/x-www-form-urlencoded` credentials. Returns `access_token` + `refresh_token`. |
| `POST` | `/auth/refresh` | None                   | Exchange a valid refresh token for a new token pair.                                                         |
| `GET`  | `/auth/me`      | Any authenticated user | Returns the current user's id, username, email, role, and active status.                                     |

**Token payload structure:** `{ "sub": "<user_id>", "role": "<role>", "username": "<username>", "type": "access"|"refresh", "exp": <timestamp> }`

---

### `app/routers/users.py` — prefix `/users`

All endpoints require `admin` role.

| Method   | Path               | Description                                                      |
| -------- | ------------------ | ---------------------------------------------------------------- |
| `GET`    | `/users/`          | List all users.                                                  |
| `POST`   | `/users/`          | Create a new user. Returns `409` on duplicate username/email.    |
| `GET`    | `/users/{user_id}` | Fetch a single user by ID.                                       |
| `PUT`    | `/users/{user_id}` | Update user fields (username, email, role, is_active, password). |
| `DELETE` | `/users/{user_id}` | Delete a user. Cannot delete own account.                        |

---

### `app/routers/patients.py` — prefix `/patients`

| Method  | Path                             | Required Role          | Description                                                                                                         |
| ------- | -------------------------------- | ---------------------- | ------------------------------------------------------------------------------------------------------------------- |
| `GET`   | `/patients/`                     | Any authenticated      | List patients with optional partial-match filters (`name`, `patient_id`, `skip`, `limit`).                          |
| `POST`  | `/patients/`                     | `admin`, `radiologist` | Create a new patient record. Returns 409 if `patient_id` already exists. Body: `PatientCreate`.                     |
| `GET`   | `/patients/{patient_id}`         | Any authenticated      | Fetch a single patient by DB ID.                                                                                    |
| `PATCH` | `/patients/{patient_id}`         | `admin`, `radiologist` | Update patient information (notes, name, birth_date, sex). Only provided fields are updated. Body: `PatientUpdate`. |
| `GET`   | `/patients/{patient_id}/studies` | Any authenticated      | List all non-deleted studies for a patient (`skip`, `limit`).                                                       |

---

### `app/routers/studies.py` — prefix `/studies`

| Method   | Path                           | Required Role          | Description                                                                                                                                                                                                               |
| -------- | ------------------------------ | ---------------------- | ------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------- |
| `GET`    | `/studies/`                    | Any authenticated      | List studies (excludes soft-deleted). Supports filters: `patient_id`, `modality`, `date_from`, `date_to`, `description`, `skip`, `limit`. Modality filter joins to `Series`. Includes nested patient data for each study. |
| `GET`    | `/studies/{study_id}`          | Any authenticated      | Fetch a single non-deleted study. Includes nested patient data.                                                                                                                                                           |
| `PUT`    | `/studies/{study_id}`          | `admin`, `radiologist` | Edit `study_description`, `referring_physician`, `notes`.                                                                                                                                                                 |
| `DELETE` | `/studies/{study_id}`          | `admin`, `radiologist` | Soft-delete (sets `is_deleted=True`).                                                                                                                                                                                     |
| `DELETE` | `/studies/{study_id}/hard`     | `admin` only           | Hard-delete: removes all `.dcm` and thumbnail files from disk, then deletes all Instance, Series, and Study rows.                                                                                                         |
| `GET`    | `/studies/{study_id}/download` | Any authenticated      | Streams all `.dcm` files for the study as a ZIP archive.                                                                                                                                                                  |

---

### `app/routers/series.py` — prefix `/series`

All endpoints require any authenticated user.

| Method | Path                  | Query Params                            | Description                        |
| ------ | --------------------- | --------------------------------------- | ---------------------------------- |
| `GET`  | `/series/`            | `study_id`, `modality`, `skip`, `limit` | List series with optional filters. |
| `GET`  | `/series/{series_id}` | —                                       | Fetch a single series by DB ID.    |

---

### `app/routers/instances.py` — prefix `/instances`

All endpoints require any authenticated user.

| Method | Path                                 | Description                                                                                          |
| ------ | ------------------------------------ | ---------------------------------------------------------------------------------------------------- |
| `GET`  | `/instances/`                        | List instances, optionally filtered by `series_id`. Ordered by `instance_number`.                    |
| `GET`  | `/instances/{instance_id}`           | Fetch a single instance by DB ID.                                                                    |
| `GET`  | `/instances/{instance_id}/thumbnail` | Serve the PNG thumbnail as `image/png`. Returns `404` if no thumbnail exists or the file is missing. |
| `GET`  | `/instances/{instance_id}/download`  | Download the raw `.dcm` file as `application/dicom` with a `Content-Disposition: attachment` header. |

---

## Seed Script

**File:** `seed.py`

### `seed_admin()` → `None`

Checks whether any user with `role == UserRole.admin` exists in the database. If none is found, creates one using credentials from `Settings` (`admin_username`, `admin_email`, `admin_password`). The password is hashed with `hash_password` before persistence.

This function is called automatically on every container start (via `lifespan` in `main.py`) and can also be run standalone:

```bash
python seed.py
```

---

## DICOM Ingestion Pipeline

Two independent entry points feed a single shared `queue.Queue`, which is consumed by one worker thread.

```
[Imaging Machine via network]
  └── C-STORE → dicom_listener.py ──┐
                                     │
[File dropped in hot_folder/]        ├──→ queue.Queue → worker.py:process_dicom_file
  └── watcher.py ────────────────────┘         │
                                               ├── dicom_parser.py   (metadata extraction)
                                               ├── thumbnail.py      (PNG generation)
                                               ├── shutil.move       (organized storage)
                                               └── DB upsert         (Patient→Study→Series→Instance)
```

### File Storage Layout

```
/data/dicom_store/
└── {PatientID}/
    └── {StudyDateYYYYMMDD}/
        └── {SeriesInstanceUID}/
            └── {SOPInstanceUID}.dcm

/data/thumbnails/
└── {SOPInstanceUID}.png
```

---

## Role-Based Access Control

| Role                  | List/View | Edit Study | Soft Delete | Hard Delete | Manage Users |
| --------------------- | --------- | ---------- | ----------- | ----------- | ------------ |
| `admin`               | ✅        | ✅         | ✅          | ✅          | ✅           |
| `radiologist`         | ✅        | ✅         | ✅          | ❌          | ❌           |
| `technician`          | ✅        | ❌         | ❌          | ❌          | ❌           |
| `referring_physician` | ✅        | ❌         | ❌          | ❌          | ❌           |
| `viewer`              | ✅        | ❌         | ❌          | ❌          | ❌           |

Upload access (feeding the ingestion queue via C-STORE or hot folder) is a service-level concern not gated by the HTTP API. The DICOM listener and watcher accept all incoming files.

---

## Dependencies & Requirements

Key Python packages used by the backend:

| Package                     | Purpose                                 |
| --------------------------- | --------------------------------------- |
| `fastapi`                   | Web framework and dependency injection  |
| `uvicorn`                   | ASGI server                             |
| `sqlmodel`                  | ORM (SQLAlchemy 2 + Pydantic)           |
| `pydantic-settings`         | `Settings` class loading from `.env`    |
| `python-jose[cryptography]` | JWT encoding/decoding (HS256)           |
| `passlib[bcrypt]`           | Password hashing                        |
| `pydicom`                   | Reading DICOM files                     |
| `pynetdicom`                | DICOM C-STORE SCP network listener      |
| `Pillow`                    | PNG thumbnail generation                |
| `numpy`                     | Pixel array manipulation for thumbnails |
| `watchdog`                  | Hot folder file system monitoring       |
| `alembic`                   | Database schema migrations              |
| `psycopg2-binary`           | PostgreSQL driver                       |

Full version constraints are specified in `backend/requirements.txt`.
