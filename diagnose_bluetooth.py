#!/usr/bin/env python3
"""
Bluetooth Verification Diagnostic Tool
Helps debug why Bluetooth verification is failing
"""

import subprocess
import json
import requests
from datetime import datetime

API_BASE = "http://localhost:8000/api/v1"

def get_connected_bluetooth_devices():
    """Get currently connected Bluetooth devices from system"""
    print("\n" + "="*70)
    print("STEP 1: Check System Bluetooth Devices")
    print("="*70)
    
    try:
        result = subprocess.run(
            ["bluetoothctl", "devices", "Connected"],
            capture_output=True,
            text=True,
            timeout=5
        )
        
        if result.returncode != 0:
            print(f"❌ bluetoothctl command failed: {result.stderr}")
            return []
        
        devices = []
        print(f"\n✓ Connected devices found:")
        for line in result.stdout.strip().split("\n"):
            if line:
                parts = line.split()
                if len(parts) >= 2:
                    mac = parts[1]
                    name = " ".join(parts[2:]) if len(parts) > 2 else "Unknown"
                    print(f"  • MAC: {mac} | Name: {name}")
                    devices.append({
                        "address": mac,
                        "name": name
                    })
        
        return devices
    except Exception as e:
        print(f"❌ Error getting Bluetooth devices: {e}")
        return []

def create_test_user_with_bluetooth(device_mac, device_name):
    """Create a test user and register the connected Bluetooth device"""
    print("\n" + "="*70)
    print("STEP 2: Create Test User & Register Bluetooth Device")
    print("="*70)
    
    import uuid
    unique_id = str(uuid.uuid4())[:8]
    username = f"bttest_{unique_id}"
    email = f"bttest_{unique_id}@test.com"
    password = "TestPass123!"
    
    # Step 1: Create user
    print(f"\n→ Creating user: {username}")
    response = requests.post(f"{API_BASE}/auth/signup/step1", json={
        "username": username,
        "email": email,
        "password": password,
        "confirm_password": password
    })
    
    if response.status_code != 200:
        print(f"❌ User creation failed: {response.status_code}")
        print(f"   Response: {response.json()}")
        return None
    
    user_data = response.json()
    user_id = user_data.get('user_id')
    print(f"✓ User created: ID={user_id}")
    
    # Step 2: Register pendrive
    print(f"\n→ Registering pendrive key")
    # Try to find a valid USB path or create a temp mount point
    import os
    import tempfile
    
    # Create a temporary USB directory for testing
    temp_usb = tempfile.mkdtemp(prefix="test_usb_")
    usb_path = temp_usb
    
    try:
        response = requests.post(f"{API_BASE}/auth/signup/step2-pendrive", json={
            "user_id": user_id,
            "usb_path": usb_path
        })
        
        if response.status_code != 200:
            print(f"❌ Pendrive registration failed: {response.status_code}")
            print(f"   Response: {response.json()}")
            # Cleanup
            try:
                os.rmdir(temp_usb)
            except:
                pass
            return None
        
        print(f"✓ Pendrive registered (path: {usb_path})")
    except Exception as e:
        print(f"❌ Error registering pendrive: {e}")
        return None
    
    # Step 3: Register Bluetooth device
    print(f"\n→ Registering Bluetooth device")
    print(f"   MAC Address: {device_mac}")
    print(f"   Device Name: {device_name}")
    
    response = requests.post(f"{API_BASE}/auth/signup/step3-bluetooth", json={
        "user_id": user_id,
        "device_address": device_mac,
        "device_name": device_name
    })
    
    if response.status_code != 200:
        print(f"❌ Bluetooth device registration failed: {response.status_code}")
        print(f"   Response: {response.json()}")
        return None
    
    print(f"✓ Bluetooth device registered")
    
    return {
        "username": username,
        "password": password,
        "user_id": user_id,
        "device_mac": device_mac,
        "device_name": device_name,
        "usb_path": usb_path
    }

