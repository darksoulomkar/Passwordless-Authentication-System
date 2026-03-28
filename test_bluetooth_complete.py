#!/usr/bin/env python3
"""
Complete Bluetooth Verification Test
Creates a user with all authentication factors and tests the full login flow
"""

import requests
import json
import sqlite3
import tempfile
import os
from datetime import datetime

API_BASE = "http://localhost:8000/api/v1"
CONNECTED_DEVICE_MAC = "68:87:1C:46:C6:1A"
CONNECTED_DEVICE_NAME = "motorola edge 30 fusion"

def cleanup_database():
    """Remove users that conflict with our test"""
    print("\n[Cleanup] Removing conflicting Bluetooth device registration...")
    try:
        db = sqlite3.connect('auth.db')
        cursor = db.cursor()
        # Delete Bluetooth device for user 1 (darksoul_omkar) to avoid UNIQUE conflict
        cursor.execute("DELETE FROM bluetooth_devices WHERE device_address = ?", (CONNECTED_DEVICE_MAC,))
        db.commit()
        db.close()
        print("✓ Cleaned up old registrations")
    except Exception as e:
        print(f"⚠ Cleanup issue: {e}")

def create_complete_user():
    """Create a test user with all authentication factors"""
    print("\n" + "="*70)
    print("STEP 1: Create Complete Test User")
    print("="*70)
    
    import uuid
    unique_id = str(uuid.uuid4())[:8]
    username = f"complete_test_{unique_id}"
    email = f"complete_{unique_id}@test.com"
    password = "TestPassword123!"
    
    print(f"\nUsername: {username}")
    print(f"Email: {email}")
    
    # Step 1: Create user
    print(f"\n→ Creating user account...")
    response = requests.post(f"{API_BASE}/auth/signup/step1", json={
        "username": username,
        "email": email,
        "password": password,
        "confirm_password": password
    })
    
    if response.status_code != 200:
        print(f"❌ User creation failed: {response.status_code}")
        print(f"   {response.json()}")
        return None
    
    user_data = response.json()
    user_id = user_data.get('user_id')
    print(f"✓ User created with ID={user_id}")
    
    # Step 2: Register pendrive
    print(f"\n→ Registering pendrive...")
    temp_usb = tempfile.mkdtemp(prefix="test_usb_")
    
    response = requests.post(f"{API_BASE}/auth/signup/step2-pendrive", json={
        "user_id": user_id,
        "usb_path": temp_usb
    })
    
    if response.status_code != 200:
        print(f"❌ Pendrive registration failed: {response.status_code}")
        print(f"   {response.json()}")
        return None
    
    print(f"✓ Pendrive registered at {temp_usb}")
    
    # Step 3: Register Bluetooth device
    print(f"\n→ Registering Bluetooth device...")
    print(f"   MAC: {CONNECTED_DEVICE_MAC}")
    print(f"   Name: {CONNECTED_DEVICE_NAME}")
    
    response = requests.post(f"{API_BASE}/auth/signup/step3-bluetooth", json={
        "user_id": user_id,
        "device_address": CONNECTED_DEVICE_MAC,
        "device_name": CONNECTED_DEVICE_NAME
    })
    
    if response.status_code != 200:
        print(f"❌ Bluetooth registration failed: {response.status_code}")
        print(f"   {response.json()}")
        return None
    
    print(f"✓ Bluetooth device registered")
    
    # Step 4: Register facial features (using dummy image)
    print(f"\n→ Registering facial features...")
    # Create a dummy image for testing
    try:
        import base64
        # Minimal valid JPEG (1x1 pixel)
        dummy_jpg = base64.b64decode(
            '/9j/4AAQSkZJRgABAQEAYABgAAD/2wBDAAgGBgcGBQgHBwcJCQgKDBQNDAsLDBkSEw8UHRofHh0aHBwgJC4nICIsIxwcKDcpLDAxNDQ0Hyc5PTgyPC4zNDL/2wBDAQkJCQwLDBgNDRgyIRwhMjIyMjIyMjIyMjIyMjIyMjIyMjIyMjIyMjIyMjIyMjIyMjIyMjIyMjIyMjIyMjIyMjL/wAARCAABAAEDASIAAhEBAxEB/8QAFQABAQAAAAAAAAAAAAAAAAAAAAv/xAAUEAEAAAAAAAAAAAAAAAAAAAAA/8VAFQEBAQAAAAAAAAAAAAAAAAAAAAX/xAAUEQEAAAAAAAAAAAAAAAAAAAAA/9oADAMBAAIRAxEAPwCwAA8A/9k='
        )
        
        # Save to temp file
        temp_img = tempfile.NamedTemporaryFile(suffix='.jpg', delete=False)
        temp_img.write(dummy_jpg)
        temp_img.close()
        
        # Upload as facial features
        with open(temp_img.name, 'rb') as img_file:
            response = requests.post(
                f"{API_BASE}/auth/signup/step4-facial",
                files={"image": ("face.jpg", img_file, "image/jpeg")},
                data={"user_id": user_id}
            )
        
        os.unlink(temp_img.name)
        
        if response.status_code != 200:
            print(f"⚠ Facial registration failed (non-critical): {response.status_code}")
            # Don't fail here - facial is optional for this test
        else:
            print(f"✓ Facial features registered")
    except Exception as e:
        print(f"⚠ Facial registration skipped: {e}")
    
    return {
        "username": username,
        "password": password,
        "user_id": user_id,
        "usb_path": temp_usb
    }

