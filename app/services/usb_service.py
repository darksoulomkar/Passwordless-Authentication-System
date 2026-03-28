import os
import json
from typing import Optional, Tuple
from pathlib import Path
from app.core.config import get_settings
from app.services.crypto_service import CryptoService


class USBService:
    """Service for managing USB/Pendrive key operations."""
    
    def __init__(self):
        self.settings = get_settings()
        self.crypto_service = CryptoService()
        self.key_filename = self.settings.PENDRIVE_KEY_FILENAME
    
    def find_pendrive(self) -> Optional[str]:
        """
        Detect connected USB pendrive.
        
        Returns:
            Path to the mounted USB device or None if not found
        """
        try:
            # Priority 1: Check hardcoded common mount points
            mount_points = [
                "/mnt/usb",
                "/mnt/pendrive",
                "/mnt/USB",
                "/media/usb",
                "/run/media",
                os.path.expanduser("~/mnt/usb"),
            ]
            
            for mount_point in mount_points:
                if os.path.exists(mount_point) and os.path.ismount(mount_point):
                    return mount_point
            
            # Priority 2: Parse /proc/mounts for removable USB devices
            if os.path.exists("/proc/mounts"):
                try:
                    with open("/proc/mounts", "r") as f:
                        for line in f:
                            parts = line.split()
                            if len(parts) >= 2:
                                device = parts[0]
                                mount_path = parts[1]
                                # Look for USB devices (sd*, sdb, sdc, etc.) or labeled USB
                                if (("/dev/sd" in device or "removable" in device.lower()) and 
                                    os.path.exists(mount_path) and os.path.ismount(mount_path)):
                                    return mount_path
                except:
                    pass
            
            # Priority 3: Recursively search /media for mounted drives
            if os.path.exists("/media"):
                try:
                    for root, dirs, files in os.walk("/media"):
                        for dirname in dirs:
                            mounted_path = os.path.join(root, dirname)
                            if os.path.ismount(mounted_path):
                                return mounted_path
                except:
                    pass
            
            # Priority 4: Recursively search /run/media for mounted drives
            if os.path.exists("/run/media"):
                try:
                    for root, dirs, files in os.walk("/run/media"):
                        for dirname in dirs:
                            mounted_path = os.path.join(root, dirname)
                            if os.path.ismount(mounted_path):
                                return mounted_path
                except:
                    pass
            
            # Priority 5: Check /mnt directory
            if os.path.exists("/mnt"):
                try:
                    for item in os.listdir("/mnt"):
                        mounted_path = os.path.join("/mnt", item)
                        if os.path.ismount(mounted_path):
                            return mounted_path
                except:
                    pass
            
            return None
        except Exception as e:
            print(f"Error finding pendrive: {e}")
            return None
    
    def generate_key_on_pendrive(self, usb_path: str) -> Tuple[bool, str]:
        """
        Generate and store a new authentication key on pendrive.
        
        Args:
            usb_path: Path to the mounted USB device
        
        Returns:
            Tuple of (success, message)
        """
        try:
            # Check if USB path exists and is writable
            if not os.path.exists(usb_path):
                return False, f"USB path does not exist: {usb_path}"
            
            if not os.access(usb_path, os.W_OK):
                return False, f"USB path is not writable: {usb_path}"
            
            # Check if key already exists
            key_path = os.path.join(usb_path, self.key_filename)
            if os.path.exists(key_path):
                return False, "Key already exists on pendrive"
            
            # Generate new key
            key = self.crypto_service.generate_random_key(self.settings.PENDRIVE_KEY_SIZE)
            
            # Store key securely with metadata
            key_data = {
                "key": key.hex(),
                "created_at": str(__import__("datetime").datetime.now()),
                "version": "1.0"
            }
            
            # Store the physical key (as binary) and metadata (as JSON)
            with open(key_path, "wb") as f:
                f.write(key)
            
            metadata_path = os.path.join(usb_path, f"{self.key_filename}.meta")
            with open(metadata_path, "w") as f:
                json.dump({"created_at": key_data["created_at"], "version": "1.0"}, f)
            
            os.chmod(key_path, 0o400)  # Read-only
            os.chmod(metadata_path, 0o400)
            
            return True, "Key generated successfully on pendrive"
        
        except Exception as e:
            return False, f"Error generating key: {str(e)}"
    
    def read_key_from_pendrive(self, usb_path: str) -> Tuple[Optional[bytes], str]:
        """
        Read authentication key from pendrive.
        
        Args:
            usb_path: Path to the mounted USB device
        
        Returns:
            Tuple of (key_bytes, message)
        """
        try:
            key_path = os.path.join(usb_path, self.key_filename)
            
            if not os.path.exists(key_path):
                return None, "Key not found on pendrive"
            
            with open(key_path, "rb") as f:
                key = f.read()
            
            if len(key) != self.settings.PENDRIVE_KEY_SIZE:
                return None, "Invalid key size"
            
            return key, "Key read successfully"
        
        except PermissionError:
            return None, "Permission denied reading key"
        except Exception as e:
            return None, f"Error reading key: {str(e)}"
    
    def verify_pendrive_key(self, usb_path: str, stored_hash: str, salt: str) -> Tuple[bool, str]:
        """
        Verify pendrive key against stored hash.
        
        Args:
            usb_path: Path to the mounted USB device
            stored_hash: Stored hash of the key
            salt: Salt used for hashing
        
        Returns:
            Tuple of (verified, message)
        """
        key, msg = self.read_key_from_pendrive(usb_path)
        
        if key is None:
            return False, msg
        
        is_valid = self.crypto_service.verify_key(key, stored_hash, salt)
        
        if is_valid:
            return True, "Pendrive key verified successfully"
        else:
            return False, "Pendrive key verification failed"
    
    def check_pendrive_connected(self) -> bool:
        """Check if pendrive with valid key is connected."""
        usb_path = self.find_pendrive()
        if usb_path:
            key_path = os.path.join(usb_path, self.key_filename)
            return os.path.exists(key_path)
        return False
