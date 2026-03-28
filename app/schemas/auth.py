from pydantic import BaseModel, EmailStr, Field
from typing import Optional
from datetime import datetime


# ======================== User Schemas ========================

class UserBase(BaseModel):
    username: str = Field(..., min_length=3, max_length=255)
    email: EmailStr


class UserCreate(UserBase):
    pass


class UserResponse(UserBase):
    id: int
    is_active: bool
    created_at: datetime
    updated_at: datetime
    
    class Config:
        from_attributes = True


# ======================== Authentication Schemas ========================

class SignupRequest(BaseModel):
    username: str = Field(..., min_length=3, max_length=255)
    email: EmailStr


class SignupStep1Response(BaseModel):
    success: bool
    message: str
    user_id: Optional[int] = None
    next_step: Optional[str] = None


class SignupStep2Request(BaseModel):
    user_id: int
    usb_path: Optional[str] = None


class SignupStep2Response(BaseModel):
    success: bool
    message: str
    user_id: Optional[int] = None
    next_step: Optional[str] = None


class SignupStep3Request(BaseModel):
    user_id: int
    device_address: str  # Bluetooth MAC address
    device_name: str


class SignupStep3Response(BaseModel):
    success: bool
    message: str
    user_id: Optional[int] = None
    device_id: Optional[str] = None
    next_step: Optional[str] = None


class SignupStep4Request(BaseModel):
    user_id: int
    image_path: Optional[str] = Field(None, description="Path to image file, or 0 for webcam")


class SignupStep4Response(BaseModel):
    success: bool
    message: str
    user_id: Optional[int] = None
    next_step: Optional[str] = None


# ======================== Login Schemas ========================

class LoginStep1Request(BaseModel):
    username: str
    usb_path: Optional[str] = None


class LoginStep1Response(BaseModel):
    success: bool
    message: str
    user_id: Optional[int] = None
    session_token: Optional[str] = None
    next_step: Optional[str] = None


class LoginStep2Request(BaseModel):
    session_token: str


class LoginStep2Response(BaseModel):
    success: bool
    message: str
    session_token: Optional[str] = None
    device_id: Optional[str] = None
    next_step: Optional[str] = None
    device_found: Optional[bool] = None
    device_not_found: Optional[bool] = None
    device_address: Optional[str] = None
    device_name: Optional[str] = None


class LoginStep3Request(BaseModel):
    session_token: str
    image_path: Optional[str] = Field(None, description="Path to image file, or 0 for webcam")


class LoginStep3Response(BaseModel):
    success: bool
    message: str
    session_token: Optional[str] = None
    next_step: Optional[str] = None


class AuthToken(BaseModel):
    access_token: str
    token_type: str
    user: UserResponse


# ======================== Device Schemas ========================

class BluetoothDeviceResponse(BaseModel):
    id: int
    device_name: str
    device_address: str
    is_primary: bool
    is_verified: bool
    last_verified_at: Optional[datetime] = None
    
    class Config:
        from_attributes = True


class MobileDeviceRegisterRequest(BaseModel):
    device_id: str
    device_name: str
    device_type: str = Field(..., pattern="^(iOS|Android|Windows|macOS)$")
    device_token: str


class MobileDeviceResponse(BaseModel):
    id: int
    device_id: str
    device_name: str
    device_type: str
    is_primary: bool
    is_verified: bool
    last_verified_at: Optional[datetime] = None
    
    class Config:
        from_attributes = True


class BluetoothScanResponse(BaseModel):
    devices: list[dict]
    message: str


# ======================== Session Schemas ========================

class PendriveStatusResponse(BaseModel):
    is_connected: bool
    session_valid: bool
    message: str
    last_checked_at: Optional[str] = None


class SessionStatusResponse(BaseModel):
    success: bool
    is_active: Optional[bool] = None
    pendrive_verified: Optional[bool] = None
    bluetooth_verified: Optional[bool] = None
    facial_verified: Optional[bool] = None
    created_at: Optional[str] = None
    last_activity_at: Optional[str] = None
    user_id: Optional[int] = None
    message: Optional[str] = None


class LogoutRequest(BaseModel):
    session_token: str


class LogoutResponse(BaseModel):
    success: bool
    message: str


# ======================== Error Schemas ========================

class ErrorResponse(BaseModel):
    success: bool = False
    message: str
    detail: Optional[str] = None
