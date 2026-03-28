from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import JSONResponse, FileResponse
from fastapi.staticfiles import StaticFiles
from pathlib import Path
from app.api.v1.router import router as v1_router
from app.core.config import get_settings
from app.db.session import engine
from app.db.base import Base
import logging

# Set up logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

# Create database tables
Base.metadata.create_all(bind=engine)

# Initialize FastAPI app
app = FastAPI(
    title="Passwordless Authentication API",
    description="Multi-factor passwordless authentication with Pendrive, Bluetooth, Mobile Devices, and Facial Recognition",
    version="1.0.0"
)

# Get settings
settings = get_settings()

# Add CORS middleware
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


# Health check endpoint
@app.get("/health")
async def health_check():
    """Health check endpoint."""
    return {
        "status": "healthy",
        "service": "Passwordless Authentication API",
        "version": "1.0.0"
    }


# Root endpoint - Serve Frontend
@app.get("/", response_class=FileResponse)
async def root():
    """Root endpoint - Serve frontend HTML."""
    frontend_dir = Path(__file__).parent.parent / "frontend"
    frontend_file = frontend_dir / "index.html"
    if frontend_file.exists():
        return frontend_file
    return JSONResponse({"error": "Frontend not available"})


# API Info endpoint
@app.get("/api-info", include_in_schema=False)
async def api_info():
    """API information endpoint."""
    return {
        "name": "Passwordless Authentication API",
        "description": "Multi-factor passwordless authentication system",
        "version": "1.0.0",
        "authentication_factors": [
            "Pendrive-based encryption key",
            "Bluetooth hardware token",
            "Mobile device verification",
            "Facial recognition"
        ],
        "endpoints": {
            "signup": {
                "step1": "POST /api/v1/auth/signup/step1 - Create user account",
                "step2": "POST /api/v1/auth/signup/step2-pendrive - Register pendrive key",
                "step3": "POST /api/v1/auth/signup/step3-bluetooth - Register Bluetooth device",
                "step4": "POST /api/v1/auth/signup/step4-facial - Capture facial features"
            },
            "login": {
                "step1": "POST /api/v1/auth/login/step1-pendrive - Verify pendrive key",
                "step2": "POST /api/v1/auth/login/step2-bluetooth - Verify Bluetooth device",
                "step2_alt": "POST /api/v1/auth/login/step2-mobile-otp - Verify with mobile OTP",
                "step3": "POST /api/v1/auth/login/step3-facial - Verify facial features"
            },
            "devices": {
                "scan_bluetooth": "GET /api/v1/auth/signup/scan-bluetooth - Scan Bluetooth devices",
                "register_mobile": "POST /api/v1/auth/devices/mobile/register - Register mobile device",
                "list_connected": "GET /api/v1/auth/devices/bluetooth/connected - List connected Bluetooth devices"
            }
        }
    }


# Include v1 router
app.include_router(v1_router)


# Global exception handler
@app.exception_handler(Exception)
async def global_exception_handler(request, exc):
    """Global exception handler."""
    logger.error(f"Unhandled exception: {exc}")
    return JSONResponse(
        status_code=500,
        content={
            "success": False,
            "message": "Internal server error",
            "detail": str(exc)
        }
    )


# Serve static frontend files
FRONTEND_DIR = Path(__file__).parent.parent / "frontend"

@app.get("/{file_path:path}", include_in_schema=False)
async def serve_frontend_file(file_path: str):
    """Serve frontend files from the frontend directory."""
    file = FRONTEND_DIR / file_path
    
    # Check if file exists and is within frontend directory
    try:
        file = file.resolve()
        if file.exists() and file.is_file() and str(file).startswith(str(FRONTEND_DIR.resolve())):
            return FileResponse(file)
    except (ValueError, RuntimeError):
        pass
    
    # For any other path, serve index.html (for client-side routing)
    index_file = FRONTEND_DIR / "index.html"
    if index_file.exists():
        return FileResponse(index_file)
    
    return JSONResponse({"error": "Not found"}, status_code=404)


if __name__ == "__main__":
    import uvicorn
    uvicorn.run(
        "app.main:app",
        host="0.0.0.0",
        port=8000,
        reload=True,
        log_level="info"
    )
