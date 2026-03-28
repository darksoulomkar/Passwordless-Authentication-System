# Passwordless Authentication System

A comprehensive multi-factor passwordless authentication system built with FastAPI featuring Pendrive-based encryption keys, Bluetooth hardware tokens, mobile device verification, and facial recognition.

## 🔐 Authentication Factors

The system uses a 3-factor authentication approach:

1. **Pendrive-based Encryption Key** (Factor 1)
   - Stores an encryption key on a USB pendrive
   - Must be present to authenticate
   - Key is hashed with SHA-512 and stored securely

2. **Bluetooth Hardware Token or Mobile Device** (Factor 2)
   - Bluetooth device registration and verification
   - Alternative: Mobile device with OTP/push verification
   - Device fingerprinting for spoofing prevention

3. **Facial Recognition** (Factor 3)
   - Facial feature capture and biometric verification
   - Liveness detection to prevent spoofing
   - 128-dimensional face encoding using face_recognition library

## 📋 Prerequisites

### System Requirements
- Python 3.9+
- PostgreSQL or SQLite (default)
- USB pendrive for authentication
- Bluetooth-capable hardware (optional)
- Webcam for facial recognition

### Required Libraries
All dependencies listed in `requirements.txt`:
- FastAPI & Uvicorn
- SQLAlchemy with PostgreSQL driver
- Pydantic for data validation
- face_recognition & OpenCV for facial recognition
- pyopenssl & cryptography for encryption
- pyusb for USB device handling

## 🚀 Installation & Setup

### 1. Clone and Install
```bash
cd /home/omkar/Downloads/Final_hackathon
python setup.py
```

Or manually:
```bash
pip install -r requirements.txt
```

### 2. Configure Environment
```bash
cp .env.example .env
# Edit .env with your database URL and settings
```

For development with SQLite:
```env
DATABASE_URL=sqlite:///./auth.db
```

For production with PostgreSQL:
```env
DATABASE_URL=postgresql://user:password@localhost:5432/passwordless_auth
```

### 3. Initialize Database
```bash
# Using Alembic (recommended)
alembic upgrade head

# Or manually with SQLAlchemy
python -c "from app.db.session import engine; from app.db.base import Base; Base.metadata.create_all(bind=engine)"
```

### 4. Start the Application
```bash
python -m uvicorn app.main:app --reload --host 0.0.0.0 --port 8000
```

Access the API at `http://localhost:8000/docs`

## 📚 API Endpoints

### Root
```
GET /
GET /health
```

### Sign Up Workflow

#### Step 1: Create User Account
```
POST /api/v1/auth/signup/step1
Content-Type: application/json

{
    "username": "john_doe",
    "email": "john@example.com"
}

Response:
{
    "success": true,
    "message": "User created successfully",
    "user_id": 1,
    "next_step": "pendrive_setup"
}
```

#### Step 2: Generate Pendrive Key
```
POST /api/v1/auth/signup/step2-pendrive
Content-Type: application/json

{
    "user_id": 1,
    "usb_path": null  // Auto-detect or specify path
}

Response:
{
    "success": true,
    "message": "Pendrive key registered successfully",
    "user_id": 1,
    "next_step": "bluetooth_setup"
}
```
**Requirements:**
- USB pendrive must be connected
- At least 10KB free space
- Must be writable

#### Step 3: Register Bluetooth Device
```
# First, scan available devices
GET /api/v1/auth/signup/scan-bluetooth

# Then register selected device
POST /api/v1/auth/signup/step3-bluetooth
Content-Type: application/json

{
    "user_id": 1,
    "device_address": "00:1A:2B:3C:4D:5E",
    "device_name": "My Headphones"
}

Response:
{
    "success": true,
    "message": "Bluetooth device registered successfully",
    "user_id": 1,
    "device_id": "device_fingerprint_hash",
    "next_step": "facial_setup"
}
```

Or register a mobile device instead:
```
POST /api/v1/auth/devices/mobile/register
Content-Type: application/json

{
    "device_id": "mobile_device_uuid",
    "device_name": "My iPhone",
    "device_type": "iOS",
    "device_token": "push_notification_token"
}
```

#### Step 4: Capture Facial Features
```
POST /api/v1/auth/signup/step4-facial
Content-Type: multipart/form-data

- user_id: 1
- image: [image_file]

Response:
{
    "success": true,
    "message": "Facial features registered successfully",
    "user_id": 1,
    "next_step": "signup_complete"
}
```
**Requirements:**
- Clear face in image
- Good lighting
- Liveness check (motion/blink detection)

### Login Workflow

