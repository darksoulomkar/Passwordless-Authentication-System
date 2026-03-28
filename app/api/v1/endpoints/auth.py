from fastapi import APIRouter, Depends, HTTPException, status, File, UploadFile
from sqlalchemy.orm import Session
from app.db.session import get_db
from app.services.auth_service import AuthService
from app.services.bluetooth_service import BluetoothService
from app.schemas.auth import (
    SignupRequest, SignupStep1Response, SignupStep2Request, SignupStep2Response,
    SignupStep3Request, SignupStep3Response, SignupStep4Request, SignupStep4Response,
    LoginStep1Request, LoginStep1Response, LoginStep2Request, LoginStep2Response,
    LoginStep3Request, LoginStep3Response,
    AuthToken, UserResponse, BluetoothScanResponse, MobileDeviceRegisterRequest,
    MobileDeviceResponse, PendriveStatusResponse, SessionStatusResponse, LogoutRequest, LogoutResponse
)
import shutil
import os
from pathlib import Path

router = APIRouter(prefix="/auth", tags=["authentication"])

# Temporary directory for uploaded images
UPLOAD_DIR = Path("/tmp/auth_images")
UPLOAD_DIR.mkdir(exist_ok=True)


# ======================== SIGNUP ENDPOINTS ========================

@router.post("/signup/step1", response_model=SignupStep1Response)
async def signup_step1(
    request: SignupRequest,
    db: Session = Depends(get_db)
):
    """
    Signup Step 1: Create user account.
    """
    auth_service = AuthService(db)
    result = auth_service.signup_step1_create_user(request.username, request.email)
    
    if not result["success"]:
        raise HTTPException(status_code=400, detail=result["message"])
    
    return result


@router.post("/signup/step2-pendrive", response_model=SignupStep2Response)
async def signup_step2_pendrive(
    request: SignupStep2Request,
    db: Session = Depends(get_db)
):
    """
    Signup Step 2: Generate and register pendrive encryption key.
    """
    auth_service = AuthService(db)
    result = auth_service.signup_step2_pendrive_key(request.user_id, request.usb_path)
    
    if not result["success"]:
        raise HTTPException(status_code=400, detail=result["message"])
    
    return result


@router.post("/signup/step3-bluetooth", response_model=SignupStep3Response)
async def signup_step3_bluetooth(
    request: SignupStep3Request,
    db: Session = Depends(get_db)
):
    """
    Signup Step 3: Register Bluetooth device.
    """
    auth_service = AuthService(db)
    result = auth_service.signup_step3_bluetooth_device(
        request.user_id,
        request.device_address,
        request.device_name
    )
    
    if not result["success"]:
        raise HTTPException(status_code=400, detail=result["message"])
    
    return result


@router.post("/signup/step4-facial", response_model=SignupStep4Response)
async def signup_step4_facial(
    user_id: int,
    image: UploadFile = File(...),
    db: Session = Depends(get_db)
):
    """
    Signup Step 4: Capture and register facial features.
    """
    try:
        # Save uploaded image
        file_path = UPLOAD_DIR / f"signup_{user_id}_{image.filename}"
        with open(file_path, "wb") as buffer:
            shutil.copyfileobj(image.file, buffer)
        
        auth_service = AuthService(db)
        result = auth_service.signup_step4_facial_features(user_id, str(file_path))
        
        # Clean up
        os.remove(file_path)
        
        if not result["success"]:
            raise HTTPException(status_code=400, detail=result["message"])
        
        return result
    
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


@router.get("/signup/scan-bluetooth")
async def scan_bluetooth_devices():
    """
    Scan for available Bluetooth devices during signup.
    """
    try:
        bt_service = BluetoothService()
        devices = bt_service.scan_devices()
        
        return BluetoothScanResponse(
            devices=devices,
            message=f"Found {len(devices)} Bluetooth devices"
        )
    
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


# ======================== LOGIN ENDPOINTS ========================

@router.post("/login/step1-pendrive", response_model=LoginStep1Response)
async def login_step1_pendrive(
    request: LoginStep1Request,
    db: Session = Depends(get_db)
):
    """
    Login Step 1: Verify pendrive key and create session.
    Requires: username and optional usb_path for manual entry
    """
    auth_service = AuthService(db)
    result = auth_service.login_step1_verify_pendrive(request.username, request.usb_path)
    
    if not result["success"]:
        raise HTTPException(status_code=401, detail=result["message"])
    
    return result


