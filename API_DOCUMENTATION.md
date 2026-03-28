# API Documentation

## Base URL
```
http://localhost:8000
```

## Authentication Endpoints

### Root & Health

#### Get API Information
```
GET /
```

**Response:**
```json
{
    "name": "Passwordless Authentication API",
    "version": "1.0.0",
    "authentication_factors": [
        "Pendrive-based encryption key",
        "Bluetooth hardware token",
        "Mobile device verification",
        "Facial recognition"
    ]
}
```

#### Health Check
```
GET /health
```

**Response:**
```json
{
    "status": "healthy",
    "service": "Passwordless Authentication API"
}
```

---

## Signup Flow

### Step 1: Create User Account

**Endpoint:**
```
POST /api/v1/auth/signup/step1
Content-Type: application/json
```

**Request Body:**
```json
{
    "username": "john_doe",
    "email": "john@example.com"
}
```

**Response (200):**
```json
{
    "success": true,
    "message": "User created successfully",
    "user_id": 1,
    "next_step": "pendrive_setup"
}
```

**Error (400):**
```json
{
    "success": false,
    "message": "Username or email already exists"
}
```

**Validation Rules:**
- Username: 3-255 characters, unique
- Email: Valid email format, unique

---

### Step 2: Generate Pendrive Key

**Endpoint:**
```
POST /api/v1/auth/signup/step2-pendrive
Content-Type: application/json
```

**Request Body:**
```json
{
    "user_id": 1,
    "usb_path": null
}
```

**Query Parameters:**
- `user_id` (required): User ID from step 1
- `usb_path` (optional): Mount path of USB. If null, auto-detects

**Response (200):**
```json
{
    "success": true,
    "message": "Pendrive key registered successfully",
    "user_id": 1,
    "next_step": "bluetooth_setup"
}
```

**Error (400):**
```json
{
    "success": false,
    "message": "USB pendrive not found. Please connect your pendrive."
}
```

**Requirements:**
- Connected USB pendrive
- At least 10KB free space
- Write permissions

---

### Step 3: Register Bluetooth Device

**Scan Devices (Optional):**
```
GET /api/v1/auth/signup/scan-bluetooth
```

**Response (200):**
```json
{
    "devices": [
        {
            "address": "00:1A:2B:3C:4D:5E",
            "name": "JBL Headphones",
            "type": "bluetooth"
        },
        {
            "address": "00:2B:3C:4D:5E:6F",
            "name": "Sony Earbuds",
            "type": "bluetooth"
        }
    ],
    "message": "Found 2 Bluetooth devices"
}
```

**Register Device:**
```
POST /api/v1/auth/signup/step3-bluetooth
Content-Type: application/json
```

**Request Body:**
```json
{
    "user_id": 1,
    "device_address": "00:1A:2B:3C:4D:5E",
    "device_name": "My Headphones"
}
```

**Response (200):**
```json
{
    "success": true,
    "message": "Bluetooth device registered successfully",
    "user_id": 1,
    "device_id": "abc123def456",
    "next_step": "facial_setup"
}
```

**Validation:**
- Valid MAC address format (XX:XX:XX:XX:XX:XX)
- Device must be reachable

---

### Step 3B (Alternative): Register Mobile Device

**Register Mobile Device:**
```
POST /api/v1/auth/devices/mobile/register
Content-Type: application/json
```

**Request Body:**
```json
{
    "device_id": "uuid-1234-5678",
    "device_name": "My iPhone 14",
    "device_type": "iOS",
    "device_token": "push_notification_token_here"
}
```

**Response (200):**
```json
{
    "id": 1,
    "device_id": "uuid-1234-5678",
    "device_name": "My iPhone 14",
    "device_type": "iOS",
    "is_primary": false,
    "is_verified": true,
    "last_verified_at": null
}
```

**Device Types:** iOS, Android, Windows, macOS

---

### Step 4: Capture Facial Features

**Endpoint:**
```
POST /api/v1/auth/signup/step4-facial
Content-Type: multipart/form-data
```

**Form Data:**
- `user_id` (int): User ID
- `image` (file): JPG/PNG image file with clear face

**Response (200):**
```json
{
    "success": true,
    "message": "Facial features registered successfully",
    "user_id": 1,
    "next_step": "signup_complete"
}
```

**Image Requirements:**
- Clear, centered face
- Good lighting (avoid shadows)
- Face occupies 50-90% of image
- Liveness check passes (motion/blink detection)

---

## Login Flow

### Step 1: Verify Pendrive Key

**Endpoint:**
```
POST /api/v1/auth/login/step1-pendrive
Content-Type: application/json
```

**Request Body:**
```json
{
    "username": "john_doe"
}
```

**Response (200):**
```json
{
    "success": true,
    "message": "Pendrive key verified successfully",
    "user_id": 1,
    "next_step": "bluetooth_verify"
}
```

**Error (401):**
```json
{
    "success": false,
    "message": "Pendrive not found. Please connect your pendrive."
}
```

---

### Step 2A: Verify Bluetooth Device

**Endpoint:**
```
POST /api/v1/auth/login/step2-bluetooth
Content-Type: application/json
```

