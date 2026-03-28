import os
import hashlib
import secrets
from typing import Tuple
from app.core.config import get_settings


class CryptoService:
    """Service for cryptographic operations and key management."""
    
    def __init__(self):
        self.settings = get_settings()
    
    @staticmethod
    def generate_random_key(size: int = 32) -> bytes:
        """Generate a random cryptographic key."""
        return secrets.token_bytes(size)
    
    @staticmethod
    def hash_key(key: bytes, salt: str = None) -> Tuple[str, str]:
        """
        Hash a key using SHA-512 with salt.
        
        Args:
            key: The key to hash
            salt: Optional salt, generates new one if not provided
        
        Returns:
            Tuple of (key_hash, salt)
        """
        if salt is None:
            salt = secrets.token_hex(64)
        
        key_bytes = key if isinstance(key, bytes) else key.encode()
        hash_object = hashlib.sha512(salt.encode() + key_bytes)
        key_hash = hash_object.hexdigest()
        
        return key_hash, salt
    
    @staticmethod
    def verify_key(provided_key: bytes, stored_hash: str, salt: str) -> bool:
        """
        Verify a provided key against stored hash.
        
        Args:
            provided_key: The key to verify
            stored_hash: The stored hash
            salt: The salt used for hashing
        
        Returns:
            True if key matches, False otherwise
        """
        computed_hash, _ = CryptoService.hash_key(provided_key, salt)
        return secrets.compare_digest(computed_hash, stored_hash)
    
    @staticmethod
    def generate_device_fingerprint(device_info: dict) -> str:
        """
        Generate a fingerprint from device information.
        
        Args:
            device_info: Dictionary with device hardware information
        
        Returns:
            Device fingerprint hash
        """
        device_string = "".join([
            str(device_info.get("name", "")),
            str(device_info.get("address", "")),
            str(device_info.get("manufacturer", "")),
            str(device_info.get("product", "")),
        ])
        
        return hashlib.sha256(device_string.encode()).hexdigest()
    
    @staticmethod
    def encrypt_data(data: bytes, key: bytes) -> bytes:
        """
        Encrypt data using AES-GCM.
        
        Args:
            data: Data to encrypt
            key: Encryption key (must be 32 bytes for AES-256)
        
        Returns:
            Encrypted data with IV prepended
        """
        from cryptography.hazmat.primitives.ciphers.aead import AESGCM
        
        iv = os.urandom(12)  # 96-bit IV for GCM
        cipher = AESGCM(key)
        ciphertext = cipher.encrypt(iv, data, None)
        
        return iv + ciphertext
    
    @staticmethod
    def decrypt_data(encrypted_data: bytes, key: bytes) -> bytes:
        """
        Decrypt data using AES-GCM.
        
        Args:
            encrypted_data: Encrypted data with IV prepended
            key: Decryption key
        
        Returns:
            Decrypted data
        """
        from cryptography.hazmat.primitives.ciphers.aead import AESGCM
        
        iv = encrypted_data[:12]
        ciphertext = encrypted_data[12:]
        cipher = AESGCM(key)
        plaintext = cipher.decrypt(iv, ciphertext, None)
        
        return plaintext