#### Step 1: Verify Pendrive Key
```
POST /api/v1/auth/login/step1-pendrive
Content-Type: application/json

{
    "username": "john_doe"
}

Response:
{
    "success": true,
    "message": "Pendrive key verified successfully",
    "user_id": 1,
    "next_step": "bluetooth_verify"
}
```

#### Step 2A: Verify Bluetooth Device
```
POST /api/v1/auth/login/step2-bluetooth
Content-Type: application/json

{
    "user_id": 1
}

Response:
{
    "success": true,
    "message": "Bluetooth device verified: My Headphones",
    "user_id": 1,
    "next_step": "facial_verify"
}
```

#### Step 2B: Verify Mobile Device (Alternative)
```
POST /api/v1/auth/login/step2-mobile-otp
Content-Type: application/json

{
    "user_id": 1,
    "device_id": "mobile_device_uuid"
}

# Then verify OTP
POST /api/v1/auth/login/verify-otp
Content-Type: application/json

{
    "user_id": 1,
    "device_id": "mobile_device_uuid",
    "otp": "123456"
}
```

#### Step 3: Verify Facial Features
```
POST /api/v1/auth/login/step3-facial
Content-Type: multipart/form-data

- user_id: 1
- image: [image_file]

Response:
{
    "success": true,
    "message": "Face verified successfully (confidence: 98.5%)",
    "next_step": "generate_token"
}
```

## 🏗️ Architecture

### Project Structure
```
app/
├── api/                    # API routes
│   └── v1/
│       ├── endpoints/
│       │   └── auth.py     # Authentication endpoints
│       └── router.py       # Route aggregation
├── core/
│   └── config.py          # Configuration management
├── db/
│   ├── base.py            # SQLAlchemy base
│   └── session.py         # Database session
├── models/
│   └── user.py            # Database models
├── schemas/
│   └── auth.py            # Pydantic schemas
├── services/
│   ├── auth_service.py          # Main auth orchestration
│   ├── crypto_service.py        # Cryptographic operations
│   ├── usb_service.py           # USB/Pendrive handling
│   ├── bluetooth_service.py     # Bluetooth operations
│   ├── facial_service.py        # Facial recognition
│   └── mobile_service.py        # Mobile device handling
└── main.py                # FastAPI application

alembic/
├── env.py                 # Alembic configuration
└── versions/              # Migration scripts
    └── 001_initial.py     # Initial schema migration

tests/                     # Test suite
```

### Database Schema

#### Users
- id (PK)
- username (UNIQUE)
- email (UNIQUE)
- is_active
- created_at
- updated_at

#### PendriveKeys
- id (PK)
- user_id (FK, UNIQUE)
- key_hash (SHA-512)
- key_salt
- is_verified
- last_verified_at

#### BluetoothDevices
- id (PK)
- user_id (FK)
- device_name
- device_address (UNIQUE)
- device_fingerprint
- is_primary
- is_verified
- last_verified_at

#### MobileDevices
- id (PK)
- user_id (FK)
- device_id (UNIQUE)
- device_name
- device_type (iOS/Android/Windows/macOS)
- device_token
- is_primary
- is_verified
- last_verified_at

#### FacialFeatures
- id (PK)
- user_id (FK, UNIQUE)
- feature_vector (128-dim encoding)
- reference_image_path
- is_verified
- last_verified_at
- capture_count

## 🔑 Security Implementations

### Cryptography
- **AES-256-GCM**: Symmetric encryption for sensitive data
- **SHA-512**: Key hashing with salt
- **Secure Random**: Using `secrets` module for tokens and OTPs

### Biometrics
- **Face Recognition**: dlib-based 128-dimensional face encodings
- **Liveness Detection**: Motion-based anti-spoofing
- **Tolerance Threshold**: Configurable matching sensitivity

### Authentication
- **Multi-factor**: 3-factor authentication chain
- **Device Fingerprinting**: Hardware-based device validation
- **OTP**: Time-based one-time passwords for mobile
- **Rate Limiting**: Prevent brute force attacks (extensible)

### Storage
- **Hashed Keys**: Keys never stored in plaintext
- **Binary Encoding**: Face encodings stored as binary blobs
- **Secure Deletion**: Temporary files cleaned up after use

## ⚙️ Configuration

### .env Variables
```env
# Database
DATABASE_URL=postgresql://user:password@localhost:5432/passwordless_auth

# Security
SECRET_KEY=your-secret-key-here
ALGORITHM=HS256
ACCESS_TOKEN_EXPIRE_MINUTES=30

# Facial Recognition
FACE_RECOGNITION_THRESHOLD=0.6          # 0.0-1.0, higher = stricter
FACE_RECOGNITION_MODEL_PATH=/path/to/model

# Bluetooth
BLUETOOTH_DEVICE_TIMEOUT=30             # Seconds

# USB/Pendrive
PENDRIVE_KEY_SIZE=32                    # Bytes (256-bit key)
PENDRIVE_KEY_FILENAME=auth_key.bin
PENDRIVE_MOUNT_POINT=/mnt/usb
```

