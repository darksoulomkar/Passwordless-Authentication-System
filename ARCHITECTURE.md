# Architecture Documentation

## System Overview

```
┌─────────────────────────────────────────────────────────────────┐
│                    FastAPI Application                          │
├─────────────────────────────────────────────────────────────────┤
│                                                                 │
│  ┌─────────────────────────────────────────────────────────┐  │
│  │             API Layer (/api/v1/auth)                    │  │
│  │  - Signup endpoints (4 steps)                           │  │
│  │  - Login endpoints (3 steps)                            │  │
│  │  - Device management endpoints                          │  │
│  └─────────────────────────────────────────────────────────┘  │
│            ↓                                                    │
│  ┌─────────────────────────────────────────────────────────┐  │
│  │          Service Layer (Business Logic)                 │  │
│  │  ┌───────────────────────────────────────────────────┐  │  │
│  │  │ AuthService - Orchestrates all factors            │  │  │
│  │  │ CryptoService - Encryption/hashing                │  │  │
│  │  │ USBService - Pendrive key management              │  │  │
│  │  │ BluetoothService - Device pairing                 │  │  │
│  │  │ FacialRecognitionService - Biometric matching     │  │  │
│  │  │ MobileDeviceService - OTP/push notifications      │  │  │
│  │  └───────────────────────────────────────────────────┘  │  │
│  └─────────────────────────────────────────────────────────┘  │
│            ↓                                                    │
│  ┌─────────────────────────────────────────────────────────┐  │
│  │          Data Access Layer                             │  │
│  │  - SQLAlchemy ORM models                              │  │
│  │  - Session management                                 │  │
│  │  - Transaction handling                               │  │
│  └─────────────────────────────────────────────────────────┘  │
│            ↓                                                    │
└─────────────────────────────────────────────────────────────────┘
                              ↓
                    ┌─────────────────┐
                    │   PostgreSQL    │
                    │   Database      │
                    └─────────────────┘
```

---

## Authentication Flow Diagram

### Signup Flow

```
User → Step 1: Create Account
       (username, email)
           ↓
       Step 2: Pendrive Key
       (Generate & verify key on USB)
           ↓
       Step 3: Bluetooth Device
       (Register hardware token)
           ↓
       Step 4: Facial Features
       (Capture & encrypt biometrics)
           ↓
       Account Created ✅
```

### Login Flow

```
User → Step 1: Verify Pendrive
       (Check USB key matches hash)
           ↓ Failed? ❌ Stop
       ✅ Continue
           ↓
       Step 2: Verify Bluetooth/Mobile
       (Check device in range OR verify OTP)
           ↓ Failed? ❌ Stop
       ✅ Continue
           ↓
       Step 3: Facial Recognition
       (Capture face & compare with stored)
           ↓ Failed? ❌ Stop
       ✅ Continue
           ↓
       Authentication Success ✅
       Generate JWT Token
```

---

## Service Architecture

### 1. AuthService (Orchestrator)

**Responsibility:** Coordinate all authentication factors

```python
AuthService
├── signup_step1_create_user()
├── signup_step2_pendrive_key()
├── signup_step3_bluetooth_device()
├── signup_step4_facial_features()
├── login_step1_verify_pendrive()
├── login_step2_verify_bluetooth()
├── login_step2_alt_verify_mobile()
├── login_step3_verify_facial()
└── register_mobile_device()
```

### 2. CryptoService (Encryption)

**Responsibility:** Handle cryptographic operations

```python
CryptoService
├── generate_random_key()      # Create 32-byte entropy
├── hash_key()                 # SHA-512 with salt
├── verify_key()               # Constant-time comparison
├── generate_device_fingerprint()
├── encrypt_data()             # AES-256-GCM
└── decrypt_data()             # AES-256-GCM
```

### 3. USBService (Pendrive Management)

**Responsibility:** USB device detection and key management

```python
USBService
├── find_pendrive()            # Auto-detect mounted USB
├── generate_key_on_pendrive() # Create auth key on USB
├── read_key_from_pendrive()   # Load key from USB
├── verify_pendrive_key()      # Validate key matches hash
└── check_pendrive_connected() # Check USB presence
```

### 4. BluetoothService (Hardware Tokens)

