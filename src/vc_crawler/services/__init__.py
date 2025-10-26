"""Business logic services for VC crawler."""

import asyncio
from datetime import datetime
from typing import List, Optional

from loguru import logger

from ..models import (
    VCListItem, VCList, VCInfo, CrawlRequest, CrawlResponse, 
    CrawlStatus
)
from ..crawler import VCListCrawler, VCWebsiteCrawler
from ..extractors import VCDataExtractor


class VCCrawlerService:
    """Main service for coordinating VC crawling operations."""
    
    def __init__(self) -> None:
        self.extractor = VCDataExtractor()
        self._vc_list_cache: Optional[VCList] = None
        
    async def get_vc_list(self, force_refresh: bool = False) -> VCList:
        """Get list of all VCs, with caching."""
        if self._vc_list_cache is None or force_refresh:
            async with VCListCrawler() as crawler:
                self._vc_list_cache = await crawler.get_vc_list()
        
        return self._vc_list_cache
    
    async def crawl_all_vcs(
        self, 
        request: CrawlRequest
    ) -> CrawlResponse:
        """Crawl all VCs and extract information."""
        started_at = datetime.utcnow()
        
        try:
            # Get VC list
            vc_list = await self.get_vc_list(request.force_refresh)
            
            # Filter VCs if specific IDs requested
            vcs_to_crawl = vc_list.vcs
            if request.vc_ids:
                vcs_to_crawl = [
                    vc for vc in vc_list.vcs 
                    if vc.vc_id in request.vc_ids
                ]
            
            logger.info(f"Starting crawl of {len(vcs_to_crawl)} VCs")
            
            # Crawl VC websites
            async with VCWebsiteCrawler() as crawler:
                # Update crawler settings from request
                if hasattr(crawler, 'set_delays'):
                    crawler.set_delays(request.delay_min, request.delay_max)
                
                raw_results = await crawler.crawl_multiple(vcs_to_crawl)
            
            # Process results with data extraction
            processed_results = []
            for raw_result in raw_results:
                if raw_result.status == CrawlStatus.SUCCESS:
                    # Apply data extraction here
                    processed_result = await self._enhance_vc_info(raw_result)
                    processed_results.append(processed_result)
                else:
                    processed_results.append(raw_result)
            
            # Calculate statistics
            successful = sum(
                1 for result in processed_results 
                if result.status == CrawlStatus.SUCCESS
            )
            failed = len(processed_results) - successful
            
            return CrawlResponse(
                status=CrawlStatus.SUCCESS,
                total_requested=len(vcs_to_crawl),
                successful=successful,
                failed=failed,
                results=processed_results,
                started_at=started_at,
                completed_at=datetime.utcnow()
            )
            
        except Exception as e:
            logger.error(f"Crawling failed: {str(e)}")
            return CrawlResponse(
                status=CrawlStatus.FAILED,
                total_requested=0,
                successful=0,
                failed=0,
                results=[],
                errors=[str(e)],
                started_at=started_at,
                completed_at=datetime.utcnow()
            )
    
    async def crawl_specific_vcs(
        self, 
        vc_ids: List[str],
        request: CrawlRequest
    ) -> CrawlResponse:
        """Crawl specific VCs by ID."""
        request.vc_ids = vc_ids
        return await self.crawl_all_vcs(request)
    
    async def get_vc_info(self, vc_id: str) -> Optional[VCInfo]:
        """Get cached VC information by ID."""
        # In a real implementation, this would check a cache/database
        # For now, we'll return None to indicate no cached data
        return None
    
    async def _enhance_vc_info(self, vc_info: VCInfo) -> VCInfo:
        """Enhance VC info with extracted data."""
        # This would typically involve:
        # 1. Re-visiting the website with the extractor
        # 2. Applying the data extraction logic
        # 3. Updating the VCInfo object
        
        # For now, return the original info
        # The actual implementation would integrate with the crawler
        # to get the raw website content and apply extraction
        
        return vc_info