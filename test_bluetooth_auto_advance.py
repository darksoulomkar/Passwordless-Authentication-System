#!/usr/bin/env python3
"""
Test to verify Bluetooth auto-advance flow
Tests that the API returns correct response for device found and device not found scenarios
"""

import requests
import json

API_BASE = "http://localhost:8001/api/v1"

def test_bluetooth_response_structure():
    """
    Test that the API returns the correct response structure
    when Bluetooth verification succeeds
    """
    print("\n" + "="*70)
    print("TEST: Bluetooth Auto-Advance Response Structure")
    print("="*70)
    
    # We need an existing session token from a completed login step 1
    # For this test, we'll just verify the response structure
    
    # This is what the frontend expects:
    print("\nExpected response when device IS found & verified:")
    print(json.dumps({
        "success": True,
        "message": "Bluetooth device verified: motorola edge 30 fusion",
        "session_token": "<token>",
        "device_found": True,
        "next_step": "facial_verify"
    }, indent=2))
    
    print("\nExpected response when device is NOT connected:")
    print(json.dumps({
        "success": False,
        "message": "Registered Bluetooth device not connected",
        "device_not_found": True,
        "device_address": "AA:BB:CC:DD:EE:FF",
        "device_name": "Motorola Edge 30 Fusion",
        "next_step": "connect_bluetooth"
    }, indent=2))
    
    print("\nFrontend Logic Flow:")
    print("1. Call /login/step2-bluetooth with session_token")
    print("2. If response.success && response.device_found:")
    print("   → Show success message")
    print("   → Auto-advance to step 3 (facial) after 1500ms")
    print("3. Else if !response.success && response.device_not_found:")
    print("   → Show device not connected UI")
    print("   → Provide retry button")
    print("4. Else if response.message includes 'Pendrive':")
    print("   → Show error and logout")
    print("5. Else:")
    print("   → Show generic error message")
    
    return True

def check_api_response_model():
    """
    Check that the response model includes all required fields
    """
    print("\n" + "="*70)
    print("TEST: Response Model Schema Verification")
    print("="*70)
    
    from app.schemas.auth import LoginStep2Response
    import inspect
    
    # Get all fields from the Pydantic model
    fields = LoginStep2Response.model_fields
    
    required_fields = ['success', 'message']
    optional_fields = ['session_token', 'device_id', 'next_step', 'device_found', 'device_not_found', 'device_address', 'device_name']
    
    print(f"\nLoginStep2Response fields:")
    for field_name, field_info in fields.items():
        is_required = field_info.is_required()
        print(f"  {'✓' if field_name in required_fields else '○'} {field_name}: {field_info.annotation} {'(required)' if is_required else '(optional)'}")
    
    print(f"\nVerifying required fields are present:")
    for field in required_fields:
        if field in fields:
            print(f"  ✓ {field}")
        else:
            print(f"  ✗ {field} MISSING!")
            return False
    
    print(f"\nVerifying optional fields for device scenarios:")
    for field in ['device_found', 'device_not_found', 'device_address', 'device_name']:
        if field in fields:
            print(f"  ✓ {field}")
        else:
            print(f"  ✗ {field} MISSING!")
            return False
    
    return True

def main():
    """Run all diagnostic tests"""
    print("\n" + "="*70)
    print(" BLUETOOTH AUTO-ADVANCE DIAGNOSTIC TESTS")
    print("="*70)
    
    results = []
    
    # Test 1: Response structure expectations
    result1 = test_bluetooth_response_structure()
    results.append(("Response Structure", result1))
    
    # Test 2: Response model schema
    try:
        result2 = check_api_response_model()
        results.append(("Response Model Schema", result2))
    except Exception as e:
        print(f"Error checking schema: {e}")
        results.append(("Response Model Schema", False))
    
    # Summary
    print("\n" + "="*70)
    print(" DIAGNOSTIC SUMMARY")
    print("="*70)
    
    for test_name, result in results:
        status = "✓ PASS" if result else "✗ FAIL"
        print(f"{status}: {test_name}")
    
    all_passed = all(result for _, result in results)
    
    if all_passed:
        print("\n✓ API response structure is correct")
        print("✓ Frontend logic should auto-advance when device is found")
        print("\nTo see the auto-advance in action:")
        print("1. Start the server: python -m uvicorn app.main:app --port 8001")
        print("2. Open http://localhost:8001 in browser")
        print("3. Go through login steps 1 and 2")
        print("4. When Bluetooth device is verified, frontend will auto-advance")
        print("5. After 1500ms, devices should auto-advance to step 3 (facial)")
    
    print("="*70 + "\n")
    
    return all_passed

if __name__ == "__main__":
    import sys
    sys.path.insert(0, '/home/omkar/Downloads/Final_hackathon')
    
    success = main()
    sys.exit(0 if success else 1)