**Responsibility:** Bluetooth device registration and verification

```python
BluetoothService
├── scan_devices()             # Find nearby BT devices
├── register_device()          # Store device fingerprint
├── verify_device()            # Check if device connected
├── get_connected_devices()    # List active connections
└── _is_valid_mac_address()    # Validate MAC format
```

### 5. FacialRecognitionService (Biometrics)

**Responsibility:** Face capture, encoding, and verification

```python
FacialRecognitionService
├── capture_face_encoding()    # Extract 128-dim vector
├── verify_face()              # Compare encodings (cosine distance)
├── detect_liveness()          # Motion-based anti-spoofing
├── capture_multiple_samples() # Capture N images
├── generate_average_encoding()# Average multiple encodings
└── save_face_encoding()       # Serialize for storage
```

### 6. MobileDeviceService (Push & OTP)

**Responsibility:** Mobile device verification

```python
MobileDeviceService
├── register_mobile_device()       # Store device info
├── generate_otp()                 # Create 6-digit OTP
├── verify_otp()                   # Check OTP + refresh
├── send_verification_code()       # Push notification
├── request_device_approval()      # Quick approval flow
└── verify_device_approval()       # Verify approval token
```

---

## Database Schema

### Entity Relationship Diagram

```
┌──────────────────┐
│     Users        │
├──────────────────┤
│ id (PK)          │◄──┐
│ username (UQ)    │   │
│ email (UQ)       │   │
│ is_active        │   │
│ created_at       │   │
│ updated_at       │   │
└──────────────────┘   │
         │             │
         ├─────────────┤
         │             │
         ├──────────────────────────┐
         │             │            │
         ▼             ▼            ▼
    ┌─────────┐  ┌──────────┐  ┌──────────┐
    │Pendrive │  │Bluetooth │  │ Mobile   │
    │  Keys   │  │ Devices  │  │ Devices  │
    └─────────┘  └──────────┘  └──────────┘
         │             │            │
         │             └──────┬─────┘
         │                    │
         ▼                    ▼
    ┌─────────────────────────────┐
    │  Facial Features            │
    │  (1:1 relationship)         │
    └─────────────────────────────┘
```

### Table Schemas

#### Users
```sql
CREATE TABLE users (
  id SERIAL PRIMARY KEY,
  username VARCHAR(255) UNIQUE NOT NULL,
  email VARCHAR(255) UNIQUE NOT NULL,
  is_active BOOLEAN DEFAULT TRUE,
  created_at TIMESTAMP DEFAULT NOW(),
  updated_at TIMESTAMP DEFAULT NOW()
);
```

#### PendriveKeys
```sql
CREATE TABLE pendrive_keys (
  id SERIAL PRIMARY KEY,
  user_id INTEGER UNIQUE NOT NULL REFERENCES users(id),
  key_hash VARCHAR(512) NOT NULL,          -- SHA-512 hash
  key_salt VARCHAR(128) NOT NULL,
  is_verified BOOLEAN DEFAULT FALSE,
  last_verified_at TIMESTAMP,
  created_at TIMESTAMP DEFAULT NOW(),
  updated_at TIMESTAMP DEFAULT NOW()
);
```

#### BluetoothDevices
```sql
CREATE TABLE bluetooth_devices (
  id SERIAL PRIMARY KEY,
  user_id INTEGER NOT NULL REFERENCES users(id),
  device_name VARCHAR(255) NOT NULL,
  device_address VARCHAR(17) UNIQUE NOT NULL,  -- MAC address
  device_fingerprint VARCHAR(512) NOT NULL,    -- SHA-256
  is_primary BOOLEAN DEFAULT FALSE,
  is_verified BOOLEAN DEFAULT FALSE,
  last_verified_at TIMESTAMP,
  created_at TIMESTAMP DEFAULT NOW(),
  updated_at TIMESTAMP DEFAULT NOW()
);
```

