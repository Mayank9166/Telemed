"""
FastAPI Application Entry Point

This module initializes and configures the main FastAPI application with:
- CORS middleware for frontend communication
- Request logging for debugging
- Database lifecycle management
- API route registration
- Exception handling
- Health check endpoints

The application serves as the backend for the telemedicine platform,
providing APIs for authentication, doctor management, appointment booking,
real-time notifications, and video consultations.
"""
from fastapi import FastAPI, Request
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import JSONResponse
from contextlib import asynccontextmanager
from app.core.config import settings
from app.core.logging import setup_logging, get_logger
from app.core.middleware import RequestLoggingMiddleware
from app.core.database import init_db, close_db
from app.api import auth, users, doctors, availability, appointments, notifications, video, websocket

# Setup logging
setup_logging()
logger = get_logger(__name__)


@asynccontextmanager
async def lifespan(app: FastAPI):
    """
    Application lifespan management.
    
    Startup: Initialize application resources
    Shutdown: Clean up resources
    """
    # Startup
    logger.info("Starting application...")
    # Initialize database tables on startup
    await init_db()
    
    # Start scheduler if enabled
    if settings.ENABLE_SCHEDULER:
        try:
            from app.services.scheduler import start_scheduler
            start_scheduler()
            logger.info("Scheduler started")
        except Exception as e:
            logger.error(f"Failed to start scheduler: {e}")
    
    yield
    
    # Shutdown
    logger.info("Shutting down application...")
    await close_db()


# Create FastAPI app
app = FastAPI(
    title=settings.APP_NAME,
    version=settings.VERSION,
    docs_url="/docs",
    redoc_url="/redoc",
    openapi_url="/openapi.json",
    lifespan=lifespan,
)

# CORS middleware - Allow frontend to communicate with backend
app.add_middleware(
    CORSMiddleware,
    allow_origins=settings.allowed_origins_list,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Custom middleware for request logging
app.add_middleware(RequestLoggingMiddleware)

# Exception handlers
@app.exception_handler(Exception)
async def global_exception_handler(request: Request, exc: Exception):
    """Global exception handler - logs errors and returns safe error response."""
    logger.error(f"Unhandled exception: {exc}", exc_info=True)
    return JSONResponse(
        status_code=500,
        content={"detail": "Internal server error"}
    )


# Health check endpoints
@app.get("/health")
async def health_check():
    """Health check endpoint - used to verify API is running."""
    return {"status": "healthy", "version": settings.VERSION}


@app.get("/version")
async def version():
    """Version endpoint - returns current API version and environment."""
    return {
        "version": settings.VERSION,
        "environment": settings.ENVIRONMENT,
    }


# Include routers - Register all API endpoints
app.include_router(auth.router, prefix="/auth", tags=["Authentication"])
app.include_router(users.router, prefix="/users", tags=["Users"])
app.include_router(doctors.router, prefix="/doctors", tags=["Doctors"])
app.include_router(availability.router, prefix="", tags=["Availability"])  # No prefix - routes already have /doctors/{id}/availability
app.include_router(appointments.router, prefix="/appointments", tags=["Appointments"])
app.include_router(appointments.doctor_router, prefix="/doctors", tags=["Appointments"])  # Doctor appointments
app.include_router(appointments.patient_router, prefix="/patients", tags=["Appointments"])  # Patient appointments
app.include_router(notifications.router, prefix="/notifications", tags=["Notifications"])
app.include_router(video.router, prefix="/video", tags=["Video"])
app.include_router(websocket.router, prefix="/ws", tags=["WebSocket"])



# Root endpoint
@app.get("/")
async def root():
    """Root endpoint."""
    return {
        "message": "Telemedicine Appointment Scheduler API",
        "version": settings.VERSION,
        "docs": "/docs",
    }


if __name__ == "__main__":
    import uvicorn
    uvicorn.run(
        "app.main:app",
        host=settings.API_HOST,
        port=settings.API_PORT,
        reload=settings.DEBUG,
    )
