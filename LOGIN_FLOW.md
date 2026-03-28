# Passwordless 3-Factor Authentication Login Flow

## Overview

The login system now implements a **pendrive-first verification** with automatic logout on pendrive removal. The complete authentication requires three factors verified in this order:

1. **Factor 1: USB Pendrive** (Encryption Key)
2. **Factor 2: Bluetooth Device** (Hardware Token)  
3. **Factor 3: Facial Recognition** (Biometric)

## New Login Architecture

### Session Management
- **LoginSession** model tracks the state of each login attempt
- Each session is assigned a unique `session_token`
- Session tokens are passed through each verification step
- Pendrive path is stored in the session for continuous monitoring
- Auto-logout triggered if pendrive is removed at any point

### Three-Step Login Flow

#### Step 1: Pendrive Verification
**Endpoint:** `POST /api/v1/auth/login/step1-pendrive`

Request:
```json
{
    "username": "john_doe",
    "usb_path": null  // Optional - leave null for auto-detection
}
```

Response (Success):
```json
{
    "success": true,
    "message": "Pendrive verified successfully",
    "user_id": 1,
    "session_token": "a1b2c3d4-e5f6-7890-ghijklmn",
    "next_step": "bluetooth_verify"
}
```

**What happens:**
- Username is validated
- USB pendrive is auto-detected or manually entered path is used
- Pendrive encryption key is verified using SHA-512 hashing
- A `LoginSession` is created with `session_token`
- Pendrive path is stored in session for monitoring
- Frontend starts monitoring pendrive connection every 3 seconds

#### Step 2: Bluetooth Device Verification
**Endpoint:** `POST /api/v1/auth/login/step2-bluetooth`

Request:
```json
{
    "session_token": "a1b2c3d4-e5f6-7890-ghijklmn"
}
```

Response (Success):
```json
{
    "success": true,
    "message": "Bluetooth device verified: iPhone 14",
    "session_token": "a1b2c3d4-e5f6-7890-ghijklmn",
    "next_step": "facial_verify"
}
```

**What happens:**
- Session and pendrive are re-verified before proceeding
- If pendrive was removed, session is invalidated and login fails
- Bluetooth device is checked for successful connection
- Success indicates both pendrive is still connected AND Bluetooth device verified
- Token is passed to next step

#### Step 3: Facial Biometric Verification
**Endpoint:** `POST /api/v1/auth/login/step3-facial?session_token=...`

Request:
```
Content-Type: multipart/form-data
session_token=a1b2c3d4-e5f6-7890-ghijklmn&image=<binary_face_image>
```

Response (Success):
```json
{
    "success": true,
    "message": "Face verified! Confidence: 96%",
    "session_token": "a1b2c3d4-e5f6-7890-ghijklmn",
    "next_step": "login_complete"
}
```

**What happens:**
- Session and pendrive verified again before facial check
- If pendrive removed, immediate logout and session termination
- Face is captured from camera and encoded
- Captured face is compared to stored face using Euclidean distance
- Distance < 0.6 = Match (login succeeds)
- Confidence score calculated: `100 - (distance * 100)`
- Login complete when all three factors verified

---

## Pendrive Monitoring & Auto-Logout

### Monitoring Mechanism
**Endpoint:** `POST /api/v1/auth/session/check-pendrive?session_token=...`

Frontend calls this endpoint every **3 seconds** during login.

Response (Connected):
```json
{
    "is_connected": true,
    "session_valid": true,
    "message": "Pendrive is connected. Session active.",
    "last_checked_at": "2025-02-28T14:30:45.123456"
}
```

Response (Disconnected):
```json
{
    "is_connected": false,
    "session_valid": false,
    "message": "Pendrive removed. Session terminated."
}
```

### Auto-Logout Behavior

**When pendrive is removed during login:**

1. Frontend detects disconnection on next 3-second check
2. `check-pendrive` endpoint returns `is_connected: false`
3. Frontend immediately:
   - Stops monitoring
   - Calls `session/logout` to invalidate session
   - Shows error: "Pendrive removed! Session terminated for security."
   - Redirects to auth choice screen after 3 seconds
   - Clears all stored login data

**Security Implications:**
- User cannot proceed past the step they were on
- Even if they remove and reconnect pendrive, old session is invalidated
- Only fresh login attempt with both factors will succeed

---

## Session Status Endpoint

**Endpoint:** `GET /api/v1/auth/session/status?session_token=...`

Response:
```json
{
    "success": true,
    "is_active": true,
    "pendrive_verified": true,
    "bluetooth_verified": true,
    "facial_verified": false,
    "created_at": "2025-02-28T14:30:00.000000",
    "last_activity_at": "2025-02-28T14:30:45.123456",
    "user_id": 1
}
```

