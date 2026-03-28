"""Tests for authentication services."""

import pytest
from app.services.crypto_service import CryptoService
from app.services.bluetooth_service import BluetoothService


def test_crypto_generate_key():
    """Test random key generation."""
    crypto = CryptoService()
    key = crypto.generate_random_key(32)
    assert len(key) == 32
    assert isinstance(key, bytes)


def test_crypto_hash_key():
    """Test key hashing."""
    crypto = CryptoService()
    key = b"test_key_material"
    hash1, salt1 = crypto.hash_key(key)
    hash2, salt2 = crypto.hash_key(key)
    
    # Different salts should produce different hashes
    assert salt1 != salt2
    assert hash1 != hash2


def test_crypto_verify_key():
    """Test key verification."""
    crypto = CryptoService()
    key = b"test_key"
    hash_val, salt = crypto.hash_key(key)
    
    # Should verify correct key
    assert crypto.verify_key(key, hash_val, salt) is True
    
    # Should fail for wrong key
    wrong_key = b"wrong_key"
    assert crypto.verify_key(wrong_key, hash_val, salt) is False


def test_crypto_device_fingerprint():
    """Test device fingerprint generation."""
    crypto = CryptoService()
    device_info1 = {
        "name": "Device",
        "address": "00:11:22:33:44:55",
        "manufacturer": "Apple"
    }
    
    fingerprint = crypto.generate_device_fingerprint(device_info1)
    assert isinstance(fingerprint, str)
    assert len(fingerprint) == 64  # SHA-256 hex string


def test_crypto_encrypt_decrypt():
    """Test AES encryption/decryption."""
    crypto = CryptoService()
    key = crypto.generate_random_key(32)
    plaintext = b"Secret message"
    
    ciphertext = crypto.encrypt_data(plaintext, key)
    decrypted = crypto.decrypt_data(ciphertext, key)
    
    assert decrypted == plaintext
    assert ciphertext != plaintext


def test_bluetooth_mac_validation():
    """Test MAC address validation."""
    bt = BluetoothService()
    
    # Valid MAC
    assert bt._is_valid_mac_address("00:11:22:33:44:55") is True
    
    # Invalid MAC
    assert bt._is_valid_mac_address("00:11:22:33:44") is False
    assert bt._is_valid_mac_address("00:11:22:33:44:5G") is False
    assert bt._is_valid_mac_address("invalid") is False


def test_bluetooth_manufacturer():
    """Test manufacturer extraction from MAC."""
    bt = BluetoothService()
    
    # Test known manufacturer
    manufacturer = bt._get_device_manufacturer("001122FFFFFF")
    assert isinstance(manufacturer, str)


@pytest.mark.asyncio
async def test_mobile_otp_generation():
    """Test OTP generation."""
    from app.services.mobile_service import MobileDeviceService
    
    mobile = MobileDeviceService()
    otp, expiry = mobile.generate_otp(user_id=1, device_id="device1")
    
    assert len(otp) == 6
    assert otp.isdigit()


@pytest.mark.asyncio
async def test_mobile_otp_verification():
    """Test OTP verification."""
    from app.services.mobile_service import MobileDeviceService
    
    mobile = MobileDeviceService()
    user_id = 1
    device_id = "device1"
    
    # Generate OTP
    otp, _ = mobile.generate_otp(user_id, device_id)
    
    # Verify correct OTP
    verified, msg = mobile.verify_otp(user_id, device_id, otp)
    assert verified is True
    
    # Try to verify same OTP again (should fail)
    verified, msg = mobile.verify_otp(user_id, device_id, otp)
    assert verified is False