def test_login_complete(user_data):
    """Test complete login flow with Bluetooth verification"""
    print("\n" + "="*70)
    print("STEP 2: Test Complete Login Flow")
    print("="*70)
    
    username = user_data['username']
    password = user_data['password']
    usb_path = user_data['usb_path']
    
    # Step 1: Pendrive verification
    print(f"\n→ Login Step 1: Pendrive Verification")
    print(f"   Username: {username}")
    print(f"   USB Path: {usb_path}")
    
    response = requests.post(f"{API_BASE}/auth/login/step1-pendrive", json={
        "username": username,
        "password": password,
        "usb_path": usb_path
    })
    
    if response.status_code != 200:
        print(f"❌ FAILED: {response.status_code}")
        print(f"   {response.json()}")
        return False
    
    result = response.json()
    if not result.get('success'):
        print(f"❌ FAILED: {result.get('message')}")
        return False
    
    session_token = result.get('session_token')
    print(f"✓ Pendrive verified")
    print(f"  Session Token: {session_token[:20]}...")
    
    # Step 2: Bluetooth verification
    print(f"\n→ Login Step 2: Bluetooth Device Verification")
    print(f"   Expected MAC: {CONNECTED_DEVICE_MAC}")
    
    response = requests.post(f"{API_BASE}/auth/login/step2-bluetooth", json={
        "session_token": session_token
    })
    
    if response.status_code != 200:
        print(f"❌ FAILED: {response.status_code}")
        print(f"   {response.json()}")
        return False
    
    result = response.json()
    print(f"\nBluetooth Verification Response:")
    print(f"  success: {result.get('success')}")
    print(f"  device_found: {result.get('device_found')}")
    print(f"  message: {result.get('message')}")
    
    if result.get('device_found'):
        print(f"\n✅ SUCCESS! Bluetooth device verified and connected!")
        print(f"   Device Name: {result.get('device_name')}")
        return True
    else:
        print(f"\n❌ FAILED: Device not detected as connected")
        print(f"  device_address: {result.get('device_address')}")
        print(f"  device_name: {result.get('device_name')}")
        print(f"  next_step: {result.get('next_step')}")
        return False

def main():
    print("\n" + "="*70)
    print(" COMPLETE BLUETOOTH VERIFICATION TEST")
    print("="*70)
    print(f"Time: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")
    print(f"Connected BT Device: {CONNECTED_DEVICE_MAC} ({CONNECTED_DEVICE_NAME})")
    
    # Clean up conflicts
    cleanup_database()
    
    # Create complete user
    user_data = create_complete_user()
    if not user_data:
        print("\n❌ Failed to create test user")
        return False
    
    # Test login with Bluetooth
    success = test_login_complete(user_data)
    
    # Summary
    print("\n" + "="*70)
    print(" TEST RESULT")
    print("="*70)
    
    if success:
        print("\n✅ BLUETOOTH VERIFICATION IS WORKING!")
        print("   The connected device was properly detected and verified.")
        print("   Auto-detection and auto-advance should work on the frontend.")
    else:
        print("\n❌ BLUETOOTH VERIFICATION FAILED")
        print("   Please check:")
        print("   1. Device is still connected to the system")
        print("   2. MAC address matches exactly: " + CONNECTED_DEVICE_MAC)
        print("   3. Run: bluetoothctl devices Connected")
        print("   4. Check database: SELECT * FROM bluetooth_devices;")
    
    print("\n" + "="*70 + "\n")
    
    return success

if __name__ == "__main__":
    success = main()
    exit(0 if success else 1)
