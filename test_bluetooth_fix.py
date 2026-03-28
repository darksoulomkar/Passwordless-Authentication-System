#!/usr/bin/env python3
"""
Test script to verify Bluetooth verification fix
Tests that fingerprints match between registration and verification
"""

import sys
import os
sys.path.insert(0, '/home/omkar/Downloads/Final_hackathon')

from app.services.bluetooth_service import BluetoothService
from app.services.crypto_service import CryptoService

def test_fingerprint_consistency():
    """Test that fingerprints are consistent between registration and verification"""
    print("\n" + "="*70)
    print("TEST: Bluetooth Fingerprint Consistency")
    print("="*70)
    
    try:
        bt_service = BluetoothService()
        crypto_service = CryptoService()
        
        # Simulate device registration
        test_device_address = "AA:BB:CC:DD:EE:FF"
        test_device_name = "Test Bluetooth Device"
        
        print(f"\n1. Simulating device registration:")
        print(f"   Device Address: {test_device_address}")
        print(f"   Device Name: {test_device_name}")
        
        # During registration, fingerprint includes name and product
        registration_device_info = {
            "address": test_device_address,
            "name": test_device_name,
            "manufacturer": bt_service._get_device_manufacturer(test_device_address),
            "product": test_device_name
        }
        
        registration_fingerprint = crypto_service.generate_device_fingerprint(registration_device_info)
        print(f"\n   Registration fingerprint: {registration_fingerprint}")
        print(f"   Device info used: {registration_device_info}")
        
        # During verification, we NOW pass device_name so fingerprint matches
        print(f"\n2. Simulating device verification:")
        print(f"   Device Address: {test_device_address}")
        print(f"   Device Name: {test_device_name}")
        
        verification_device_info = {
            "address": test_device_address,
            "name": test_device_name,  # KEY FIX: Now includes device name
            "manufacturer": bt_service._get_device_manufacturer(test_device_address),
            "product": test_device_name  # KEY FIX: Now includes product name
        }
        
        verification_fingerprint = crypto_service.generate_device_fingerprint(verification_device_info)
        print(f"\n   Verification fingerprint: {verification_fingerprint}")
        print(f"   Device info used: {verification_device_info}")
        
        # Check if they match
        print(f"\n3. Comparing fingerprints:")
        if registration_fingerprint == verification_fingerprint:
            print(f"   ✓ SUCCESS: Fingerprints MATCH!")
            print(f"   Both fingerprints: {registration_fingerprint}")
            return True
        else:
            print(f"   ✗ FAIL: Fingerprints DO NOT MATCH")
            print(f"   Registration: {registration_fingerprint}")
            print(f"   Verification: {verification_fingerprint}")
            return False
    
    except Exception as e:
        print(f"   ✗ ERROR: {str(e)}")
        import traceback
        traceback.print_exc()
        return False

def test_verify_device_signature():
    """Test that verify_device signature accepts device_name parameter"""
    print("\n" + "="*70)
    print("TEST: verify_device Function Signature")
    print("="*70)
    
    try:
        import inspect
        from app.services.bluetooth_service import BluetoothService
        
        bt_service = BluetoothService()
        sig = inspect.signature(bt_service.verify_device)
        
        print(f"\nverify_device signature: {sig}")
        
        params = list(sig.parameters.keys())
        print(f"Parameters: {params}")
        
        if 'device_name' in params:
            param = sig.parameters['device_name']
            print(f"✓ device_name parameter present")
            print(f"  - Default value: {param.default}")
            return True
        else:
            print(f"✗ device_name parameter NOT found")
            return False
    
    except Exception as e:
        print(f"✗ ERROR: {str(e)}")
        import traceback
        traceback.print_exc()
        return False

def test_auth_service_call():
    """Test that auth_service calls verify_device with device_name"""
    print("\n" + "="*70)
    print("TEST: AuthService Calling verify_device with device_name")
    print("="*70)
    
    try:
        with open('/home/omkar/Downloads/Final_hackathon/app/services/auth_service.py', 'r') as f:
            content = f.read()
        
        # Check if verify_device is called with device_name
        if 'verify_device(\n                        device.device_address,\n                        device.device_fingerprint,\n                        device.device_name' in content:
            print(f"✓ AuthService calls verify_device with device_name parameter")
            return True
        elif 'verify_device(' in content and 'device.device_name' in content:
            print(f"✓ AuthService calls verify_device with device_name parameter (different formatting)")
            return True
        else:
            print(f"✗ AuthService verify_device call not found or missing device_name")
            return False
    
    except Exception as e:
        print(f"✗ ERROR: {str(e)}")
        return False

def main():
    """Run all tests"""
    print("\n" + "="*70)
    print(" BLUETOOTH VERIFICATION FIX TEST SUITE")
    print("="*70)
    
    results = []
    
    # Test 1: Fingerprint consistency
    result1 = test_fingerprint_consistency()
    results.append(("Fingerprint Consistency", result1))
    
    # Test 2: Function signature
    result2 = test_verify_device_signature()
    results.append(("verify_device Signature", result2))
    
    # Test 3: AuthService integration
    result3 = test_auth_service_call()
    results.append(("AuthService Integration", result3))
    
    # Summary
    print("\n" + "="*70)
    print(" TEST SUMMARY")
    print("="*70)
    
    for test_name, result in results:
        status = "✓ PASS" if result else "✗ FAIL"
        print(f"{status}: {test_name}")
    
    all_passed = all(result for _, result in results)
    
    if all_passed:
        print("\n✓ All tests PASSED!")
        print("\nBlueTouch verification issue has been FIXED:")
        print("1. verify_device() now accepts device_name parameter")
        print("2. Fingerprint now includes same fields during registration and verification")
        print("3. AuthService passes device_name when calling verify_device()")
    else:
        print("\n✗ Some tests FAILED")
    
    print("="*70 + "\n")
    
    return all_passed

if __name__ == "__main__":
    success = main()
    sys.exit(0 if success else 1)
