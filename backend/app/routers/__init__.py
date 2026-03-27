from .auth import router as auth_router
from .users import router as users_router
from .patients import router as patients_router
from .studies import router as studies_router
from .series import router as series_router
from .instances import router as instances_router
from .notes import router as notes_router

__all__ = [
    "auth_router",
    "users_router",
    "patients_router",
    "studies_router",
    "series_router",
    "instances_router",
    "notes_router",
]
