from typing import Dict, Tuple, Optional
import secrets
from datetime import datetime, timedelta
from app.core.config import get_settings
from app.services.crypto_service import CryptoService


class MobileDeviceService:
    """Service for managing registered mobile devices."""
    
    def __init__(self):
        self.settings = get_settings()
        self.crypto_service = CryptoService()
        # In-memory store for OTP (in production, use Redis or cache)
        self.otp_cache = {}
    
    def register_mobile_device(self, device_id: str, device_name: str,
                             device_type: str, device_token: str) -> Dict[str, any]:
        """
        Register a mobile device for authentication.
        
        Args:
            device_id: Unique device identifier
            device_name: User-friendly device name
            device_type: Device type (iOS, Android, etc.)
            device_token: Push notification token
        
        Returns:
            Registration result dictionary
        """
        try:
            # Validate device type
            valid_types = ["iOS", "Android", "Windows", "macOS"]
            if device_type not in valid_types:
                return {
                    "success": False,
                    "message": f"Invalid device type. Must be one of: {', '.join(valid_types)}"
                }
            
            # Validate device token format (should be a valid token)
            if not device_token or len(device_token) < 20:
                return {
                    "success": False,
                    "message": "Invalid device token"
                }
            
            return {
                "success": True,
                "message": "Mobile device registered successfully",
                "device_id": device_id,
                "device_name": device_name,
                "device_type": device_type
            }
        
        except Exception as e:
            return {
                "success": False,
                "message": f"Error registering device: {str(e)}"
            }
    
    def generate_otp(self, user_id: int, device_id: str) -> Tuple[str, str]:
        """
        Generate One-Time Password for mobile device authentication.
        
        Args:
            user_id: User ID
            device_id: Device ID
        
        Returns:
            Tuple of (OTP, expiry_time)
        """
        try:
            # Generate 6-digit OTP
            otp = str(int(secrets.token_hex(3), 16))[-6:].zfill(6)
            expiry = datetime.now() + timedelta(minutes=5)
            
            # Store OTP in cache
            cache_key = f"otp_{user_id}_{device_id}"
            self.otp_cache[cache_key] = {
                "otp": otp,
                "expiry": expiry,
                "attempts": 0
            }
            
            return otp, expiry.isoformat()
        
        except Exception as e:
            print(f"Error generating OTP: {e}")
            raise
    
    def verify_otp(self, user_id: int, device_id: str, provided_otp: str) -> Tuple[bool, str]:
        """
        Verify OTP from mobile device.
        
        Args:
            user_id: User ID
            device_id: Device ID
            provided_otp: OTP provided by user
        
        Returns:
            Tuple of (verified, message)
        """
        try:
            cache_key = f"otp_{user_id}_{device_id}"
            
            if cache_key not in self.otp_cache:
                return False, "No OTP requested for this device"
            
            otp_data = self.otp_cache[cache_key]
            
            # Check expiry
            if datetime.now() > otp_data["expiry"]:
                del self.otp_cache[cache_key]
                return False, "OTP expired"
            
            # Check attempts (max 3)
            if otp_data["attempts"] >= 3:
                del self.otp_cache[cache_key]
                return False, "Too many failed attempts"
            
            # Verify OTP
            if not secrets.compare_digest(otp_data["otp"], provided_otp):
                otp_data["attempts"] += 1
                return False, f"Invalid OTP (attempts: {otp_data['attempts']}/3)"
            
            # Clear used OTP
            del self.otp_cache[cache_key]
            
            return True, "OTP verified successfully"
        
        except Exception as e:
            return False, f"Error verifying OTP: {str(e)}"
    
    def send_verification_code(self, device_token: str, user_id: int) -> Tuple[bool, str]:
        """
        Send verification code to mobile device via push notification.
        
        Args:
            device_token: Push notification token
            user_id: User ID
        
        Returns:
            Tuple of (sent, message)
        """
        try:
            # In production, integrate with FCM/APNs
            # For now, simulate push notification
            verification_code = secrets.token_urlsafe(16)
            
            # Store verification code
            cache_key = f"verify_{user_id}"
            self.otp_cache[cache_key] = {
                "code": verification_code,
                "expiry": datetime.now() + timedelta(minutes=10)
            }
            
            # Log what would be sent
            print(f"[PUSH] Sending verification to device: {device_token}")
            print(f"[CODE] {verification_code}")
            
            return True, "Verification code sent to device"
        
        except Exception as e:
            return False, f"Error sending verification: {str(e)}"
    
    def request_device_approval(self, user_id: int, device_id: str) -> Dict[str, any]:
        """
        Request approval from a mobile device.
        
        Args:
            user_id: User ID
            device_id: Device ID
        
        Returns:
            Approval request details
        """
        try:
            approval_token = secrets.token_urlsafe(32)
            
            # Store approval request
            cache_key = f"approval_{user_id}_{device_id}"
            self.otp_cache[cache_key] = {
                "token": approval_token,
                "expiry": datetime.now() + timedelta(minutes=2),
                "status": "pending"
            }
            
            return {
                "success": True,
                "message": "Approval request sent to device",
                "approval_token": approval_token,
                "expires_in": 120
            }
        
        except Exception as e:
            return {
                "success": False,
                "message": f"Error requesting approval: {str(e)}"
            }
    
    def verify_device_approval(self, user_id: int, device_id: str, approval_token: str) -> Tuple[bool, str]:
        """
        Verify device approval.
        
        Args:
            user_id: User ID
            device_id: Device ID
            approval_token: Approval token
        
        Returns:
            Tuple of (approved, message)
        """
        try:
            cache_key = f"approval_{user_id}_{device_id}"
            
            if cache_key not in self.otp_cache:
                return False, "No approval request found"
            
            approval_data = self.otp_cache[cache_key]
            
            if datetime.now() > approval_data["expiry"]:
                del self.otp_cache[cache_key]
                return False, "Approval request expired"
            
            if not secrets.compare_digest(approval_data["token"], approval_token):
                return False, "Invalid approval token"
            
            approval_data["status"] = "approved"
            del self.otp_cache[cache_key]
            
            return True, "Device approved successfully"
        
        except Exception as e:
            return False, f"Error verifying approval: {str(e)}"
    
    def get_device_info(self, device_id: str) -> Dict[str, any]:
        """Get information about a device."""
        return {
            "device_id": device_id,
            "last_used": None,
            "is_trusted": False
        }
