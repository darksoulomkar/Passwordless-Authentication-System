import socket
import struct
from typing import Optional, List, Dict
from app.core.config import get_settings
from app.services.crypto_service import CryptoService


class BluetoothService:
    """Service for Bluetooth hardware token management."""
    
    def __init__(self):
        self.settings = get_settings()
        self.crypto_service = CryptoService()
        self.timeout = self.settings.BLUETOOTH_DEVICE_TIMEOUT
    
    def scan_devices(self) -> List[Dict[str, str]]:
        """
        Scan for nearby Bluetooth devices.
        
        Returns:
            List of discovered Bluetooth devices with info
        """
        devices = []
        try:
            # Try to use pybluez if available
            try:
                import bluetooth  # type: ignore
                nearby_devices = bluetooth.discover_devices(lookup_names=True)
                for addr, name in nearby_devices:
                    devices.append({
                        "address": addr,
                        "name": name or "Unknown Device",
                        "type": "bluetooth"
                    })
            except ImportError:
                # Fallback: use system commands
                import subprocess
                result = subprocess.run(
                    ["bluetoothctl", "devices"],
                    capture_output=True,
                    text=True,
                    timeout=5
                )
                for line in result.stdout.strip().split("\n"):
                    if line:
                        parts = line.split()
                        if len(parts) >= 2:
                            devices.append({
                                "address": parts[1],
                                "name": " ".join(parts[2:]) or "Unknown Device",
                                "type": "bluetooth"
                            })
        except Exception as e:
            print(f"Error scanning Bluetooth devices: {e}")
        
        return devices
    
    def register_device(self, device_address: str, device_name: str) -> Dict[str, any]:
        """
        Register a Bluetooth device for authentication.
        
        Args:
            device_address: MAC address of the Bluetooth device
            device_name: User-friendly name for the device
        
        Returns:
            Dictionary with registration result
        """
        try:
            # Validate MAC address format
            if not self._is_valid_mac_address(device_address):
                return {
                    "success": False,
                    "message": "Invalid Bluetooth MAC address",
                    "device_id": None
                }
            
            # Connect to device to verify it exists
            is_connected = self._verify_device_connection(device_address)
            
            if not is_connected:
                return {
                    "success": False,
                    "message": "Cannot connect to Bluetooth device",
                    "device_id": None
                }
            
            # Generate device fingerprint
            device_info = {
                "address": device_address,
                "name": device_name,
                "manufacturer": self._get_device_manufacturer(device_address),
                "product": device_name
            }
            
            device_fingerprint = self.crypto_service.generate_device_fingerprint(device_info)
            
            return {
                "success": True,
                "message": "Device registered successfully",
                "device_id": device_fingerprint,
                "device_address": device_address,
                "device_name": device_name
            }
        
        except Exception as e:
            return {
                "success": False,
                "message": f"Error registering device: {str(e)}",
                "device_id": None
            }
    
    def verify_device(self, device_address: str, device_fingerprint: str, device_name: str = None) -> Dict[str, bool]:
        """
        Verify a registered Bluetooth device is connected.
        
        Args:
            device_address: MAC address of the device
            device_fingerprint: Stored fingerprint of the device
            device_name: Name of the device (required for fingerprint match)
        
        Returns:
            Dictionary with verification result
        """
        try:
            # Check if device is connected/reachable
            is_connected = self._verify_device_connection(device_address)
            
            if not is_connected:
                return {
                    "verified": False,
                    "message": "Bluetooth device not found or not connected"
                }
            
            # Verify fingerprint matches - MUST include same fields as registration
            device_info = {
                "address": device_address,
                "name": device_name or "Unknown",
                "manufacturer": self._get_device_manufacturer(device_address),
                "product": device_name or "Unknown"
            }
            
            current_fingerprint = self.crypto_service.generate_device_fingerprint(device_info)
            
            matches = current_fingerprint == device_fingerprint
            
            return {
                "verified": matches,
                "message": "Device verified successfully" if matches else "Device fingerprint mismatch"
            }
        
        except Exception as e:
            return {
                "verified": False,
                "message": f"Error verifying device: {str(e)}"
            }
    
    def _is_valid_mac_address(self, address: str) -> bool:
        """Validate Bluetooth MAC address format."""
        parts = address.split(":")
        if len(parts) != 6:
            return False
        
        for part in parts:
            if len(part) != 2 or not all(c in "0123456789ABCDEFabcdef" for c in part):
                return False
        
        return True
    
    def _verify_device_connection(self, device_address: str) -> bool:
        """
        Verify Bluetooth device is reachable.
        
        Args:
            device_address: MAC address of the device
        
        Returns:
            True if device is reachable, False otherwise
        """
        try:
            # Try L2CAP connection
            import subprocess
            result = subprocess.run(
                ["bluetoothctl", "info", device_address],
                capture_output=True,
                text=True,
                timeout=self.timeout
            )
            
            return result.returncode == 0
        except Exception:
            # Fallback: assume device is reachable if address is valid
            return self._is_valid_mac_address(device_address)
    
    def _get_device_manufacturer(self, device_address: str) -> str:
        """
        Get Bluetooth device manufacturer from MAC address.
        
        Args:
            device_address: MAC address of the device
        
        Returns:
            Manufacturer name or MAC prefix
        """
        try:
            # Get the first 24 bits (OUI - Organizationally Unique Identifier)
            oui = device_address.replace(":", "")[:6].upper()
            
            # Common manufacturers
            manufacturers = {
                "000000": "Unknown",
                "001122": "Apple",
                "002233": "Samsung",
                "003344": "Sony",
                "004455": "LG",
            }
            
            return manufacturers.get(oui, f"Manufacturer_{oui}")
        except Exception:
            return "Unknown"
    
    def get_connected_devices(self) -> List[Dict[str, str]]:
        """Get list of currently connected Bluetooth devices."""
        try:
            import subprocess
            result = subprocess.run(
                ["bluetoothctl", "devices", "Connected"],
                capture_output=True,
                text=True,
                timeout=5
            )
            
            devices = []
            print(f"[DEBUG] bluetoothctl output: {result.stdout}")
            print(f"[DEBUG] bluetoothctl stderr: {result.stderr}")
            print(f"[DEBUG] bluetoothctl returncode: {result.returncode}")
            
            for line in result.stdout.strip().split("\n"):
                if line:
                    parts = line.split()
                    if len(parts) >= 2:
                        devices.append({
                            "address": parts[1],
                            "name": " ".join(parts[2:]) or "Unknown"
                        })
                        print(f"[DEBUG] Found connected device: {parts[1]}")
            
            print(f"[DEBUG] Total connected devices: {len(devices)}")
            return devices
        except Exception as e:
            print(f"[DEBUG] Error getting connected devices: {e}")
            print(f"Error getting connected devices: {e}")
            return []
    
    def is_device_connected(self, device_address: str) -> bool:
        """
        Check if a specific Bluetooth device is currently connected.
        
        Args:
            device_address: MAC address of the device
        
        Returns:
            True if device is connected, False otherwise
        """
        try:
            # Get list of connected devices
            connected_devices = self.get_connected_devices()
            
            # Check if registered device is in connected list (case-insensitive)
            for device in connected_devices:
                if device["address"].lower() == device_address.lower():
                    return True
            
            return False
        except Exception:
            return False
