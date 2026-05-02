"""
FastAPI application initialization.

Provides the main FastAPI application instance with all routes,
middleware, and lifecycle events configured.
"""

import logging
from contextlib import asynccontextmanager
from typing import AsyncGenerator

from fastapi import FastAPI, Request, status
from fastapi.responses import JSONResponse
from fastapi.exceptions import RequestValidationError
from fastapi.middleware.cors import CORSMiddleware

from .core.config import get_settings
from .core.database import init_db, close_db
from .api.routes import router as tasks_router
from .api.chat import router as chat_router
from .api.reminders import router as reminders_router
from .websocket.manager import get_ws_manager
from .websocket.handlers import register_handlers
from .background.scheduler import get_scheduler
from .background.reminder_jobs import register_reminder_jobs
from .events.publisher import get_event_publisher

# Configure logging
logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s - %(name)s - %(levelname)s - %(message)s",
)
logger = logging.getLogger(__name__)

settings = get_settings()


@asynccontextmanager
async def lifespan(app: FastAPI) -> AsyncGenerator[None, None]:
    """
    Application lifespan manager.

    Handles startup and shutdown events for the FastAPI application.

    Yields:
        None: Control returns to FastAPI during application runtime.
    """
    # Startup
    logger.info("Starting up Task Management API...")
    logger.info("Environment: %s", settings.environment)

    # Initialize database tables only in development
    # In production/serverless, use Alembic migrations instead
    # In serverless, DB init is lazy per-invocation
    if settings.is_development:
        logger.info("Initializing database tables...")
        await init_db()

    # Initialize advanced features (Spec 005)
    if settings.enable_realtime_events:
        logger.info("Initializing WebSocket manager...")
        ws_manager = get_ws_manager()
        await ws_manager.initialize()

        logger.info("Initializing event publisher...")
        event_publisher = await get_event_publisher()

    if settings.enable_background_jobs:
        logger.info("Starting background job scheduler...")
        scheduler = get_scheduler()
        scheduler.start()

        # Register reminder jobs
        register_reminder_jobs(scheduler)
        logger.info("Background scheduler started with jobs")

    logger.info("Task Management API started successfully")

    yield

    # Shutdown
    logger.info("Shutting down Task Management API...")

    # Shutdown advanced features
    if settings.enable_background_jobs:
        logger.info("Shutting down background scheduler...")
        scheduler = get_scheduler()
        scheduler.shutdown()

    if settings.enable_realtime_events:
        logger.info("Closing WebSocket manager...")
        ws_manager = get_ws_manager()
        await ws_manager.close()

        logger.info("Closing event publisher...")
        event_publisher = await get_event_publisher()
        await event_publisher.close()

    await close_db()
    logger.info("Task Management API shutdown complete")


def create_application() -> FastAPI:
    """
    Create and configure the FastAPI application.

    Returns:
        FastAPI: Configured FastAPI application instance.
    """
    app = FastAPI(
        title="Task Management API",
        description="REST API for managing personal tasks with JWT authentication",
        version="1.0.0",
        docs_url="/docs",
        redoc_url="/redoc",
        openapi_url="/openapi.json",
        lifespan=lifespan,
    )

    # Configure CORS
    # In production, replace with specific origins
    if settings.is_development:
        app.add_middleware(
            CORSMiddleware,
            allow_origins=["*"],  # Dev only - restrict in production
            allow_credentials=True,
            allow_methods=["*"],
            allow_headers=["*"],
        )
    else:
        # Production CORS settings - support multiple origins
        frontend_origins = []
        if hasattr(settings, "frontend_url") and settings.frontend_url:
            # Split comma-separated origins
            frontend_origins = [origin.strip() for origin in settings.frontend_url.split(",")]
        
        # For local/Minikube deployment, allow all origins if FRONTEND_URL contains localhost/127.0.0.1
        # This is safe for local deployments
        allow_all_origins = any("localhost" in origin or "127.0.0.1" in origin or "192.168.49.2" in origin for origin in frontend_origins)
        
        if allow_all_origins and frontend_origins:
            # Allow all origins that match our local deployment pattern
            app.add_middleware(
                CORSMiddleware,
                allow_origins=["*"],  # Safe for local deployment
                allow_credentials=True,
                allow_methods=["*"],
                allow_headers=["*"],
            )
        else:
            app.add_middleware(
                CORSMiddleware,
                allow_origins=frontend_origins,
                allow_credentials=True,
                allow_methods=["GET", "POST", "PUT", "DELETE", "OPTIONS"],
                allow_headers=["Authorization", "Content-Type"],
            )

    # Include routers
    app.include_router(tasks_router)
    app.include_router(chat_router)
    app.include_router(reminders_router)

    # Register exception handlers
    register_exception_handlers(app)

    # Register health and root endpoints
    @app.get("/health", tags=["health"])
    async def health_check() -> dict:
        """
        Health check endpoint.

        Returns the current health status of the API.
        Used for load balancer health checks and monitoring.

        Returns:
            dict: Health status with timestamp.
        """
        return {
            "status": "healthy",
            "environment": settings.environment,
        }

    @app.get("/", tags=["root"])
    async def root() -> dict:
        """
        Root endpoint.

        Returns basic API information.
        """
        return {
            "name": "Task Management API",
            "version": "1.0.0",
            "docs": "/docs",
            "health": "/health",
        }

    return app


def register_exception_handlers(app: FastAPI) -> None:
    """
    Register global exception handlers for the application.

    Args:
        app: FastAPI application instance.
    """

    @app.exception_handler(RequestValidationError)
    async def validation_exception_handler(
        request: Request,
        exc: RequestValidationError,
    ) -> JSONResponse:
        """
        Handle Pydantic validation errors.

        Returns standardized error response for invalid request data.
        """
        errors = []
        for error in exc.errors():
            errors.append({
                "field": ".".join(str(loc) for loc in error["loc"]),
                "message": error["msg"],
                "type": error["type"],
            })

        return JSONResponse(
            status_code=status.HTTP_422_UNPROCESSABLE_ENTITY,
            content={
                "success": False,
                "data": None,
                "error": {
                    "code": "VALIDATION_ERROR",
                    "message": "Request validation failed",
                    "details": {"errors": errors},
                },
                "timestamp": None,  # Will be set by response model
            },
        )

    @app.exception_handler(Exception)
    async def general_exception_handler(
        request: Request,
        exc: Exception,
    ) -> JSONResponse:
        """
        Handle unhandled exceptions.

        Returns a generic error response for unexpected errors.
        Logs the exception for debugging.
        """
        logger.exception("Unhandled exception: %s", str(exc))

        return JSONResponse(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            content={
                "success": False,
                "data": None,
                "error": {
                    "code": "INTERNAL_ERROR",
                    "message": "An unexpected error occurred",
                    "details": None,
                },
                "timestamp": None,
            },
        )


# Create the application instance
app = create_application()

# Wrap with Socket.IO if realtime events are enabled
if settings.enable_realtime_events:
    import socketio
    ws_manager = get_ws_manager()
    register_handlers(ws_manager.sio)
    app = socketio.ASGIApp(ws_manager.sio, other_asgi_app=app)
    logger.info("Socket.IO ASGI app created")