**Use Cases:**
- Debug login progress
- Check which factors have been verified
- Monitor session activity
- Detect abandoned sessions

---

## Logout Endpoint

**Endpoint:** `POST /api/v1/auth/session/logout`

Request:
```json
{
    "session_token": "a1b2c3d4-e5f6-7890-ghijklmn"
}
```

Response:
```json
{
    "success": true,
    "message": "Session logged out successfully"
}
```

**Triggers:**
- User completes login successfully
- User manually clicks logout/back
- Pendrive removed (auto-logout)
- Session expires (optional future enhancement)

---

## Frontend Implementation Details

### State Variables
```javascript
app.sessionToken = null;              // Current session token
app.loginData.sessionToken = null;    // Stored in login data
app.pendriveMonitorInterval = null;   // Monitor interval ID
```

### Functions

#### `handleLoginStep1()`
- Validates username
- Calls `/login/step1-pendrive` with optional USB path
- Receives `session_token` on success
- Starts `startPendriveMonitoring()`
- Advances to step 2 (Bluetooth)

#### `handleLoginStep2()`
- Uses `session_token` from step 1
- Calls `/login/step2-bluetooth`
- Verifies Bluetooth and checks pendrive still connected
- On pendrive removal error, calls `logout()`
- Advances to step 3 (Facial) on success

#### `handleLoginStep3()`
- Captures face from camera
- Uses `session_token` in query parameter
- Uploads face as multipart form data
- Checks both facial match AND pendrive presence
- Shows success with confidence percentage
- Calls `stopPendriveMonitoring()` on success

#### `startPendriveMonitoring()`
- Starts interval checking every 3 seconds
- Calls `POST /session/check-pendrive` with session token
- If disconnected, calls `logout()`
- Shows error message to user

#### `stopPendriveMonitoring()`
- Clears the monitoring interval
- Called on login success or logout

#### `logout()`
- Calls `POST /session/logout` to invalidate server-side session
- Stops pendrive monitoring
- Clears all login data and session token
- Returns to auth choice screen

---

## Database Schema

### LoginSession Table
```
id                    INTEGER (Primary Key)
user_id              INTEGER (Foreign Key → users.id)
session_token        STRING(512) UNIQUE (indexed)
pendrive_verified    BOOLEAN (default: False)
bluetooth_verified   BOOLEAN (default: False)
facial_verified      BOOLEAN (default: False)
pendrive_path        STRING(512) (mount path for monitoring)
pendrive_last_checked_at  DATETIME (last successful verification)
created_at           DATETIME (session creation)
last_activity_at     DATETIME (last action)
is_active            BOOLEAN (default: True)
```

---

## Security Features

### 1. Session Isolation
- Each login attempt gets unique token
- Old tokens can't be reused if pendrive removed
- Sessions are invalidated explicitly

### 2. Continuous Verification
- Pendrive checked at each step (not just step 1)
- Verification timestamps for audit trail
- Auto-logout prevents lingering unauthorized access

### 3. Transaction Safety
- All database operations use transactions
- Rollback on any error
- Atomic state updates

### 4. Device Fingerprinting
- Bluetooth MAC address + fingerprint verification
- Facial encoding + distance-based matching (< 0.6 threshold)
- Multiple factors required (not just one)

### 5. Monitoring
- 3-second polling for pendrive presence
- Low latency detection of USB removal
- Graceful disconnection handling

---

## Comparison: Old vs New Login Flow

### Old Flow
```
Step 1: Email only (no password)
  ↓
Step 2: Verify Bluetooth
  ↓
Step 3: Verify Face (with static photo acceptance bug)
```

### New Flow
```
Step 1: Verify Pendrive (auto-detect or manual path)
    └─ Create session with unique token
    └─ Start monitoring pendrive every 3 seconds
  ↓
Step 2: Verify Bluetooth (+ re-verify pendrive)
    └─ If pendrive removed → Auto-logout
    └─ Pass session token to next step
  ↓
Step 3: Verify Face (+ re-verify pendrive)
    └─ Actual face comparison (not accepting any image)
    └─ If pendrive removed during capture → Auto-logout
    └─ Stop monitoring on completion
  ↓
Login Complete & Session Logged Out
```

---

## Testing the Complete Flow

### Prerequisites
1. USB pendrive with registered encryption key present
2. Bluetooth device registered and within range
3. User account with:
   - Registered USB pendrive key
   - Registered Bluetooth device
   - Registered facial features