## 📊 Service Classes

### AuthService
Main orchestrator handling signup/login workflows
```python
auth_service = AuthService(db)
# Signup
result = auth_service.signup_step1_create_user(username, email)
result = auth_service.signup_step2_pendrive_key(user_id)
result = auth_service.signup_step3_bluetooth_device(user_id, addr, name)
result = auth_service.signup_step4_facial_features(user_id, image_source)
# Login
result = auth_service.login_step1_verify_pendrive(username)
result = auth_service.login_step2_verify_bluetooth(user_id)
```

### CryptoService
Handling all cryptographic operations
```python
crypto = CryptoService()
key = crypto.generate_random_key(32)
hash, salt = crypto.hash_key(key)
verified = crypto.verify_key(key, hash, salt)
```

### USBService
Managing USB pendrive operations
```python
usb = USBService()
usb_path = usb.find_pendrive()
success, msg = usb.generate_key_on_pendrive(usb_path)
key, msg = usb.read_key_from_pendrive(usb_path)
verified, msg = usb.verify_pendrive_key(usb_path, hash, salt)
```

### BluetoothService
Managing Bluetooth device registration
```python
bt = BluetoothService()
devices = bt.scan_devices()
result = bt.register_device(address, name)
result = bt.verify_device(address, fingerprint)
```

### FacialRecognitionService
Facial feature capture and verification
```python
facial = FacialRecognitionService()
encoding, msg = facial.capture_face_encoding(image_source)
verified, msg = facial.verify_face(test_encoding, stored_encoding)
is_live, msg = facial.detect_liveness(video_source)
```

### MobileDeviceService
Mobile device verification and OTP handling
```python
mobile = MobileDeviceService()
otp, expiry = mobile.generate_otp(user_id, device_id)
verified, msg = mobile.verify_otp(user_id, device_id, otp)
```

## 🧪 Testing

Run tests with pytest:
```bash
pytest tests/ -v
pytest tests/test_api/test_signup.py -v
pytest tests/test_services/test_auth.py -v
```

## 🚀 Production Deployment

### Database
- Use PostgreSQL with proper backups
- Enable SSL connections
- Create database indices for frequently queried fields

### Security
- Change SECRET_KEY to a strong random value
- Enable HTTPS/TLS
- Set CORS origins appropriately
- Implement rate limiting
- Add request logging and monitoring

### Scaling
- Use connection pooling
- Implement caching for device checks
- Use message queue for OTP delivery
- Scale facial recognition to a separate service

### Monitoring
- Set up error tracking (Sentry)
- Monitor API response times
- Track authentication success/failure rates
- Alert on suspicious activity patterns

## 📝 Sample Usage

### Complete Signup Flow
```python
import requests

API_URL = "http://localhost:8000/api/v1/auth"

# Step 1: Create user
resp = requests.post(f"{API_URL}/signup/step1", json={
    "username": "alice",
    "email": "alice@example.com"
})
user_id = resp.json()["user_id"]

# Step 2: Setup pendrive key
requests.post(f"{API_URL}/signup/step2-pendrive", json={
    "user_id": user_id
})

# Step 3: Register Bluetooth device
requests.post(f"{API_URL}/signup/scan-bluetooth")  # Get devices
requests.post(f"{API_URL}/signup/step3-bluetooth", json={
    "user_id": user_id,
    "device_address": "00:1A:2B:3C:4D:5E",
    "device_name": "My Device"
})

# Step 4: Register facial features
with open("face.jpg", "rb") as f:
    requests.post(f"{API_URL}/signup/step4-facial",
                  data={"user_id": user_id},
                  files={"image": f})
```

### Complete Login Flow
```python
# Step 1: Verify pendrive
requests.post(f"{API_URL}/login/step1-pendrive", json={
    "username": "alice"
})

# Step 2: Verify Bluetooth device
resp = requests.post(f"{API_URL}/login/step2-bluetooth", json={
    "user_id": user_id
})

# Step 3: Verify facial features
with open("face_login.jpg", "rb") as f:
    requests.post(f"{API_URL}/login/step3-facial",
                  data={"user_id": user_id},
                  files={"image": f})
```

## 🤝 Contributing

1. Create a feature branch
2. Implement changes with tests
3. Ensure all tests pass
4. Submit pull request

## 📄 License

MIT License - See LICENSE file for details

## 📞 Support

- Issues: GitHub Issues
- Documentation: API docs at `/docs` endpoint
- Email: support@example.com

---

**Built with ❤️ using FastAPI, SQLAlchemy, and face_recognition**
