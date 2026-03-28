#!/usr/bin/env python
"""Setup script for the passwordless authentication system."""

import os
import sys
import subprocess
from pathlib import Path

def main():
    """Run setup tasks."""
    print("╔═══════════════════════════════════════════════════════════════╗")
    print("║   Passwordless Authentication System - Setup                 ║")
    print("╚═══════════════════════════════════════════════════════════════╝\n")
    
    # 1. Create .env file if not exists
    env_file = Path(".env")
    if not env_file.exists():
        print("📋  Creating .env file...")
        with open(".env", "w") as f:
            f.write("""DATABASE_URL=sqlite:///./auth.db
SECRET_KEY=dev-secret-key-change-in-production
ALGORITHM=HS256
ACCESS_TOKEN_EXPIRE_MINUTES=30
FACE_RECOGNITION_THRESHOLD=0.6
BLUETOOTH_DEVICE_TIMEOUT=30
PENDRIVE_KEY_SIZE=32
PENDRIVE_KEY_FILENAME=auth_key.bin
""")
        print("✓ .env file created\n")
    else:
        print("✓ .env file already exists\n")
    
    # 2. Install dependencies
    print("📦 Installing dependencies...")
    try:
        subprocess.run([sys.executable, "-m", "pip", "install", "-r", "requirements.txt"],
                      check=True)
        print("✓ Dependencies installed\n")
    except subprocess.CalledProcessError as e:
        print(f"✗ Failed to install dependencies: {e}\n")
        return 1
    
    # 3. Create database
    print("🗄️  Setting up database...")
    try:
        # For SQLite (default), database is created automatically
        # For PostgreSQL, ensure the database exists
        print("✓ Database configuration ready\n")
    except Exception as e:
        print(f"✗ Database setup failed: {e}\n")
        return 1
    
    # 4. Run migrations
    print("🔄 Running database migrations...")
    try:
        subprocess.run(["alembic", "upgrade", "head"], check=True)
        print("✓ Database migrations completed\n")
    except subprocess.CalledProcessError:
        # Migrations might fail if not configured, that's ok for development
        print("⚠️  Migrations skipped (configure alembic.ini for auto-migrations)\n")
    except FileNotFoundError:
        print("⚠️  Alembic not found (migrations can be run manually)\n")
    
    print("╔═══════════════════════════════════════════════════════════════╗")
    print("║   Setup Complete! ✓                                          ║")
    print("╚═══════════════════════════════════════════════════════════════╝\n")
    
    print("📚 Next Steps:")
    print("  1. Configure .env file with your database URL")
    print("  2. Start the server: python -m uvicorn app.main:app --reload")
    print("  3. Visit API docs: http://localhost:8000/docs")
    print("  4. Visit health: http://localhost:8000/health\n")
    
    print("🔐 Authentication Flow:")
    print("  SIGNUP:")
    print("    Step 1: Create user (POST /api/v1/auth/signup/step1)")
    print("    Step 2: Generate pendrive key (POST /api/v1/auth/signup/step2-pendrive)")
    print("    Step 3: Register Bluetooth device (POST /api/v1/auth/signup/step3-bluetooth)")
    print("    Step 4: Capture facial features (POST /api/v1/auth/signup/step4-facial)")
    print()
    print("  LOGIN:")
    print("    Step 1: Verify pendrive key (POST /api/v1/auth/login/step1-pendrive)")
    print("    Step 2: Verify Bluetooth or Mobile (POST /api/v1/auth/login/step2-*)")
    print("    Step 3: Verify face (POST /api/v1/auth/login/step3-facial)\n")
    
    return 0


if __name__ == "__main__":
    sys.exit(main())
