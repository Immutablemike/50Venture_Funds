"""Pydantic models for VC crawler data structures."""

from datetime import datetime
from enum import Enum
from typing import List, Optional, Dict

from pydantic import BaseModel, HttpUrl, EmailStr, Field


class CrawlStatus(str, Enum):
    """Status of crawling operation."""
    PENDING = "pending"
    IN_PROGRESS = "in_progress"
    SUCCESS = "success"
    FAILED = "failed"
    TIMEOUT = "timeout"
    RATE_LIMITED = "rate_limited"


class ContactInfo(BaseModel):
    """Contact information for a VC firm."""
    emails: List[EmailStr] = Field(default_factory=list, description="General contact emails")
    phones: List[str] = Field(default_factory=list, description="Phone numbers")
    addresses: List[str] = Field(default_factory=list, description="Physical addresses")
    social_media: Dict[str, str] = Field(default_factory=dict, description="Social media links")


class VCInfo(BaseModel):
    """Complete information about a VC firm."""
    name: str = Field(..., description="VC firm name")
    website: HttpUrl = Field(..., description="Official website URL")
    investment_focus: List[str] = Field(default_factory=list, description="Investment sectors and focus areas")
    contact_info: ContactInfo = Field(default_factory=ContactInfo, description="Contact information")
    submission_links: List[HttpUrl] = Field(default_factory=list, description="Application/pitch submission links")
    submission_emails: List[EmailStr] = Field(default_factory=list, description="Email addresses for submissions")
    firm_description: Optional[str] = Field(None, description="Description of the firm")
    investment_stage: List[str] = Field(default_factory=list, description="Investment stages (seed, series A, etc.)")
    geographic_focus: List[str] = Field(default_factory=list, description="Geographic investment focus")
    check_size: Optional[str] = Field(None, description="Typical investment check size")
    portfolio_companies: List[str] = Field(default_factory=list, description="Notable portfolio companies")
    crawled_at: datetime = Field(default_factory=datetime.utcnow, description="When the data was crawled")
    status: CrawlStatus = Field(default=CrawlStatus.PENDING, description="Crawling status")
    error_message: Optional[str] = Field(None, description="Error message if crawling failed")


class VCListItem(BaseModel):
    """Individual VC item from the main list."""
    name: str = Field(..., description="VC firm name")
    url: HttpUrl = Field(..., description="VC website URL")
    vc_id: str = Field(..., description="Unique identifier for the VC")


class VCList(BaseModel):
    """List of all VCs from the main website."""
    vcs: List[VCListItem] = Field(..., description="List of VC firms")
    crawled_at: datetime = Field(default_factory=datetime.utcnow, description="When the list was crawled")
    total_count: int = Field(..., description="Total number of VCs")


class CrawlRequest(BaseModel):
    """Request to crawl specific VCs."""
    vc_ids: Optional[List[str]] = Field(None, description="Specific VC IDs to crawl, if None crawl all")
    force_refresh: bool = Field(default=False, description="Force refresh cached data")
    delay_min: int = Field(default=1, description="Minimum delay between requests in seconds")
    delay_max: int = Field(default=3, description="Maximum delay between requests in seconds")


class CrawlResponse(BaseModel):
    """Response from crawling operation."""
    status: CrawlStatus = Field(..., description="Overall crawling status")
    total_requested: int = Field(..., description="Total number of VCs requested to crawl")
    successful: int = Field(..., description="Number of successful crawls")
    failed: int = Field(..., description="Number of failed crawls")
    results: List[VCInfo] = Field(..., description="Crawled VC information")
    errors: List[str] = Field(default_factory=list, description="Error messages")
    started_at: datetime = Field(default_factory=datetime.utcnow, description="When crawling started")
    completed_at: Optional[datetime] = Field(None, description="When crawling completed")


class HealthResponse(BaseModel):
    """Health check response."""
    status: str = Field(..., description="Service status")
    version: str = Field(..., description="Service version")
    timestamp: datetime = Field(default_factory=datetime.utcnow, description="Current timestamp")
    uptime: float = Field(..., description="Service uptime in seconds")
    dependencies: Dict[str, bool] = Field(..., description="Status of external dependencies")


class ExportRequest(BaseModel):
    """Request for data export."""
    format: str = Field(..., description="Export format (csv, json)")
    vc_ids: Optional[List[str]] = Field(None, description="Specific VC IDs to export")
    include_failed: bool = Field(default=False, description="Include failed crawl attempts")
    date_from: Optional[datetime] = Field(None, description="Export data from this date")
    date_to: Optional[datetime] = Field(None, description="Export data to this date")