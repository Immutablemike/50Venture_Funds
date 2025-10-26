"""FastAPI routes and endpoints."""

import time
from datetime import datetime
from typing import List, Optional

from fastapi import APIRouter, HTTPException, BackgroundTasks, Query
from fastapi.responses import FileResponse
import tempfile
import json
import csv
import io

from ..models import (
    CrawlRequest, CrawlResponse, VCInfo, HealthResponse, ExportRequest
)
from ..services import VCCrawlerService
from ..config import settings
from .. import __version__


# Create routers
health_router = APIRouter(tags=["health"])
crawler_router = APIRouter(prefix="/api/v1", tags=["crawler"])
export_router = APIRouter(prefix="/api/v1", tags=["export"])

# Service instance
crawler_service = VCCrawlerService()

# Track service start time for uptime
start_time = time.time()


@health_router.get("/health", response_model=HealthResponse)
async def health_check() -> HealthResponse:
    """Health check endpoint."""
    uptime = time.time() - start_time
    
    # Check dependencies (placeholder for now)
    dependencies = {
        "playwright": True,  # Would check if playwright is available
        "redis": True,       # Would check Redis connection if configured
    }
    
    return HealthResponse(
        status="healthy",
        version=__version__,
        uptime=uptime,
        dependencies=dependencies
    )


@crawler_router.post("/crawl/all", response_model=CrawlResponse)
async def crawl_all_vcs(
    request: CrawlRequest = CrawlRequest(),
    background_tasks: BackgroundTasks = None
) -> CrawlResponse:
    """Crawl all VCs and extract information."""
    try:
        response = await crawler_service.crawl_all_vcs(request)
        return response
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


@crawler_router.post("/crawl/batch", response_model=CrawlResponse)
async def crawl_batch_vcs(
    vc_ids: List[str],
    request: CrawlRequest = CrawlRequest()
) -> CrawlResponse:
    """Crawl specific VCs by ID."""
    try:
        response = await crawler_service.crawl_specific_vcs(vc_ids, request)
        return response
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


@crawler_router.get("/vc/{vc_id}", response_model=Optional[VCInfo])
async def get_vc_info(vc_id: str) -> Optional[VCInfo]:
    """Get cached VC information by ID."""
    try:
        vc_info = await crawler_service.get_vc_info(vc_id)
        if not vc_info:
            raise HTTPException(
                status_code=404, 
                detail=f"VC with ID '{vc_id}' not found"
            )
        return vc_info
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


@crawler_router.get("/vcs/list")
async def get_vc_list(
    force_refresh: bool = Query(False, description="Force refresh the VC list")
):
    """Get list of all available VCs."""
    try:
        vc_list = await crawler_service.get_vc_list(force_refresh)
        return vc_list
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


@export_router.get("/export/json")
async def export_json(
    vc_ids: Optional[List[str]] = Query(None),
    include_failed: bool = Query(False),
    limit: int = Query(100, le=settings.export_max_records)
):
    """Export VC data as JSON."""
    try:
        # This would integrate with a database or cache
        # For now, return a placeholder response
        data = {
            "message": "JSON export functionality coming soon",
            "parameters": {
                "vc_ids": vc_ids,
                "include_failed": include_failed,
                "limit": limit
            },
            "exported_at": datetime.utcnow().isoformat()
        }
        
        # Create temporary file
        with tempfile.NamedTemporaryFile(
            mode='w', 
            suffix='.json', 
            delete=False
        ) as f:
            json.dump(data, f, indent=2)
            temp_filename = f.name
        
        return FileResponse(
            temp_filename,
            media_type='application/json',
            filename=f'vc_data_{datetime.utcnow().strftime("%Y%m%d_%H%M%S")}.json'
        )
        
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


@export_router.get("/export/csv")
async def export_csv(
    vc_ids: Optional[List[str]] = Query(None),
    include_failed: bool = Query(False),
    limit: int = Query(100, le=settings.export_max_records)
):
    """Export VC data as CSV."""
    try:
        # Placeholder CSV data
        csv_data = [
            {
                "vc_name": "Sample VC",
                "website": "https://example.com",
                "investment_focus": "B2B SaaS, Fintech",
                "contact_email": "hello@example.com",
                "submission_email": "pitch@example.com",
                "crawled_at": datetime.utcnow().isoformat()
            }
        ]
        
        # Create CSV content
        output = io.StringIO()
        if csv_data:
            writer = csv.DictWriter(output, fieldnames=csv_data[0].keys())
            writer.writeheader()
            writer.writerows(csv_data)
        
        # Create temporary file
        with tempfile.NamedTemporaryFile(
            mode='w', 
            suffix='.csv', 
            delete=False
        ) as f:
            f.write(output.getvalue())
            temp_filename = f.name
        
        return FileResponse(
            temp_filename,
            media_type='text/csv',
            filename=f'vc_data_{datetime.utcnow().strftime("%Y%m%d_%H%M%S")}.csv'
        )
        
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))