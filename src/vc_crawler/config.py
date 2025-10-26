"""Configuration management for VC crawler."""

from typing import Optional
from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    """Application settings with environment variable support."""
    
    model_config = SettingsConfigDict(
        env_file=".env",
        env_ignore_empty=True,
        extra="ignore"
    )
    
    # Service settings
    vc_crawler_port: int = 8000
    vc_crawler_host: str = "0.0.0.0"
    vc_crawler_log_level: str = "INFO"
    vc_crawler_debug: bool = False
    
    # Crawler settings
    crawler_delay_min: int = 1
    crawler_delay_max: int = 3
    crawler_timeout: int = 30
    crawler_max_concurrent: int = 5
    crawler_user_agent: str = (
        "Mozilla/5.0 (compatible; VCCrawler/1.0; +info@example.com)"
    )
    
    # Redis settings
    redis_url: Optional[str] = None
    cache_ttl: int = 3600
    
    # Proxy settings
    http_proxy: Optional[str] = None
    https_proxy: Optional[str] = None
    
    # Rate limiting
    rate_limit_requests_per_minute: int = 60
    rate_limit_burst: int = 10
    
    # Logging
    log_format: str = "JSON"
    log_file: str = "logs/vc-crawler.log"
    
    # Export settings
    export_max_records: int = 1000
    data_retention_days: int = 30


# Global settings instance
settings = Settings()