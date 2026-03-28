# Quick Start Guide

## 🚀 5-Minute Setup

### Option 1: Using Docker (Recommended)

```bash
# Navigate to project
cd /home/omkar/Downloads/Final_hackathon

# Start with Docker Compose
docker-compose up -d

# View logs
docker-compose logs -f api

# Access API
open http://localhost:8000/docs
```

That's it! You now have:
- ✅ FastAPI running on port 8000
- ✅ PostgreSQL database on port 5432
- ✅ pgAdmin on port 5050

### Option 2: Local Development

```bash
# Install dependencies
pip install -r requirements.txt

# Setup database (auto-creates if SQLite)
python -c "from app.db.session import engine; from app.db.base import Base; Base.metadata.create_all(bind=engine)"

# Start server
python -m uvicorn app.main:app --reload

# Visit
open http://localhost:8000/docs
```

---

## 📝 Test the API (Step-by-Step)

### 1️⃣ Create a User

Open http://localhost:8000/docs and click "Try it out" for:

```
POST /api/v1/auth/signup/step1
```

Body:
```json
{
    "username": "testuser",
    "email": "test@example.com"
}
```

Response:
```json
{
    "success": true,
    "user_id": 1,
    "next_step": "pendrive_setup"
}
```

**Remember your user_id!**

### 2️⃣ Setup Pendrive Key (Requires USB)

```
POST /api/v1/auth/signup/step2-pendrive
```

Body:
```json
{
    "user_id": 1,
    "usb_path": null
}
```

⚠️ You'll need a connected USB pendrive for this step.

### 3️⃣ Register Bluetooth Device

First, scan available devices:
```
GET /api/v1/auth/signup/scan-bluetooth
```

Then register one:
```
POST /api/v1/auth/signup/step3-bluetooth
```

Body:
```json
{
    "user_id": 1,
    "device_address": "00:11:22:33:44:55",
    "device_name": "My Device"
}
```

### 4️⃣ Capture Facial Features

```
POST /api/v1/auth/signup/step4-facial
```

Upload a photo with your face.

---

## 🔧 Configuration

### Change Database

Edit `.env`:

**PostgreSQL:**
```env
DATABASE_URL=postgresql://user:password@localhost:5432/passwordless_auth
```

**SQLite (Default):**
```env
DATABASE_URL=sqlite:///./auth.db
```

**MySQL:**
```env
DATABASE_URL=mysql://user:password@localhost:3306/passwordless_auth
```

### Change Server Port

```bash
python -m uvicorn app.main:app --port 8080
```

### Enable Debug Logging

```bash
python -m uvicorn app.main:app --log-level debug
```

---

## 📚 Project Structure

```
app/
├── api/              # API endpoints
├── core/             # Configuration
├── db/               # Database models & sessions  
├── models/           # SQLAlchemy models
├── schemas/          # Pydantic schemas
├── services/         # Business logic
│   ├── auth_service.py          ← Main authentication
│   ├── crypto_service.py        ← Encryption
│   ├── facial_service.py        ← Face recognition
│   ├── usb_service.py           ← Pendrive handling
│   ├── bluetooth_service.py     ← Bluetooth devices
│   └── mobile_service.py        ← Mobile verification
└── main.py           # FastAPI app
```

---

## 🐛 Troubleshooting

### Issue: Port 8000 Already in Use
```bash
# Use different port
python -m uvicorn app.main:app --port 8001
```

### Issue: Database Error
```bash
# Reset database
rm auth.db
python -c "from app.db.session import engine; from app.db.base import Base; Base.metadata.create_all(bind=engine)"
```

### Issue: Import Error
```bash
# Ensure you're in correct directory
cd /home/omkar/Downloads/Final_hackathon

# Check Python path
export PYTHONPATH="${PYTHONPATH}:$(pwd)"
```

### Issue: Facial Recognition Module Missing
```bash
# Install required packages
pip install face-recognition dlib opencv-python
```

---

## 📖 Next Steps

1. **Read Full README**: [README.md](README.md)
2. **API Documentation**: [API_DOCUMENTATION.md](API_DOCUMENTATION.md)
3. **Deployment Guide**: [DEPLOYMENT.md](DEPLOYMENT.md)
4. **View Code**: Start with [app/main.py](app/main.py)

---

## ⚡ Key Features

- ✅ Multi-factor passwordless authentication
- ✅ Pendrive-based encryption key
- ✅ Bluetooth hardware token
- ✅ Mobile device verification with OTP
- ✅ Facial recognition with liveness detection
- ✅ Comprehensive API documentation
- ✅ Docker support
- ✅ Production-ready code

---

## 🔐 Security Notes

This is a **demonstration** system. For production:

1. ✅ Change `SECRET_KEY` in .env
2. ✅ Enable HTTPS/TLS
3. ✅ Setup proper database backups
4. ✅ Implement rate limiting
5. ✅ Add request logging/monitoring
6. ✅ Regular security audits

---

## 📞 Getting Help

- 📚 Read existing documentation
- 🔍 Check test files: `tests/`
- 💬 Review code comments
- 📝 Check git history for examples

---

**Ready to build passwordless authentication? Let's go! 🚀**
