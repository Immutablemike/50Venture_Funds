"""Main crawler implementation."""

import asyncio
import random
from typing import List, Optional
from urllib.parse import urljoin, urlparse

from playwright.async_api import async_playwright, Browser, Page
from loguru import logger

from ..models import VCListItem, VCList, VCInfo, CrawlStatus
from ..config import settings


class VCListCrawler:
    """Crawler for extracting VC list from the main site."""
    
    MAIN_SITE_URL = "https://50vcs.super.site/"
    
    def __init__(self) -> None:
        self.browser: Optional[Browser] = None
        
    async def __aenter__(self) -> "VCListCrawler":
        """Async context manager entry."""
        playwright = await async_playwright().start()
        self.browser = await playwright.chromium.launch(
            headless=True,
            args=['--no-sandbox', '--disable-dev-shm-usage']
        )
        return self
        
    async def __aexit__(self, exc_type, exc_val, exc_tb) -> None:
        """Async context manager exit."""
        if self.browser:
            await self.browser.close()
            
    async def get_vc_list(self) -> VCList:
        """Extract all VC firms from the main website."""
        if not self.browser:
            raise RuntimeError("Browser not initialized")
            
        page = await self.browser.new_page()
        
        try:
            logger.info(f"Navigating to {self.MAIN_SITE_URL}")
            await page.goto(self.MAIN_SITE_URL, timeout=30000)
            
            # Wait for the list to load
            await page.wait_for_selector('article ul li a', timeout=10000)
            
            # Extract all VC links
            vc_links = await page.evaluate("""
                () => {
                    const links = Array.from(
                        document.querySelectorAll('article ul li a')
                    );
                    return links.map(link => ({
                        name: link.textContent.trim(),
                        url: link.href
                    }));
                }
            """)
            
            vcs = []
            for link_data in vc_links:
                name = link_data['name']
                url = link_data['url']
                
                # Generate VC ID from name
                vc_id = name.lower().replace(' ', '-').replace('.', '')
                vc_id = ''.join(c for c in vc_id if c.isalnum() or c == '-')
                
                vcs.append(VCListItem(
                    name=name,
                    url=url,
                    vc_id=vc_id
                ))
            
            logger.info(f"Extracted {len(vcs)} VC firms")
            
            return VCList(
                vcs=vcs,
                total_count=len(vcs)
            )
            
        finally:
            await page.close()


class VCWebsiteCrawler:
    """Crawler for individual VC websites."""
    
    def __init__(self) -> None:
        self.browser: Optional[Browser] = None
        
    async def __aenter__(self) -> "VCWebsiteCrawler":
        """Async context manager entry."""
        playwright = await async_playwright().start()
        self.browser = await playwright.chromium.launch(
            headless=True,
            args=['--no-sandbox', '--disable-dev-shm-usage']
        )
        return self
        
    async def __aexit__(self, exc_type, exc_val, exc_tb) -> None:
        """Async context manager exit."""
        if self.browser:
            await self.browser.close()
            
    async def crawl_vc(self, vc_item: VCListItem) -> VCInfo:
        """Crawl individual VC website and extract information."""
        if not self.browser:
            raise RuntimeError("Browser not initialized")
            
        logger.info(f"Crawling {vc_item.name} at {vc_item.url}")
        
        page = await self.browser.new_page()
        page.set_default_timeout(settings.crawler_timeout * 1000)
        
        try:
            # Add random delay for rate limiting
            delay = random.uniform(
                settings.crawler_delay_min, 
                settings.crawler_delay_max
            )
            await asyncio.sleep(delay)
            
            # Navigate to VC website
            await page.goto(str(vc_item.url), timeout=30000)
            
            # Extract page content
            content = await page.evaluate("""
                () => {
                    return {
                        title: document.title,
                        text: document.body.innerText,
                        html: document.body.innerHTML,
                        links: Array.from(document.querySelectorAll('a')).map(
                            a => ({href: a.href, text: a.textContent.trim()})
                        )
                    };
                }
            """)
            
            # Create VCInfo with extracted data
            vc_info = VCInfo(
                name=vc_item.name,
                website=vc_item.url,
                status=CrawlStatus.SUCCESS
            )
            
            # TODO: Implement data extraction logic here
            # This will be handled by the extractors module
            
            logger.info(f"Successfully crawled {vc_item.name}")
            return vc_info
            
        except Exception as e:
            logger.error(f"Failed to crawl {vc_item.name}: {str(e)}")
            return VCInfo(
                name=vc_item.name,
                website=vc_item.url,
                status=CrawlStatus.FAILED,
                error_message=str(e)
            )
            
        finally:
            await page.close()
            
    async def crawl_multiple(
        self, 
        vc_items: List[VCListItem]
    ) -> List[VCInfo]:
        """Crawl multiple VC websites with concurrency control."""
        semaphore = asyncio.Semaphore(settings.crawler_max_concurrent)
        
        async def crawl_with_semaphore(item: VCListItem) -> VCInfo:
            async with semaphore:
                return await self.crawl_vc(item)
        
        tasks = [crawl_with_semaphore(item) for item in vc_items]
        results = await asyncio.gather(*tasks, return_exceptions=True)
        
        # Convert exceptions to failed VCInfo objects
        processed_results = []
        for i, result in enumerate(results):
            if isinstance(result, Exception):
                processed_results.append(VCInfo(
                    name=vc_items[i].name,
                    website=vc_items[i].url,
                    status=CrawlStatus.FAILED,
                    error_message=str(result)
                ))
            else:
                processed_results.append(result)
        
        return processed_results