def test_bluetooth_verification(username, password, user_id, device_mac, usb_path):
    """Test the complete login flow with Bluetooth verification"""
    print("\n" + "="*70)
    print("STEP 3: Test Login with Bluetooth Verification")
    print("="*70)
    
    # Step 1: Pendrive verification
    print(f"\n→ Step 1: Verify Pendrive")
    response = requests.post(f"{API_BASE}/auth/login/step1-pendrive", json={
        "username": username,
        "password": password,
        "usb_path": usb_path
    })
    
    if response.status_code != 200:
        print(f"❌ Pendrive verification failed: {response.status_code}")
        print(f"   Response: {response.json()}")
        return False
    
    login_result = response.json()
    if not login_result.get('success'):
        print(f"❌ Login failed: {login_result.get('message')}")
        return False
    
    session_token = login_result.get('session_token')
    print(f"✓ Pendrive verified, Session Token: {session_token}")
    
    # Step 2: Bluetooth verification
    print(f"\n→ Step 2: Verify Bluetooth Device")
    print(f"   Expected MAC: {device_mac}")
    
    response = requests.post(f"{API_BASE}/auth/login/step2-bluetooth", json={
        "session_token": session_token
    })
    
    if response.status_code != 200:
        print(f"❌ Bluetooth verification request failed: {response.status_code}")
        print(f"   Response: {response.json()}")
        return False
    
    bt_result = response.json()
    print(f"\nBluetooth Verification Response:")
    print(f"  success: {bt_result.get('success')}")
    print(f"  device_found: {bt_result.get('device_found')}")
    print(f"  message: {bt_result.get('message')}")
    
    if bt_result.get('device_found'):
        print(f"\n✓ SUCCESS: Device verified and connected!")
        return True
    else:
        print(f"\n❌ FAILURE: Device not detected as connected")
        print(f"  device_address: {bt_result.get('device_address')}")
        print(f"  device_name: {bt_result.get('device_name')}")
        print(f"  next_step: {bt_result.get('next_step')}")
        return False

def test_bluetooth_service_directly():
    """Test the Bluetooth service directly to see what's happening"""
    print("\n" + "="*70)
    print("STEP 4: Direct Bluetooth Service Test")
    print("="*70)
    
    try:
        from app.services.bluetooth_service import BluetoothService
        
        bt_service = BluetoothService()
        
        print("\n→ get_connected_devices():")
        connected = bt_service.get_connected_devices()
        print(f"  Result: {json.dumps(connected, indent=2)}")
        
        if connected:
            test_mac = connected[0]['address']
            print(f"\n→ is_device_connected('{test_mac}'):")
            is_connected = bt_service.is_device_connected(test_mac)
            print(f"  Result: {is_connected}")
            
            # Test different MAC formats
            print(f"\n→ Testing MAC address format consistency:")
            print(f"  Lower: {test_mac.lower()} → {bt_service.is_device_connected(test_mac.lower())}")
            print(f"  Upper: {test_mac.upper()} → {bt_service.is_device_connected(test_mac.upper())}")
            print(f"  Original: {test_mac} → {bt_service.is_device_connected(test_mac)}")
    
    except Exception as e:
        print(f"❌ Error testing Bluetooth service: {e}")
        import traceback
        traceback.print_exc()

def main():
    """Run diagnostic tests"""
    print("\n" + "="*70)
    print(" BLUETOOTH VERIFICATION DIAGNOSTIC TOOL")
    print("="*70)
    print(f"Time: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")
    
    # Test Bluetooth service directly first
    test_bluetooth_service_directly()
    
    # Get connected devices from system
    connected_devices = get_connected_bluetooth_devices()
    
    if not connected_devices:
        print("\n⚠️  No connected Bluetooth devices found")
        print("   Please connect a Bluetooth device to your system and try again")
        return
    
    # Create test user with first connected device
    device = connected_devices[0]
    user_data = create_test_user_with_bluetooth(device['address'], device['name'])
    
    if not user_data:
        print("\n❌ Failed to create test user")
        return
    
    # Test login with Bluetooth verification
    success = test_bluetooth_verification(
        user_data['username'],
        user_data['password'],
        user_data['user_id'],
        user_data['device_mac'],
        user_data['usb_path']
    )
    
    # Summary
    print("\n" + "="*70)
    print(" DIAGNOSTIC SUMMARY")
    print("="*70)
    
    if success:
        print("✓ Bluetooth verification is working correctly!")
        print("  The device was detected and verified successfully.")
    else:
        print("❌ Bluetooth verification failed")
        print("  DEBUG INFORMATION:")
        print("  1. Check if device MAC address matches exactly (case-sensitive)")
        print("  2. Verify bluetoothctl shows device in 'Connected' state")
        print("  3. Check database to see what MAC was stored")
        print("  4. Try reconnecting the Bluetooth device")
    
    print("\n" + "="*70 + "\n")

if __name__ == "__main__":
    main()
