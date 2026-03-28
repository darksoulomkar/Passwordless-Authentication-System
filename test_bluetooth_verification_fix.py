#!/usr/bin/env python3
"""
Unit test for Bluetooth verification fix
Tests the exact scenario: register device, then verify it matches
"""

import sys
import os
sys.path.insert(0, '/home/omkar/Downloads/Final_hackathon')

from app.services.bluetooth_service import BluetoothService
from app.services.crypto_service import CryptoService
from unittest.mock import patch, MagicMock

def test_registration_and_verification_match():
    """
    Test that a device fingerprint created during registration
    matches the fingerprint created during verification
    This is the core fix for the bluetooth verification issue
    """
    print("\n" + "="*70)
    print("UNIT TEST: Registration vs Verification Fingerprint Matching")
    print("="*70)
    
    try:
        bt_service = BluetoothService()
        
        # Mock a device that exists
        device_address = "AA:BB:CC:DD:EE:FF"
        device_name = "My Test Headphones"
        
        print(f"\nScenario: User registers a Bluetooth device, then tries to login")
        print(f"Device Address: {device_address}")
        print(f"Device Name: {device_name}")
        
        # REGISTRATION PHASE
        # ==================
        print(f"\n--- REGISTRATION PHASE ---")
        
        # This is what happens during signup/step3-bluetooth
        with patch.object(bt_service, '_verify_device_connection', return_value=True):
            reg_result = bt_service.register_device(device_address, device_name)
        
        if not reg_result['success']:
            print(f"✗ Registration failed: {reg_result['message']}")
            return False
        
        stored_fingerprint = reg_result['device_id']
        print(f"✓ Device registered")
        print(f"  Stored fingerprint: {stored_fingerprint[:32]}...")
        
        # VERIFICATION PHASE (on login)
        # ============================
        print(f"\n--- VERIFICATION PHASE (Login) ---")
        
        # This is what happens during login/step2-bluetooth
        # The key fix: we now pass device_name to verify_device
        with patch.object(bt_service, '_verify_device_connection', return_value=True):
            verify_result = bt_service.verify_device(
                device_address,
                stored_fingerprint,
                device_name  # THE FIX: We now pass device_name!
            )
        
        print(f"✓ Device verification completed")
        print(f"  Result: {verify_result}")
        
        # CHECK RESULTS
        # =============
        print(f"\n--- VERIFICATION RESULTS ---")
        
        if verify_result['verified']:
            print(f"✓ SUCCESS: Device fingerprint verified!")
            print(f"  Message: {verify_result['message']}")
            return True
        else:
            print(f"✗ FAIL: Device fingerprint did not match")
            print(f"  Message: {verify_result['message']}")
            return False
    
    except Exception as e:
        print(f"✗ ERROR: {str(e)}")
        import traceback
        traceback.print_exc()
        return False

def test_without_devicename_fails():
    """
    Test that WITHOUT passing device_name, verification would fail
    This demonstrates why the fix was necessary
    """
    print("\n" + "="*70)
    print("COMPARISON TEST: What happens WITHOUT the fix")
    print("="*70)
    
    try:
        crypto_service = CryptoService()
        
        device_address = "AA:BB:CC:DD:EE:FF"
        device_name = "My Test Device"
        
        print(f"\nDevice: {device_name} ({device_address})")
        
        # During registration - includes name and product
        reg_info = {
            "address": device_address,
            "name": device_name,
            "manufacturer": "Manufacturer_AABBCC",
            "product": device_name
        }
        
        reg_fingerprint = crypto_service.generate_device_fingerprint(reg_info)
        print(f"\nRegistration fingerprint: {reg_fingerprint[:40]}...")
        
        # During verification WITHOUT the fix - missing name and product
        verify_info_broken = {
            "address": device_address,
            "manufacturer": "Manufacturer_AABBCC"
            # Missing: name and product
        }
        
        verify_fingerprint_broken = crypto_service.generate_device_fingerprint(verify_info_broken)
        print(f"Verification fingerprint (WITHOUT fix): {verify_fingerprint_broken[:40]}...")
        
        # During verification WITH the fix - includes name and product
        verify_info_fixed = {
            "address": device_address,
            "name": device_name,
            "manufacturer": "Manufacturer_AABBCC",
            "product": device_name
        }
        
        verify_fingerprint_fixed = crypto_service.generate_device_fingerprint(verify_info_fixed)
        print(f"Verification fingerprint (WITH fix):    {verify_fingerprint_fixed[:40]}...")
        
        print(f"\n--- Results ---")
        
        if reg_fingerprint != verify_fingerprint_broken:
            print(f"✓ WITHOUT fix: Fingerprints DON'T match (❌ verification fails)")
        else:
            print(f"Note: Unexpectedly matched without fix")
        
        if reg_fingerprint == verify_fingerprint_fixed:
            print(f"✓ WITH fix: Fingerprints MATCH (✅ verification succeeds)")
            return True
        else:
            print(f"✗ WITH fix: Fingerprints still don't match")
            return False
    
    except Exception as e:
        print(f"✗ ERROR: {str(e)}")
        return False

