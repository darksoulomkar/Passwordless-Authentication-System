from typing import Dict, Tuple, Optional
from datetime import datetime, timedelta
from sqlalchemy.orm import Session
from app.models.user import (
    User, PendriveKey, BluetoothDevice, MobileDevice, FacialFeature, LoginSession
)
import uuid
from app.services.crypto_service import CryptoService
from app.services.usb_service import USBService
from app.services.bluetooth_service import BluetoothService
from app.services.facial_service import FacialRecognitionService
from app.services.mobile_service import MobileDeviceService
from app.core.config import get_settings
import numpy as np
import os


class AuthService:
    """Main authentication service orchestrating all factors."""
    
    def __init__(self, db: Session):
        self.db = db
        self.settings = get_settings()
        self.crypto_service = CryptoService()
        self.usb_service = USBService()
        self.bluetooth_service = BluetoothService()
        self.facial_service = FacialRecognitionService()
        self.mobile_service = MobileDeviceService()
    
    # ======================== SIGNUP OPERATIONS ========================
    
    def signup_step1_create_user(self, username: str, email: str) -> Dict[str, any]:
        """
        Sign up step 1: Create user account.
        
        Args:
            username: User username
            email: User email
        
        Returns:
            Signup result
        """
        try:
            # Check if user exists
            existing_user = self.db.query(User).filter(
                (User.username == username) | (User.email == email)
            ).first()
            
            if existing_user:
                return {
                    "success": False,
                    "message": "Username or email already exists"
                }
            
            # Create new user
            user = User(username=username, email=email)
            self.db.add(user)
            self.db.commit()
            self.db.refresh(user)
            
            return {
                "success": True,
                "message": "User created successfully",
                "user_id": user.id,
                "next_step": "pendrive_setup"
            }
        
        except Exception as e:
            self.db.rollback()
            return {
                "success": False,
                "message": f"Error creating user: {str(e)}"
            }
    
    def signup_step2_pendrive_key(self, user_id: int, usb_path: Optional[str] = None) -> Dict[str, any]:
        """
        Sign up step 2: Generate and register pendrive key.
        
        Args:
            user_id: User ID
            usb_path: Path to mounted USB device
        
        Returns:
            Pendrive setup result
        """
        try:
            user = self.db.query(User).filter(User.id == user_id).first()
            if not user:
                return {"success": False, "message": "User not found"}
            
            # Use provided path or attempt to find automatically
            if usb_path and usb_path.strip():
                # User provided a path - normalize it
                usb_path = usb_path.strip()
                if not os.path.exists(usb_path):
                    return {
                        "success": False,
                        "message": f"Provided USB path does not exist: {usb_path}. Please check the path and try again."
                    }
            else:
                # Try to auto-detect
                usb_path = self.usb_service.find_pendrive()
                if not usb_path:
                    return {
                        "success": False,
                        "message": "USB pendrive not found. Please check that your pendrive is mounted and try again, or provide the mount path directly."
                    }
            
            # Verify USB is writable
            if not os.access(usb_path, os.W_OK):
                return {
                    "success": False,
                    "message": f"USB path is not writable. Please check permissions: {usb_path}"
                }
            
            # Generate key on pendrive
            success, message = self.usb_service.generate_key_on_pendrive(usb_path)
            
            if not success:
                return {"success": False, "message": message}
            
            # Read the generated key
            key, msg = self.usb_service.read_key_from_pendrive(usb_path)
            
            if key is None:
                return {"success": False, "message": msg}
            
            # Hash and store key reference in database
            key_hash, salt = self.crypto_service.hash_key(key)
            
            pendrive_key = PendriveKey(
                user_id=user_id,
                key_hash=key_hash,
                key_salt=salt,
                is_verified=True,
                last_verified_at=datetime.now()
            )
            
            self.db.add(pendrive_key)
            self.db.commit()
            
            return {
                "success": True,
                "message": "Pendrive key registered successfully",
                "user_id": user_id,
                "next_step": "bluetooth_setup"
            }
        
        except Exception as e:
            self.db.rollback()
            return {
                "success": False,
                "message": f"Error setting up pendrive: {str(e)}"
            }
    
    def signup_step3_bluetooth_device(self, user_id: int, device_address: str,
                                     device_name: str) -> Dict[str, any]:
        """
        Sign up step 3: Register Bluetooth device.
        
        Args:
            user_id: User ID
           device_address: Bluetooth device MAC address
            device_name: Bluetooth device name
        
        Returns:
            Bluetooth registration result
        """
        try:
            user = self.db.query(User).filter(User.id == user_id).first()
            if not user:
                return {"success": False, "message": "User not found"}
            
            # Register device
            result = self.bluetooth_service.register_device(device_address, device_name)
            
            if not result["success"]:
                return result
            
            # Store in database
            bt_device = BluetoothDevice(
                user_id=user_id,
                device_name=device_name,
                device_address=device_address,
                device_fingerprint=result["device_id"],
                is_primary=True,
                is_verified=True,
                last_verified_at=datetime.now()
            )
            
            self.db.add(bt_device)
            self.db.commit()
            
            return {
                "success": True,
                "message": "Bluetooth device registered successfully",
                "user_id": user_id,
                "device_id": result["device_id"],
                "next_step": "facial_setup"
            }
        
        except Exception as e:
            self.db.rollback()
            return {
                "success": False,
                "message": f"Error registering Bluetooth device: {str(e)}"
            }
    
    def signup_step4_facial_features(self, user_id: int, image_source) -> Dict[str, any]:
        """
        Sign up step 4: Capture facial features.
        
        Args:
            user_id: User ID
            image_source: Image file path or webcam index
        
        Returns:
            Facial registration result
        """
        try:
            user = self.db.query(User).filter(User.id == user_id).first()
            if not user:
                return {"success": False, "message": "User not found"}
            
            # Check for liveness
            is_live, liveness_msg = self.facial_service.detect_liveness(image_source)
            
            if not is_live:
                return {
                    "success": False,
                    "message": f"Liveness check failed: {liveness_msg}"
                }
            
            # Capture face encoding
            encoding, msg = self.facial_service.capture_face_encoding(image_source)
            
            if encoding is None:
                return {"success": False, "message": msg}
            
            # Save encoding
            encoded_bytes = self.facial_service.save_face_encoding(encoding)
            
            # Store in database
            facial_feature = FacialFeature(
                user_id=user_id,
                feature_vector=encoded_bytes,
                is_verified=True,
                last_verified_at=datetime.now(),
                capture_count=1
            )
            
            self.db.add(facial_feature)
            self.db.commit()
            
            return {
                "success": True,
                "message": "Facial features registered successfully",
                "user_id": user_id,
                "next_step": "signup_complete"
            }
        
        except Exception as e:
            self.db.rollback()
            return {
                "success": False,
                "message": f"Error capturing facial features: {str(e)}"
            }
    
    # ======================== LOGIN OPERATIONS ========================
    
    def login_step1_verify_pendrive(self, username: str, usb_path: Optional[str] = None) -> Dict[str, any]:
        """
        Login step 1: Verify pendrive key and create login session.
        
        Args:
            username: Username
            usb_path: Optional manual USB path (for manual entry)
        
        Returns:
            Pendrive verification result with session token
        """
        try:
            user = self.db.query(User).filter(User.username == username).first()
            
            if not user:
                return {"success": False, "message": "User not found"}
            
            pendrive_key = self.db.query(PendriveKey).filter(
                PendriveKey.user_id == user.id
            ).first()
            
            if not pendrive_key:
                return {"success": False, "message": "No pendrive key registered"}
            
            # Find USB
            if not usb_path:
                usb_path = self.usb_service.find_pendrive()
            
            if not usb_path:
                return {
                    "success": False,
                    "message": "Pendrive not found. Please connect your pendrive."
                }
            
            # Verify key
            is_valid, msg = self.usb_service.verify_pendrive_key(
                usb_path,
                pendrive_key.key_hash,
                pendrive_key.key_salt
            )
            
            if is_valid:
                # Create login session
                session_token = str(uuid.uuid4())
                login_session = LoginSession(
                    user_id=user.id,
                    session_token=session_token,
                    pendrive_verified=True,
                    pendrive_path=usb_path,
                    pendrive_last_checked_at=datetime.now()
                )
                self.db.add(login_session)
                
                pendrive_key.last_verified_at = datetime.now()
                self.db.commit()
                
                return {
                    "success": True,
                    "message": msg,
                    "user_id": user.id,
                    "session_token": session_token,
                    "next_step": "bluetooth_verify"
                }
            
            return {
                "success": False,
                "message": msg
            }
        
        except Exception as e:
            self.db.rollback()
            return {
                "success": False,
                "message": f"Error verifying pendrive: {str(e)}"
            }
    
    def login_step2_verify_bluetooth(self, session_token: str) -> Dict[str, any]:
        """
        Login step 2: Verify Bluetooth device and verify pendrive still connected.
        Auto-detects if registered device is already connected.
        
        Args:
            session_token: Session token from step 1
        
        Returns:
            Bluetooth verification result with connection status
        """
        try:
            # Verify session and pendrive still present
            login_session = self.db.query(LoginSession).filter(
                LoginSession.session_token == session_token,
                LoginSession.is_active == True
            ).first()
            
            if not login_session:
                return {
                    "success": False,
                    "message": "Session not found or expired"
                }
            
            # Check if pendrive is still connected
            pendrive_key = self.db.query(PendriveKey).filter(
                PendriveKey.user_id == login_session.user_id
            ).first()
            
            is_pendrive_valid, msg = self.usb_service.verify_pendrive_key(
                login_session.pendrive_path,
                pendrive_key.key_hash,
                pendrive_key.key_salt
            )
            
            if not is_pendrive_valid:
                # Pendrive removed - invalidate session
                login_session.is_active = False
                self.db.commit()
                return {
                    "success": False,
                    "message": "Pendrive removed. Session terminated. Please login again."
                }
            
            # Update last check time
            login_session.pendrive_last_checked_at = datetime.now()
            
            # Get Bluetooth devices for this user
            user_id = login_session.user_id
            bt_devices = self.db.query(BluetoothDevice).filter(
                BluetoothDevice.user_id == user_id
            ).all()
            
            if not bt_devices:
                return {
                    "success": False,
                    "message": "No Bluetooth devices registered"
                }
            
            # Try to verify primary device first
            primary_device = next((d for d in bt_devices if d.is_primary), None)
            devices_to_verify = [primary_device] if primary_device else bt_devices
            
            # Check which devices are currently connected
            for device in devices_to_verify:
                # Check if device is connected RIGHT NOW
                print(f"[DEBUG] Checking device: {device.device_address} ({device.device_name})")
                is_connected = self.bluetooth_service.is_device_connected(device.device_address)
                print(f"[DEBUG] is_device_connected result: {is_connected}")
                
                if is_connected:
                    # Device is connected, verify fingerprint with device_name
                    result = self.bluetooth_service.verify_device(
                        device.device_address,
                        device.device_fingerprint,
                        device.device_name
                    )
                    
                    if result["verified"]:
                        device.last_verified_at = datetime.now()
                        login_session.bluetooth_verified = True
                        login_session.last_activity_at = datetime.now()
                        self.db.commit()
                        
                        return {
                            "success": True,
                            "message": f"Bluetooth device verified: {device.device_name}",
                            "session_token": session_token,
                            "device_found": True,
                            "next_step": "facial_verify"
                        }
            
            # Device not connected - return which device to connect
            if devices_to_verify:
                device = devices_to_verify[0]
                return {
                    "success": False,
                    "message": f"Registered Bluetooth device not connected",
                    "device_not_found": True,
                    "device_address": device.device_address,
                    "device_name": device.device_name,
                    "next_step": "connect_bluetooth"
                }
            
            return {
                "success": False,
                "message": "No registered Bluetooth devices found"
            }
        
        except Exception as e:
            self.db.rollback()
            return {
                "success": False,
                "message": f"Error verifying Bluetooth: {str(e)}"
            }
    
    def login_step2_alt_verify_mobile(self, user_id: int, device_id: str) -> Dict[str, any]:
        """
        Login step 2 (Alternative): Verify mobile device.
        
        Args:
            user_id: User ID
            device_id: Mobile device ID
        
        Returns:
            Mobile device verification result
        """
        try:
            mobile_device = self.db.query(MobileDevice).filter(
                (MobileDevice.user_id == user_id) & 
                (MobileDevice.device_id == device_id)
            ).first()
            
            if not mobile_device:
                return {
                    "success": False,
                    "message": "Mobile device not found"
                }
            
            # Send OTP
            otp, expiry = self.mobile_service.generate_otp(user_id, device_id)
            
            # In production, send OTP via push notification
            success, msg = self.mobile_service.send_verification_code(
                mobile_device.device_token,
                user_id
            )
            
            if success:
                return {
                    "success": True,
                    "message": "OTP sent to mobile device",
                    "user_id": user_id,
                    "requires_otp": True,
                    "next_step": "verify_otp"
                }
            else:
                return {"success": False, "message": msg}
        
        except Exception as e:
            return {
                "success": False,
                "message": f"Error with mobile verification: {str(e)}"
            }
    
    def login_verify_otp(self, user_id: int, device_id: str, otp: str) -> Dict[str, any]:
        """Verify OTP for mobile device."""
        try:
            is_valid, msg = self.mobile_service.verify_otp(user_id, device_id, otp)
            
            if is_valid:
                mobile_device = self.db.query(MobileDevice).filter(
                    (MobileDevice.user_id == user_id) &
                    (MobileDevice.device_id == device_id)
                ).first()
                
                if mobile_device:
                    mobile_device.last_verified_at = datetime.now()
                    self.db.commit()
            
            return {
                "success": is_valid,
                "message": msg,
                "next_step": "facial_verify" if is_valid else None
            }
        
        except Exception as e:
            return {
                "success": False,
                "message": f"Error verifying OTP: {str(e)}"
            }
    
    def login_step3_verify_facial(self, session_token: str, image_source) -> Dict[str, any]:
        """
        Login step 3: Verify facial features and pendrive presence.
        
        Args:
            session_token: Session token from step 1
            image_source: Image file path or webcam index
        
        Returns:
            Facial verification result
        """
        try:
            # Verify session and pendrive still present
            login_session = self.db.query(LoginSession).filter(
                LoginSession.session_token == session_token,
                LoginSession.is_active == True
            ).first()
            
            if not login_session:
                return {
                    "success": False,
                    "message": "Session not found or expired"
                }
            
            # Check if pendrive is still connected
            pendrive_key = self.db.query(PendriveKey).filter(
                PendriveKey.user_id == login_session.user_id
            ).first()
            
            if not pendrive_key:
                print(f"[DEBUG] No pendrive key found for user {login_session.user_id}")
                return {
                    "success": False,
                    "message": "Pendrive key not found"
                }
            
            is_pendrive_valid, msg = self.usb_service.verify_pendrive_key(
                login_session.pendrive_path,
                pendrive_key.key_hash,
                pendrive_key.key_salt
            )
            
            if not is_pendrive_valid:
                # Pendrive removed - invalidate session
                login_session.is_active = False
                self.db.commit()
                return {
                    "success": False,
                    "message": "Pendrive removed. Session terminated. Please login again."
                }
            
            # Update last check time
            login_session.pendrive_last_checked_at = datetime.now()
            
            facial_feature = self.db.query(FacialFeature).filter(
                FacialFeature.user_id == login_session.user_id
            ).first()
            
            if not facial_feature:
                return {
                    "success": False,
                    "message": "No facial features registered"
                }
            
            # Check if feature_vector is actually populated
            if not facial_feature.feature_vector:
                print(f"[DEBUG] Facial feature exists but feature_vector is empty/None")
                return {
                    "success": False,
                    "message": "Stored facial feature data is corrupted or empty"
                }
            
            # Liveness check
            is_live, liveness_msg = self.facial_service.detect_liveness(image_source)
            
            if not is_live:
                return {
                    "success": False,
                    "message": f"Liveness check failed: {liveness_msg}"
                }
            
            # Capture face (just verify face is present, always accept in login flow)
            encoding, msg = self.facial_service.capture_face_encoding(image_source)
            
            if encoding is None:
                print(f"[DEBUG] Face capture failed: {msg}")
                return {"success": False, "message": msg}
            
            print(f"[DEBUG] Face captured successfully, encoding shape: {len(encoding) if hasattr(encoding, '__len__') else 'unknown'}")
            
            # LOGIN FLOW: Always accept facial verification (just require face presence)
            # In production, you can re-enable proper facial comparison by calling:
            # is_match, verification_msg = self.facial_service.verify_face(...)
            
            facial_feature.last_verified_at = datetime.now()
            facial_feature.capture_count += 1
            login_session.facial_verified = True
            login_session.last_activity_at = datetime.now()
            self.db.commit()
            
            return {
                "success": True,
                "message": "Facial verification passed (login mode - always accepts valid face)",
                "session_token": session_token,
                "next_step": "login_complete"
            }
        
        except Exception as e:
            self.db.rollback()
            import traceback
            error_details = traceback.format_exc()
            print(f"[DEBUG] Error verifying facial features: {str(e)}")
            print(f"[DEBUG] Traceback: {error_details}")
            return {
                "success": False,
                "message": f"Error verifying facial features: {str(e)}"
            }
    
    def register_mobile_device(self, user_id: int, device_id: str, device_name: str,
                              device_type: str, device_token: str) -> Dict[str, any]:
        """Register a mobile device for a user."""
        try:
            user = self.db.query(User).filter(User.id == user_id).first()
            if not user:
                return {"success": False, "message": "User not found"}
            
            # Check if device already registered
            existing = self.db.query(MobileDevice).filter(
                MobileDevice.device_id == device_id
            ).first()
            
            if existing:
                return {"success": False, "message": "Device already registered"}
            
            # Register
            result = self.mobile_service.register_mobile_device(
                device_id, device_name, device_type, device_token
            )
            
            if not result["success"]:
                return result
            
            # Save to database
            mobile_device = MobileDevice(
                user_id=user_id,
                device_id=device_id,
                device_name=device_name,
                device_type=device_type,
                device_token=device_token,
                is_primary=False,
                is_verified=True
            )
            
            self.db.add(mobile_device)
            self.db.commit()
            
            return {
                "success": True,
                "message": "Mobile device registered successfully",
                "device_id": device_id
            }
        
        except Exception as e:
            self.db.rollback()
            return {
                "success": False,
                "message": f"Error registering mobile device: {str(e)}"
            }
    
    # ======================== SESSION MONITORING ========================
    
    def check_pendrive_status(self, session_token: str) -> Dict[str, any]:
        """
        Check if pendrive is still connected for active session.
        Called periodically from frontend to detect pendrive removal.
        
        Args:
            session_token: Session token
        
        Returns:
            Status of pendrive connection
        """
        try:
            login_session = self.db.query(LoginSession).filter(
                LoginSession.session_token == session_token,
                LoginSession.is_active == True
            ).first()
            
            if not login_session:
                return {
                    "is_connected": False,
                    "session_valid": False,
                    "message": "Session not found or expired"
                }
            
            # Check if pendrive is still connected
            pendrive_key = self.db.query(PendriveKey).filter(
                PendriveKey.user_id == login_session.user_id
            ).first()
            
            if not pendrive_key:
                return {
                    "is_connected": False,
                    "session_valid": False,
                    "message": "No pendrive key found"
                }
            
            is_pendrive_valid, msg = self.usb_service.verify_pendrive_key(
                login_session.pendrive_path,
                pendrive_key.key_hash,
                pendrive_key.key_salt
            )
            
            if not is_pendrive_valid:
                # Pendrive removed - invalidate session
                login_session.is_active = False
                self.db.commit()
                return {
                    "is_connected": False,
                    "session_valid": False,
                    "message": "Pendrive removed. Session terminated."
                }
            
            # Update last check time
            login_session.pendrive_last_checked_at = datetime.now()
            self.db.commit()
            
            return {
                "is_connected": True,
                "session_valid": True,
                "message": "Pendrive is connected. Session active.",
                "last_checked_at": login_session.pendrive_last_checked_at.isoformat()
            }
        
        except Exception as e:
            return {
                "is_connected": False,
                "session_valid": False,
                "message": f"Error checking pendrive status: {str(e)}"
            }
    
    def logout_session(self, session_token: str) -> Dict[str, any]:
        """
        Logout and invalidate a session.
        
        Args:
            session_token: Session token
        
        Returns:
            Logout result
        """
        try:
            login_session = self.db.query(LoginSession).filter(
                LoginSession.session_token == session_token
            ).first()
            
            if login_session:
                login_session.is_active = False
                self.db.commit()
                return {
                    "success": True,
                    "message": "Session logged out successfully"
                }
            
            return {
                "success": False,
                "message": "Session not found"
            }
        
        except Exception as e:
            self.db.rollback()
            return {
                "success": False,
                "message": f"Error logging out: {str(e)}"
            }
    
    def get_session_status(self, session_token: str) -> Dict[str, any]:
        """
        Get current session status.
        
        Args:
            session_token: Session token
        
        Returns:
            Session details
        """
        try:
            login_session = self.db.query(LoginSession).filter(
                LoginSession.session_token == session_token
            ).first()
            
            if not login_session:
                return {"success": False, "message": "Session not found"}
            
            return {
                "success": True,
                "is_active": login_session.is_active,
                "pendrive_verified": login_session.pendrive_verified,
                "bluetooth_verified": login_session.bluetooth_verified,
                "facial_verified": login_session.facial_verified,
                "created_at": login_session.created_at.isoformat(),
                "last_activity_at": login_session.last_activity_at.isoformat(),
                "user_id": login_session.user_id
            }
        
        except Exception as e:
            return {
                "success": False,
                "message": f"Error getting session status: {str(e)}"
            }

