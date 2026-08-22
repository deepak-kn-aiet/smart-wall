import logging
from fastapi import FastAPI, HTTPException, Request, status
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import JSONResponse

from app.api.v1.router import api_router
from app.core.config import settings
from app.core.database import check_database_connection

logger = logging.getLogger("smart_painter")

app = FastAPI(
    title=settings.APP_NAME,
    version="0.1.0",
    description="Backend API for Smart Building Painting Cost Estimator",
    debug=settings.DEBUG,
)

# Configure CORS for frontend integration
cors_origins = (
    settings.CORS_ORIGINS
    if isinstance(settings.CORS_ORIGINS, list)
    else [o.strip() for o in settings.CORS_ORIGINS.split(",") if o.strip()]
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=cors_origins,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

app.include_router(api_router)


@app.get("/health", tags=["Health"])
def health_check():
    """Application health endpoint returning system operational status."""
    return {"status": "healthy"}


@app.get("/health/db", tags=["Health"])
async def db_health_check():
    """Database health endpoint verifying database connectivity."""
    is_connected = await check_database_connection()
    if not is_connected:
        raise HTTPException(
            status_code=status.HTTP_503_SERVICE_UNAVAILABLE,
            detail={"database": "unreachable"},
        )
    return {"database": "healthy"}


@app.exception_handler(Exception)
async def global_exception_handler(request: Request, exc: Exception):
    """Global exception handler preventing internal stack trace or credential leakage."""
    if isinstance(exc, HTTPException):
        return JSONResponse(
            status_code=exc.status_code,
            content={"detail": exc.detail},
            headers=getattr(exc, "headers", None),
        )

    logger.error(f"Unhandled server error on {request.method} {request.url}: {exc}", exc_info=True)

    if settings.DEBUG:
        message = str(exc)
    else:
        message = "An internal server error occurred."

    return JSONResponse(
        status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
        content={"detail": message},
    )