def test_database_scenario():
    """
    Test the database scenario:
    1. User registers device - fingerprint stored in DB
    2. User logs in - fingerprint retrieved from DB and verified
    """
    print("\n" + "="*70)
    print("UNIT TEST: Database Scenario (Register then Verify)")
    print("="*70)
    
    try:
        bt_service = BluetoothService()
        
        device_address = "BB:CC:DD:EE:FF:00"
        device_name = "Sony Headphones WH-1000"
        
        print(f"\n1. Registration: Storing fingerprint in database")
        
        # This is what gets stored in BluetoothDevice.device_fingerprint
        with patch.object(bt_service, '_verify_device_connection', return_value=True):
            reg_result = bt_service.register_device(device_address, device_name)
        
        stored_db_fingerprint = reg_result['device_id']
        print(f"   Device address stored: {device_address}")
        print(f"   Device name stored: {device_name}")
        print(f"   Fingerprint stored: {stored_db_fingerprint[:20]}...")
        
        print(f"\n2. Login: Retrieving and verifying fingerprint")
        
        # This is what happens on login step 2
        # We retrieve device_address and device_name from DB
        # We retrieve device_fingerprint from DB
        # We call verify_device with all three (device_address, stored_fingerprint, device_name)
        
        with patch.object(bt_service, '_verify_device_connection', return_value=True):
            verify_result = bt_service.verify_device(
                device_address,              # from DB
                stored_db_fingerprint,       # from DB
                device_name                  # from DB (THE FIX!)
            )
        
        if verify_result['verified']:
            print(f"   ✓ Fingerprint verified successfully")
            return True
        else:
            print(f"   ✗ Fingerprint verification failed: {verify_result['message']}")
            return False
    
    except Exception as e:
        print(f"✗ ERROR: {str(e)}")
        import traceback
        traceback.print_exc()
        return False

def main():
    """Run all unit tests"""
    print("\n" + "="*70)
    print(" BLUETOOTH VERIFICATION FIX - COMPREHENSIVE UNIT TESTS")
    print("="*70)
    
    results = []
    
    # Test 1: Main fix test
    result1 = test_registration_and_verification_match()
    results.append(("Registration vs Verification Match", result1))
    
    # Test 2: Comparison showing why fix was needed
    result2 = test_without_devicename_fails()
    results.append(("Demonstrating the Fix Impact", result2))
    
    # Test 3: Database scenario
    result3 = test_database_scenario()
    results.append(("Database Register-Verify Scenario", result3))
    
    # Summary
    print("\n" + "="*70)
    print(" TEST SUMMARY")
    print("="*70)
    
    for test_name, result in results:
        status = "✓ PASS" if result else "✗ FAIL"
        print(f"{status}: {test_name}")
    
    all_passed = all(result for _, result in results)
    
    if all_passed:
        print("\n" + "="*70)
        print(" ✓ ALL TESTS PASSED - BLUETOOTH VERIFICATION FIX VERIFIED")
        print("="*70)
        print("\nThe fix ensures:")
        print("1. Device fingerprint is consistent between registration and verification")
        print("2. The device_name parameter must be passed to verify_device()")
        print("3. Both registration and verification use identical fingerprint generation")
        print("4. Login step 2 now correctly verifies registered Bluetooth devices")
    else:
        print("\n✗ SOME TESTS FAILED")
    
    print("="*70 + "\n")
    
    return all_passed

if __name__ == "__main__":
    success = main()
    sys.exit(0 if success else 1)
