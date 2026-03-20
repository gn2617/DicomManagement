from pydantic_settings import BaseSettings
from functools import lru_cache


class Settings(BaseSettings):
    # Database
    database_url: str

    # Security
    secret_key: str
    access_token_expire_minutes: int = 60
    refresh_token_expire_days: int = 7

    # Seed Admin
    admin_username: str = "admin"
    admin_email: str = "admin@hospital.local"
    admin_password: str = "Admin1234!"

    # DICOM Listener
    dicom_ae_title: str = "DICOM_MGR"
    dicom_port: int = 11112

    # File Paths
    hot_folder: str = "/data/hot_folder"
    dicom_incoming: str = "/data/dicom_incoming"
    dicom_store: str = "/data/dicom_store"
    thumbnail_dir: str = "/data/thumbnails"

    class Config:
        env_file = ".env"
        env_file_encoding = "utf-8"


@lru_cache()
def get_settings() -> Settings:
    return Settings()
