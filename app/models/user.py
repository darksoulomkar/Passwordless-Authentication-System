from sqlalchemy import Column, String, Integer, Boolean, DateTime, LargeBinary, ForeignKey, Text
from sqlalchemy.orm import relationship
from app.db.base import BaseModel
from datetime import datetime


class User(BaseModel):
    """User model for passwordless authentication."""
    __tablename__ = "users"
    
    id = Column(Integer, primary_key=True, index=True)
    username = Column(String(255), unique=True, nullable=False, index=True)
    email = Column(String(255), unique=True, nullable=False, index=True)
    is_active = Column(Boolean, default=True)
    
    # Relationships
    pendrive_key = relationship("PendriveKey", back_populates="user", uselist=False, cascade="all, delete-orphan")
    bluetooth_devices = relationship("BluetoothDevice", back_populates="user", cascade="all, delete-orphan")
    mobile_devices = relationship("MobileDevice", back_populates="user", cascade="all, delete-orphan")
    facial_features = relationship("FacialFeature", back_populates="user", uselist=False, cascade="all, delete-orphan")
    login_sessions = relationship("LoginSession", back_populates="user", cascade="all, delete-orphan")


class PendriveKey(BaseModel):
    """Pendrive-based encryption key for first factor authentication."""
    __tablename__ = "pendrive_keys"
    
    id = Column(Integer, primary_key=True, index=True)
    user_id = Column(Integer, ForeignKey("users.id"), nullable=False, unique=True)
    key_hash = Column(String(512), nullable=False)  # SHA-512 hash of the key
    key_salt = Column(String(128), nullable=False)
    is_verified = Column(Boolean, default=False)
    last_verified_at = Column(DateTime, nullable=True)
    
    # Relationship
    user = relationship("User", back_populates="pendrive_key")


class BluetoothDevice(BaseModel):
    """Bluetooth hardware token registration for second factor."""
    __tablename__ = "bluetooth_devices"
    
    id = Column(Integer, primary_key=True, index=True)
    user_id = Column(Integer, ForeignKey("users.id"), nullable=False)
    device_name = Column(String(255), nullable=False)
    device_address = Column(String(17), nullable=False, unique=True)  # MAC address format
    device_fingerprint = Column(String(512), nullable=False)  # Device unique identifier
    is_primary = Column(Boolean, default=False)
    is_verified = Column(Boolean, default=False)
    last_verified_at = Column(DateTime, nullable=True)
    
    # Relationship
    user = relationship("User", back_populates="bluetooth_devices")


class MobileDevice(BaseModel):
    """Registered mobile device for alternative second factor."""
    __tablename__ = "mobile_devices"
    
    id = Column(Integer, primary_key=True, index=True)
    user_id = Column(Integer, ForeignKey("users.id"), nullable=False)
    device_id = Column(String(255), nullable=False, unique=True)
    device_name = Column(String(255), nullable=False)
    device_type = Column(String(50), nullable=False)  # iOS, Android, etc.
    device_token = Column(String(512), nullable=False)  # Push notification token
    is_primary = Column(Boolean, default=False)
    is_verified = Column(Boolean, default=False)
    last_verified_at = Column(DateTime, nullable=True)
    
    # Relationship
    user = relationship("User", back_populates="mobile_devices")


class FacialFeature(BaseModel):
    """Facial biometric data for third factor authentication."""
    __tablename__ = "facial_features"
    
    id = Column(Integer, primary_key=True, index=True)
    user_id = Column(Integer, ForeignKey("users.id"), nullable=False, unique=True)
    feature_vector = Column(LargeBinary, nullable=False)  # 128-dimensional face encoding
    reference_image_path = Column(String(512), nullable=True)
    is_verified = Column(Boolean, default=False)
    last_verified_at = Column(DateTime, nullable=True)
    capture_count = Column(Integer, default=0)
    
    # Relationship
    user = relationship("User", back_populates="facial_features")


class LoginSession(BaseModel):
    """Active login session tracking with pendrive monitoring."""
    __tablename__ = "login_sessions"
    
    id = Column(Integer, primary_key=True, index=True)
    user_id = Column(Integer, ForeignKey("users.id"), nullable=False)
    session_token = Column(String(512), nullable=False, unique=True, index=True)
    
    # Login step tracking
    pendrive_verified = Column(Boolean, default=False)
    bluetooth_verified = Column(Boolean, default=False)
    facial_verified = Column(Boolean, default=False)
    
    # Pendrive monitoring
    pendrive_path = Column(String(512), nullable=True)  # Path to mounted pendrive
    pendrive_last_checked_at = Column(DateTime, nullable=True)
    
    # Session timing
    created_at = Column(DateTime, default=datetime.now, nullable=False)
    last_activity_at = Column(DateTime, default=datetime.now, nullable=False)
    is_active = Column(Boolean, default=True)
    
    # Relationship
    user = relationship("User", back_populates="login_sessions")