#### MobileDevices
```sql
CREATE TABLE mobile_devices (
  id SERIAL PRIMARY KEY,
  user_id INTEGER NOT NULL REFERENCES users(id),
  device_id VARCHAR(255) UNIQUE NOT NULL,
  device_name VARCHAR(255) NOT NULL,
  device_type VARCHAR(50) NOT NULL,  -- iOS, Android, etc.
  device_token VARCHAR(512) NOT NULL, -- FCM/APNs token
  is_primary BOOLEAN DEFAULT FALSE,
  is_verified BOOLEAN DEFAULT FALSE,
  last_verified_at TIMESTAMP,
  created_at TIMESTAMP DEFAULT NOW(),
  updated_at TIMESTAMP DEFAULT NOW()
);
```

#### FacialFeatures
```sql
CREATE TABLE facial_features (
  id SERIAL PRIMARY KEY,
  user_id INTEGER UNIQUE NOT NULL REFERENCES users(id),
  feature_vector BYTEA NOT NULL,          -- 128-dim encoding
  reference_image_path VARCHAR(512),
  is_verified BOOLEAN DEFAULT FALSE,
  last_verified_at TIMESTAMP,
  capture_count INTEGER DEFAULT 0,
  created_at TIMESTAMP DEFAULT NOW(),
  updated_at TIMESTAMP DEFAULT NOW()
);
```

---

## Security Architecture

### Encryption Strategy

```
┌─────────────────────────────────────────────────────┐
│           Security Layers                           │
├─────────────────────────────────────────────────────┤
│                                                     │
│ 1. Transport Security (HTTPS/TLS)                  │
│    ↓                                                │
│ 2. Application Layer                               │
│    ├── Input Validation (Pydantic)                │
│    ├── Rate Limiting                              │
│    └── CORS Configuration                         │
│    ↓                                                │
│ 3. Authentication                                  │
│    ├── Pendrive Key (Hardware-bound)              │
│    ├── Bluetooth Device (Fingerprinting)          │
│    ├── Mobile Device (OTP/Push)                   │
│    └── Facial Recognition (Biometric)            │
│    ↓                                                │
│ 4. Data Protection                                │
│    ├── Password Hashing (SHA-512 + salt)         │
│    ├── Encryption (AES-256-GCM)                  │
│    └── Secure Random Generation (secrets)        │
│    ↓                                                │
│ 5. Database Security                              │
│    ├── SQLAlchemy ORM (SQL injection prevention) │
│    ├── Transaction Control                       │
│    └── Connection Pooling                        │
│                                                     │
└─────────────────────────────────────────────────────┘
```

### Cryptographic Functions

**Key Hashing:**
```
Password/Key → SHA-512(salt + key) → Store Hash
```

**Face Encoding Storage:**
```
Image → face_recognition library → 128-dim vector → Binary pickle → Store in DB
```

**Data Encryption:**
```
Data → AES-256-GCM(key, nonce) → IV + Ciphertext → Store
```

---

## Request/Response Flow

### Signup Request Flow

```
1. HTTP POST /api/v1/auth/signup/step1
                    ↓
2. FastAPI Router validates with Pydantic schema
                    ↓
3. AuthService.signup_step1_create_user()
                    ↓
4. Check for duplicate username/email (SQL query)
                    ↓
5. Create User model instance
                    ↓
6. SQLAlchemy adds to session & commits
                    ↓
7. Return success response with user_id
                    ↓
8. HTTP 200 JSON response to client
```

### Login Request Flow

```
1. HTTP POST /api/v1/auth/login/step1-pendrive
                    ↓
2. Extract username from request
                    ↓
3. Query database for user record
                    ↓
4. USBService.find_pendrive() → detect USB
                    ↓
5. USBService.read_key_from_pendrive() → load key
                    ↓
6. CryptoService.verify_key() → compare hashes
                    ↓
7. If verified: update last_verified_at timestamp
                    ↓
8. Return success with user_id and next_step
                    ↓
9. Client continues to step 2, then step 3
```

---

## Error Handling

### Exception Hierarchy

```
Exception
├── ValidationError (Pydantic)
│   └── Invalid input format/schema
│
├── HTTPException (FastAPI)
│   ├── 400 Bad Request
│   ├── 401 Unauthorized
│   ├── 404 Not Found
│   └── 422 Unprocessable Entity
│
├── DatabaseError (SQLAlchemy)
│   └── Connection/integrity errors
│
└── ServiceError (Custom)
    ├── CryptoError
    ├── BluetoothError
    ├── FacialRecognitionError
    └── USBError
```

