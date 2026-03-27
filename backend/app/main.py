"""
main.py
FastAPI application entry point.
Starts the DICOM listener, hot folder watcher, and worker on startup.
"""
import queue
import logging
from contextlib import asynccontextmanager

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from .config import get_settings
from .database import create_db_and_tables
from .routers import (
    auth_router,
    users_router,
    patients_router,
    studies_router,
    series_router,
    instances_router,
    notes_router,
)
from .services.dicom_listener import start_dicom_listener
from .services.watcher import start_watcher
from .services.worker import start_worker

logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s  %(levelname)-8s  %(name)s — %(message)s",
)
log = logging.getLogger(__name__)

settings = get_settings()

# Shared queue — both the hot folder watcher and the DICOM listener feed this
dicom_queue: queue.Queue = queue.Queue()


@asynccontextmanager
async def lifespan(app: FastAPI):
    # ── Startup ───────────────────────────────────────────────────────────
    log.info("Starting up DICOM Management System...")

    # Create DB tables (idempotent — only creates if missing)
    create_db_and_tables()
    log.info("Database tables verified.")

    # Seed admin user if not present
    import sys, os
    sys.path.insert(0, os.path.dirname(os.path.dirname(__file__)))
    from seed import seed_admin, seed_demo_data
    seed_admin()
    seed_demo_data()

    # Start background services
    start_worker(dicom_queue, settings)
    start_watcher(settings.hot_folder, dicom_queue)
    start_dicom_listener(
        ae_title=settings.dicom_ae_title,
        port=settings.dicom_port,
        incoming_dir=settings.dicom_incoming,
        file_queue=dicom_queue,
    )

    log.info("All background services started.")
    yield

    # ── Shutdown ──────────────────────────────────────────────────────────
    log.info("Shutting down DICOM Management System.")


app = FastAPI(
    title="DICOM Management System",
    version="1.0.0",
    description="Self-hosted DICOM image management with role-based access control.",
    lifespan=lifespan,
)

# Allow Vue dev server + production Nginx to call the API
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],   # tighten in production if needed
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# ── Register routers ──────────────────────────────────────────────────────
app.include_router(auth_router)
app.include_router(users_router)
app.include_router(patients_router)
app.include_router(studies_router)
app.include_router(series_router)
app.include_router(instances_router)
app.include_router(notes_router)


@app.get("/health", tags=["system"])
async def health():
    return {"status": "ok"}