@router.post("/login/step2-bluetooth", response_model=LoginStep2Response)
async def login_step2_bluetooth(
    request: LoginStep2Request,
    db: Session = Depends(get_db)
):
    """
    Login Step 2: Verify Bluetooth device and pendrive still connected.
    Requires: session_token from step 1
    """
    auth_service = AuthService(db)
    result = auth_service.login_step2_verify_bluetooth(request.session_token)
    
    # Return 401 only if it's a session/pendrive error
    # Device not found should return 200 with device_not_found flag
    if not result["success"] and "device_not_found" not in result:
        raise HTTPException(status_code=401, detail=result["message"])
    
    return result



@router.post("/login/step3-facial", response_model=LoginStep3Response)
async def login_step3_facial(
    session_token: str,
    image: UploadFile = File(...),
    db: Session = Depends(get_db)
):
    """
    Login Step 3: Verify facial features and pendrive still connected.
    Requires: session_token from step 1 (in query), image file (multipart form data)
    """
    try:
        # Save uploaded image
        file_path = UPLOAD_DIR / f"login_{session_token[:8]}_{image.filename}"
        with open(file_path, "wb") as buffer:
            shutil.copyfileobj(image.file, buffer)
        
        print(f"[DEBUG] Image saved to {file_path}, size: {file_path.stat().st_size} bytes")
        
        auth_service = AuthService(db)
        result = auth_service.login_step3_verify_facial(session_token, str(file_path))
        
        # Clean up
        if file_path.exists():
            os.remove(file_path)
        
        # Always return proper LoginStep3Response model
        if result.get("success"):
            return LoginStep3Response(
                success=True,
                message=result.get("message", "Facial verification successful"),
                session_token=result.get("session_token", session_token),
                next_step=result.get("next_step", "login_complete")
            )
        else:
            raise HTTPException(status_code=401, detail=result.get("message", "Facial verification failed"))
    
    except HTTPException:
        raise
    except Exception as e:
        print(f"[DEBUG] Exception in login_step3_facial: {e}")
        import traceback
        print(f"[DEBUG] Traceback: {traceback.format_exc()}")
        raise HTTPException(status_code=500, detail=f"Error: {str(e)}")


# ======================== SESSION MONITORING ENDPOINTS ========================

@router.post("/session/check-pendrive", response_model=PendriveStatusResponse)
async def check_pendrive_status(
    session_token: str,
    db: Session = Depends(get_db)
):
    """
    Check if pendrive is still connected for an active session.
    Called periodically by frontend to detect pendrive removal.
    """
    auth_service = AuthService(db)
    result = auth_service.check_pendrive_status(session_token)
    
    return PendriveStatusResponse(**result)


@router.post("/session/logout", response_model=LogoutResponse)
async def logout_session(
    request: LogoutRequest,
    db: Session = Depends(get_db)
):
    """
    Logout and invalidate a session.
    """
    auth_service = AuthService(db)
    result = auth_service.logout_session(request.session_token)
    
    return result


@router.get("/session/status", response_model=SessionStatusResponse)
async def get_session_status(
    session_token: str,
    db: Session = Depends(get_db)
):
    """
    Get current session status for verification progress.
    """
    auth_service = AuthService(db)
    result = auth_service.get_session_status(session_token)
    
    return SessionStatusResponse(**result)




# ======================== DEVICE MANAGEMENT ENDPOINTS ========================

@router.post("/devices/mobile/register", response_model=MobileDeviceResponse)
async def register_mobile_device(
    user_id: int,
    request: MobileDeviceRegisterRequest,
    db: Session = Depends(get_db)
):
    """
    Register an additional mobile device.
    """
    auth_service = AuthService(db)
    result = auth_service.register_mobile_device(
        user_id,
        request.device_id,
        request.device_name,
        request.device_type,
        request.device_token
    )
    
    if not result["success"]:
        raise HTTPException(status_code=400, detail=result["message"])
    
    return result


@router.get("/devices/bluetooth/connected")
async def get_connected_bluetooth_devices():
    """
    Get list of currently connected Bluetooth devices.
    """
    try:
        bt_service = BluetoothService()
        devices = bt_service.get_connected_devices()
        
        return {
            "devices": devices,
            "count": len(devices)
        }
    
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))