**Request Body:**
```json
{
    "user_id": 1
}
```

**Response (200):**
```json
{
    "success": true,
    "message": "Bluetooth device verified: My Headphones",
    "user_id": 1,
    "next_step": "facial_verify"
}
```

---

### Step 2B (Alternative): Verify Mobile Device

**Request OTP:**
```
POST /api/v1/auth/login/step2-mobile-otp
Content-Type: application/json
```

**Request Body:**
```json
{
    "user_id": 1,
    "device_id": "uuid-1234-5678"
}
```

**Response (200):**
```json
{
    "success": true,
    "message": "OTP sent to mobile device",
    "user_id": 1,
    "requires_otp": true,
    "next_step": "verify_otp"
}
```

**Verify OTP:**
```
POST /api/v1/auth/login/verify-otp
Content-Type: application/json
```

**Request Body:**
```json
{
    "user_id": 1,
    "device_id": "uuid-1234-5678",
    "otp": "123456"
}
```

**Response (200):**
```json
{
    "success": true,
    "message": "OTP verified successfully",
    "next_step": "facial_verify"
}
```

---

### Step 3: Verify Facial Features

**Endpoint:**
```
POST /api/v1/auth/login/step3-facial
Content-Type: multipart/form-data
```

**Form Data:**
- `user_id` (int): User ID
- `image` (file): JPG/PNG image file with face

**Response (200):**
```json
{
    "success": true,
    "message": "Face verified successfully (confidence: 98.5%)",
    "next_step": "generate_token"
}
```

**Error (401):**
```json
{
    "success": false,
    "message": "Face verification failed (distance: 0.589)"
}
```

---

## Device Management

### Get Connected Bluetooth Devices

**Endpoint:**
```
GET /api/v1/auth/devices/bluetooth/connected
```

**Response (200):**
```json
{
    "devices": [
        {
            "address": "00:1A:2B:3C:4D:5E",
            "name": "My Headphones"
        }
    ],
    "count": 1
}
```

---

## Error Responses

All errors follow this format:

```json
{
    "success": false,
    "message": "Human-readable error message",
    "detail": "Technical details (if available)"
}
```

### HTTP Status Codes

| Code | Meaning |
|------|---------|
| 200 | Success |
| 400 | Bad Request (validation error) |
| 401 | Unauthorized (authentication failed) |
| 404 | Not Found |
| 422 | Validation Error (invalid input) |
| 500 | Internal Server Error |

---

## Rate Limiting (Recommended Implementation)

```
X-RateLimit-Limit: 100
X-RateLimit-Remaining: 95
X-RateLimit-Reset: 1706302800
```

Recommended limits:
- `/signup/step1`: 5 requests/hour per IP
- `/login/step1-pendrive`: 10 requests/hour per username
- `/login/verify-otp`: 3 requests per OTP
- General API: 1000 requests/hour per user

---

## Data Models

### User Response
```json
{
    "id": 1,
    "username": "john_doe",
    "email": "john@example.com",
    "is_active": true,
    "created_at": "2026-02-28T12:00:00",
    "updated_at": "2026-02-28T12:00:00"
}
```

### Bluetooth Device Response
```json
{
    "id": 1,
    "device_name": "My Headphones",
    "device_address": "00:1A:2B:3C:4D:5E",
    "is_primary": true,
    "is_verified": true,
    "last_verified_at": "2026-02-28T12:30:00"
}
```

### Mobile Device Response
```json
{
    "id": 1,
    "device_id": "uuid-1234-5678",
    "device_name": "My iPhone",
    "device_type": "iOS",
    "is_primary": false,
    "is_verified": true,
    "last_verified_at": "2026-02-28T12:30:00"
}
```

---

## Code Examples

### Using cURL

```bash
# Step 1: Create user
curl -X POST http://localhost:8000/api/v1/auth/signup/step1 \
  -H "Content-Type: application/json" \
  -d '{
    "username": "john_doe",
    "email": "john@example.com"
  }'

# Step 2: Setup pendrive
curl -X POST http://localhost:8000/api/v1/auth/signup/step2-pendrive \
  -H "Content-Type: application/json" \
  -d '{
    "user_id": 1,
    "usb_path": null
  }'
```

### Using Python Requests

```python
import requests

API_URL = "http://localhost:8000/api/v1/auth"

# Create user
response = requests.post(f"{API_URL}/signup/step1", json={
    "username": "john_doe",
    "email": "john@example.com"
})
user_id = response.json()["user_id"]

# Setup pendrive
response = requests.post(f"{API_URL}/signup/step2-pendrive", json={
    "user_id": user_id
})
```

### Using JavaScript Fetch

```javascript
const API_URL = "http://localhost:8000/api/v1/auth";

// Create user
const response = await fetch(`${API_URL}/signup/step1`, {
    method: "POST",
    headers: { "Content-Type": "application/json" },
    body: JSON.stringify({
        username: "john_doe",
        email: "john@example.com"
    })
});

const data = await response.json();
const userId = data.user_id;
```

---

**For interactive API documentation, visit: http://localhost:8000/docs**
