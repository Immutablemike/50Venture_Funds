"""Main FastAPI application for VC crawler."""

from contextlib import asynccontextmanager
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from loguru import logger

from .api import health_router, crawler_router, export_router
from .config import settings
from . import __version__


@asynccontextmanager
async def lifespan(app: FastAPI):
    """Application lifespan manager."""
    logger.info(f"Starting VC Crawler service v{__version__}")
    logger.info(f"Configuration: {settings.model_dump()}")
    
    # Startup
    yield
    
    # Shutdown
    logger.info("Shutting down VC Crawler service")


def create_app() -> FastAPI:
    """Create and configure FastAPI application."""
    app = FastAPI(
        title="VC Crawler API",
        description="Production-ready VC website crawler and contact extractor",
        version=__version__,
        lifespan=lifespan,
        docs_url="/docs",
        redoc_url="/redoc"
    )
    
    # Add CORS middleware
    app.add_middleware(
        CORSMiddleware,
        allow_origins=["*"],  # Configure appropriately for production
        allow_credentials=True,
        allow_methods=["*"],
        allow_headers=["*"],
    )
    
    # Include routers
    app.include_router(health_router)
    app.include_router(crawler_router)
    app.include_router(export_router)
    
    @app.get("/")
    async def root():
        """Root endpoint with basic info."""
        return {
            "service": "VC Crawler API",
            "version": __version__,
            "status": "running",
            "docs": "/docs",
            "health": "/health"
        }
    
    return app


# Create the app instance
app = create_app()


if __name__ == "__main__":
    import uvicorn
    
    uvicorn.run(
        "vc_crawler.main:app",
        host=settings.vc_crawler_host,
        port=settings.vc_crawler_port,
        reload=settings.vc_crawler_debug,
        log_level=settings.vc_crawler_log_level.lower()
    )