### Error Response Format

```json
{
    "success": false,
    "message": "User-friendly error message",
    "detail": "Technical/debugging details"
}
```

---

## Performance Considerations

### Caching Strategy

```
┌─────────────────────────────────┐
│      Cache Layer               │
├─────────────────────────────────┤
│ • Face encoding comparisons    │
│ • Device fingerprints          │
│ • User authentication sessions │
│ • Bluetooth device list        │
└─────────────────────────────────┘
         (Consider using Redis)
```

### Database Indexing

```sql
CREATE INDEX idx_users_username ON users(username);
CREATE INDEX idx_users_email ON users(email);
CREATE INDEX idx_pendrive_keys_user_id ON pendrive_keys(user_id);
CREATE INDEX idx_bluetooth_devices_user_id ON bluetooth_devices(user_id);
CREATE INDEX idx_mobile_devices_user_id ON mobile_devices(user_id);
CREATE INDEX idx_facial_features_user_id ON facial_features(user_id);
```

### Connection Pooling

```python
engine = create_engine(
    DATABASE_URL,
    pool_size=20,           # Connection pool size
    max_overflow=0,         # Don't create extra connections
    pool_pre_ping=True,     # Test connections before use
    pool_recycle=300        # Recycle connections every 5 min
)
```

---

## Scaling Architecture

### Horizontal Scaling (Future)

```
┌───────────────────────────────────────────────┐
│           Load Balancer (ALB/NLB)            │
├───────────────────────────────────────────────┤
│   ↓               ↓               ↓            │
├───────────────────────────────────────────────┤
│ API Instance 1   API Instance 2  API Instance 3│
│ (FastAPI)        (FastAPI)       (FastAPI)    │
└───────────────────────────────────────────────┘
            ↓               ↓               ↓
      ┌──────────────────────────────┐
      │   Database Connection Pool   │
      │      (PgBouncer)             │
      └──────────────────────────────┘
            ↓
┌──────────────────────────────┐
│    PostgreSQL Database       │
│    (Read Replicas possible)  │
└──────────────────────────────┘
```

### Microservices Decomposition (Long-term)

```
Monolith:
├── Auth API (Core)
├── Facial Recognition (Heavy compute)
├── Bluetooth Verification (Real-time)
└── OTP Delivery (Async)

Could become:
├── Auth Service
│   └── API Gateway
├── Facial Service (Separate service)
│   └── GPU instance
├── Device Service
│   └── Bluetooth scanning
└── Notification Service
    └── Message queue (RabbitMQ)
```

---

## Technology Stack

### Backend
- **Framework**: FastAPI (async, OpenAPI/Swagger support)
- **ORM**: SQLAlchemy (database agnostic)
- **Database**: PostgreSQL (scalable), SQLite (dev)
- **Validation**: Pydantic v2 (strict type checking)
- **Crypto**: cryptography library (AES-256-GCM)
- **Biometrics**: face_recognition (dlib-based)
- **Computer Vision**: OpenCV (face detection)
- **WebServer**: Uvicorn (ASGI)

### Dependencies
- **pyusb**: USB device handling
- **pyopenssl**: SSL/TLS support
- **python-multipart**: File upload handling
- **alembic**: Database migrations

### Testing
- **pytest**: Test framework
- **httpx**: Async HTTP testing
- **pytest-asyncio**: Async test support

### DevOps
- **Docker**: Containerization
- **Docker Compose**: Orchestration
- **Alembic**: Database versioning

---

## Security Best Practices

### Implemented ✅
- [x] Constant-time string comparison (prevent timing attacks)
- [x] Salt-based key hashing
- [x] AES-256-GCM encryption
- [x] Liveness detection (anti-spoofing)
- [x] Device fingerprinting
- [x] Input validation
- [x] CORS protection

### Recommended for Production
- [ ] HTTPS/TLS everywhere
- [ ] Rate limiting
- [ ] API key management
- [ ] JWT token signing
- [ ] Request logging
- [ ] Intrusion detection
- [ ] Regular security audits
- [ ] Backup encryption
- [ ] Key rotation policies

---

**Designed for scalability, security, and extensibility.**
