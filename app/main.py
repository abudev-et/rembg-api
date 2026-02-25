from fastapi import FastAPI, File, UploadFile, HTTPException, status
from fastapi.responses import StreamingResponse, JSONResponse
from fastapi.middleware.cors import CORSMiddleware
import io
import time
import psutil
import logging
from .processor import remove_background
from .config import settings
from .model import get_session
from .middleware import RateLimitMiddleware
from .logging_config import setup_logging

# Setup logging
logger = setup_logging()

app = FastAPI(
    title=settings.APP_NAME,
    version=settings.APP_VERSION,
    description="API for removing backgrounds from portrait images using AI"
)

# Add CORS middleware
app.add_middleware(
    CORSMiddleware,
    allow_origins=settings.CORS_ORIGINS,
    allow_credentials=settings.CORS_ALLOW_CREDENTIALS,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Add rate limiting middleware
app.add_middleware(RateLimitMiddleware)

# Health check endpoints
@app.get("/health")
async def health_check():
    """Basic health check endpoint"""
    return {
        "status": "healthy",
        "timestamp": time.time(),
        "version": settings.APP_VERSION
    }

@app.get("/ready")
async def readiness_check():
    """Readiness check - verifies AI model is loaded"""
    try:
        session = get_session()
        return {
            "status": "ready",
            "timestamp": time.time(),
            "model": settings.MODEL_NAME,
            "memory_usage": psutil.virtual_memory().percent
        }
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_503_SERVICE_UNAVAILABLE,
            detail=f"Service not ready: {str(e)}"
        )

@app.get("/")
async def root():
    """Root endpoint with API info"""
    return {
        "name": settings.APP_NAME,
        "version": settings.APP_VERSION,
        "endpoints": {
            "health": "/health",
            "ready": "/ready", 
            "docs": "/docs",
            "remove_bg": "/remove-bg"
        }
    }

@app.post("/remove-bg")
async def remove_bg(file: UploadFile = File(...)):
    """Remove background from uploaded image"""
    logger.info(f"Processing background removal request for file: {file.filename}")
    
    # Validate file size
    if file.size and file.size > settings.MAX_FILE_SIZE:
        logger.warning(f"File size exceeded: {file.size} bytes")
        raise HTTPException(
            status_code=status.HTTP_413_REQUEST_ENTITY_TOO_LARGE,
            detail=f"File size exceeds maximum allowed size of {settings.MAX_FILE_SIZE} bytes"
        )
    
    # Validate file extension
    file_extension = file.filename.split('.')[-1].lower() if file.filename else ""
    if file_extension not in settings.ALLOWED_EXTENSIONS:
        logger.warning(f"Invalid file extension: {file_extension}")
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=f"File type not allowed. Allowed types: {', '.join(settings.ALLOWED_EXTENSIONS)}"
        )
    
    try:
        start_time = time.time()
        image_bytes = await file.read()
        result = remove_background(image_bytes)
        processing_time = time.time() - start_time
        
        logger.info(f"Successfully processed image in {processing_time:.2f} seconds")
        
        return StreamingResponse(
            io.BytesIO(result),
            media_type="image/png"
        )
    except Exception as e:
        logger.error(f"Error processing image: {str(e)}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Error processing image: {str(e)}"
        )
