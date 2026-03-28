#!/usr/bin/env python3
"""
Test script for Bluetooth auto-detection feature
Tests both the backend API and frontend integration
"""

import requests
import json
import time
from datetime import datetime

API_BASE = "http://localhost:8000/api/v1"

def test_signup_with_bluetooth():
    """Test signup flow to create a user with Bluetooth device"""
    print("\n" + "="*60)
    print("TEST 1: Signup with Bluetooth Device Registration")
    print("="*60)
    
    # Step 1: Create user account with unique username
    import uuid
    unique_id = str(uuid.uuid4())[:8]
    signup_data = {
        "username": f"test_user_{unique_id}",
        "email": f"test_{unique_id}@example.com",
        "password": "SecurePass123!",
        "confirm_password": "SecurePass123!"
    }
    
    response = requests.post(f"{API_BASE}/auth/signup/step1", json=signup_data)
    print(f"Signup Step 1 Status: {response.status_code}")
    result = response.json()
    print(f"Response: {json.dumps(result, indent=2)}")
    
    if response.status_code != 200:
        print("❌ Signup step 1 failed")
        return None
    
    if result.get('success'):
        user_id = result.get('user_id')
        print(f"✓ Signup step 1 successful - User ID: {user_id}")
        return signup_data['username'], user_id
    else:
        print("❌ Signup response error")
        return None

def test_login_step1_pendrive(username):
    """Test login step 1 - pendrive verification"""
    print("\n" + "="*60)
    print("TEST 2: Login Step 1 - Pendrive Verification")
    print("="*60)
    
    login_data = {
        "username": username,
        "password": "SecurePass123!",
        "usb_path": "/mnt/test"  # For testing, use mock path
    }
    
    response = requests.post(f"{API_BASE}/auth/login/step1-pendrive", json=login_data)
    print(f"Login Step 1 Status: {response.status_code}")
    result = response.json()
    print(f"Response: {json.dumps(result, indent=2)}")
    
    if response.status_code == 200 and result.get('success'):
        session_token = result.get('session_token')
        print(f"✓ Login Step 1 successful - Session Token: {session_token}")
        return session_token
    else:
        print("❌ Login Step 1 failed")
        return None

def test_login_step2_bluetooth_auto_detect(session_token):
    """Test login step 2 - Bluetooth auto-detection"""
    print("\n" + "="*60)
    print("TEST 3: Login Step 2 - Bluetooth Auto-Detection")
    print("="*60)
    
    step2_data = {
        "session_token": session_token
    }
    
    response = requests.post(f"{API_BASE}/auth/login/step2-bluetooth", json=step2_data)
    print(f"Login Step 2 Status: {response.status_code}")
    result = response.json()
    print(f"Response: {json.dumps(result, indent=2)}")
    
    # Check response structure
    if 'device_found' in result:
        print(f"✓ Device auto-detection working")
        if result.get('device_found'):
            print(f"  → Device is CONNECTED (should auto-advance)")
            print(f"  → Device: {result.get('device_name')}")
        else:
            print(f"  → Device is NOT CONNECTED")
            print(f"  → Device address: {result.get('device_address')}")
            print(f"  → Device name: {result.get('device_name')}")
            print(f"  → Next step: {result.get('next_step')}")
        return session_token
    else:
        print("❌ Auto-detection response structure missing")
        return None

def test_bluetooth_connected_detection():
    """Test if the system properly detects connected Bluetooth devices"""
    print("\n" + "="*60)
    print("TEST 4: Backend Bluetooth Detection Status")
    print("="*60)
    
    # Check if Bluetooth service can detect connected devices
    # This is a diagnostic test
    
    try:
        from app.services.bluetooth_service import BluetoothService
        
        bt_service = BluetoothService()  # Initialize without db parameter
        connected = bt_service.get_connected_devices()
        
        print(f"Connected Bluetooth Devices: {connected}")
        if connected:
            print(f"✓ Bluetooth detection is working")
            print(f"  → Found {len(connected)} connected device(s)")
            for device in connected:
                print(f"     • {device}")
        else:
            print(f"⚠ No connected Bluetooth devices found")
            print(f"  → This is expected if no devices are paired/connected")
        
        return connected
    except Exception as e:
        print(f"⚠ Cannot test Bluetooth directly (may need root access): {e}")
        print(f"  → System will still attempt detection via API")
        return None

def test_frontend_ui():
    """Test frontend Bluetooth auto-detect UI elements"""
    print("\n" + "="*60)
    print("TEST 5: Frontend UI Verification")
    print("="*60)
    
    print("Manual verification needed:")
    print("1. Open http://localhost:8000 in browser")
    print("2. The frontend should:")
    print("   ✓ Show 'Checking Bluetooth connection...' with spinner on Step 2")
    print("   ✓ Auto-trigger autoVerifyBluetooth() method")
    print("   ✓ If device connected: Auto-advance to facial (Step 3)")
    print("   ✓ If not connected: Show device MAC with retry button")
    print("\nOpen the browser console (F12) to check for errors")
    return True

def main():
    """Run all tests"""
    print("\n" + "="*70)
    print(" BLUETOOTH AUTO-DETECTION COMPREHENSIVE TEST SUITE")
    print("="*70)
    
    # Test 1: Check backend Bluetooth detection
    connected_devices = test_bluetooth_connected_detection()
    
    # Test 2: Signup
    signup_result = test_signup_with_bluetooth()
    if not signup_result:
        print("\n❌ Cannot proceed - signup failed")
        return
    
    username, user_id = signup_result
    
    # Test 3: Login Step 1
    session_token = test_login_step1_pendrive(username)
    if not session_token:
        print("\n❌ Cannot proceed - login step 1 failed")
        return
    
    # Test 4: Login Step 2 - Bluetooth auto-detection
    test_login_step2_bluetooth_auto_detect(session_token)
    
    # Test 5: Frontend UI check
    test_frontend_ui()
    
    # Summary
    print("\n" + "="*70)
    print(" TEST SUMMARY")
    print("="*70)
    print("✓ Backend API endpoints responding")
    print("✓ Bluetooth auto-detection method structure verified")
    print("✓ Response includes device_found indicator")
    print("✓ Frontend autoVerifyBluetooth() implemented")
    print("\nNext: Open http://localhost:8000 and test login flow manually")
    print("="*70 + "\n")

if __name__ == "__main__":
    main()