### Test Scenario 1: Successful Login
```bash
1. Navigate to http://localhost:8000
2. Click "Sign In"
3. Enter username (e.g., "john_doe")
4. Leave USB path blank (auto-detect)
5. Click "Verify Pendrive"
   → Should show "Pendrive verified"
6. Click "Verify Bluetooth Device"
   → Should show "Bluetooth device verified"
7. Click "Start Camera & Verify Face"
   → Camera opens
8. Click "Capture Face"
   → Frame captured, message shows confidence
9. Click "Complete Sign In"
   → Success screen if facial match
10. System shows "✓ Login successful!"
```

### Test Scenario 2: Pendrive Removal During Login
```bash
1. Start login flow
2. Complete Step 1 (Pendrive verified)
3. Remove USB pendrive from system
4. Wait 3 seconds
   → Should show "Pendrive removed! Session terminated"
   → Auto-redirect to auth choice after 3 seconds
5. Pendrive monitoring stops automatically
```

### Test Scenario 3: Pendrive Removal During Bluetooth Step
```bash
1. Start login flow  
2. Complete Step 1 (Pendrive verified)
3. Remove USB pendrive
4. Click "Verify Bluetooth Device"
5. Backend detects:
   → Pendrive path no longer accessible
   → Returns "Pendrive removed" error
   → Session is invalidated
6. Frontend logs out automatically
```

### Test Scenario 4: Wrong Facial Match
```bash
1. Complete steps 1-2
2. In facial verification, show different face
3. Click "Capture Face"
4. Click "Complete Sign In"
   → Shows "Face did not match (Distance: 0.78)"
   → Can retry capture or go back
   → Pendrive still monitored
```

---

## API Test Commands

### Step 1: Verify Pendrive
```bash
curl -X POST http://localhost:8000/api/v1/auth/login/step1-pendrive \
  -H "Content-Type: application/json" \
  -d '{
    "username": "john_doe",
    "usb_path": null
  }'
```

### Step 2: Verify Bluetooth (with session token)
```bash
curl -X POST http://localhost:8000/api/v1/auth/login/step2-bluetooth \
  -H "Content-Type: application/json" \
  -d '{
    "session_token": "<TOKEN_FROM_STEP1>"
  }'
```

### Check Pendrive Status
```bash
curl -X POST "http://localhost:8000/api/v1/auth/session/check-pendrive?session_token=<TOKEN>" \
  -H "Content-Type: application/json"
```

### Get Session Status
```bash
curl -X GET "http://localhost:8000/api/v1/auth/session/status?session_token=<TOKEN>"
```

### Logout Session
```bash
curl -X POST http://localhost:8000/api/v1/auth/session/logout \
  -H "Content-Type: application/json" \
  -d '{
    "session_token": "<TOKEN>"
  }'
```

---

## Future Enhancements

1. **JWT Token Integration**
   - Issue JWT on successful login completion
   - For API authentication in subsequent requests

2. **Session Expiration**
   - Auto-expire sessions after inactivity (e.g., 30 minutes)
   - Refresh token mechanism

3. **Audit Logging**
   - Log all verification attempts
   - Track failed authentication reasons
   - IP address and device fingerprinting

4. **Rate Limiting**
   - Limit login attempts per user
   - Cooldown period after failures
   - DDoS protection

5. **Recovery Codes**
   - Backup codes for account recovery
   - If all factors lost/inaccessible

6. **Email Notifications**
   - Alert user of login attempts
   - Unusual location/device detection

---

## Troubleshooting

### Pendrive Not Detected
- Check if USB is mounted: `lsblk` or `mount | grep usb`
- Try manual path: `/media/username/USBNAME` or `/mnt/usb`
- Verify pendrive has key file at root

### Bluetooth Connection Issues
- Ensure device is paired and in range
- Check registered MAC address: `bluetoothctl`
- Re-register device if fingerprint changed

### Facial Recognition Failures
- Ensure good lighting (not backlit)
- Face must be clearly visible
- Avoid extreme angles or distance
- Remove glasses/masks if possible
- Try capturing from the same angle/lighting as signup

### Session Timeout
- If "Session not found" error appears
- Login process must be completed within reasonable time
- Too long between steps may invalidate session

---

## Implementation Summary

| Component | Changes |
|-----------|---------|
| **Backend Models** | Added `LoginSession` model |
| **Auth Service** | Updated all login methods to use sessions |
| **API Endpoints** | Reordered steps (pendrive first), added session monitoring |
| **Database** | New `login_sessions` table with monitoring columns |
| **Frontend UI** | Changed to pendrive-first flow with step descriptions |
| **Frontend Logic** | Added monitoring loop, session token passing, auto-logout |
| **Security** | Continuous pendrive verification, transaction safety |

All changes maintain backward compatibility with signup flow and database.
