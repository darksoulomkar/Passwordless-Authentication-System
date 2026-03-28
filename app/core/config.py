from pydantic_settings import BaseSettings
from functools import lru_cache
import os


class Settings(BaseSettings):
    """Application configuration settings."""
    
    # Database
    DATABASE_URL: str = "sqlite:///./auth.db"
    
    # Security
    SECRET_KEY: str = "your-secret-key-here-change-in-production"
    ALGORITHM: str = "HS256"
    ACCESS_TOKEN_EXPIRE_MINUTES: int = 30
    
    # Facial Recognition
    FACE_RECOGNITION_THRESHOLD: float = 0.60  # Strict mode for signup (will use 0.90 for login in code)
    FACE_RECOGNITION_MODEL_PATH: str = "/path/to/model"
    
    # Bluetooth
    BLUETOOTH_DEVICE_TIMEOUT: int = 30
    
    # USB/Pendrive
    PENDRIVE_KEY_SIZE: int = 32
    PENDRIVE_MOUNT_POINT: str = "/mnt/usb"
    PENDRIVE_KEY_FILENAME: str = "auth_key.bin"
    
    class Config:
        env_file = ".env"
        case_sensitive = True


@lru_cache()
def get_settings() -> Settings:
    """Get cached settings instance."""
    return Settings()
