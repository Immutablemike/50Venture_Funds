#!/usr/bin/env python3
"""
Quick test script to verify the VC crawler functionality.
This runs independently without the full FastAPI setup.
"""

import asyncio
import sys
import os

# Add src to path so we can import our modules
sys.path.insert(0, os.path.join(os.path.dirname(__file__), 'src'))

async def test_vc_list_extraction():
    """Test extracting VC list from the main site."""
    try:
        from playwright.async_api import async_playwright
        
        print("🔍 Testing VC list extraction from https://50vcs.super.site/")
        
        async with async_playwright() as p:
            browser = await p.chromium.launch(headless=True)
            page = await browser.new_page()
            
            # Navigate to the site
            await page.goto("https://50vcs.super.site/", timeout=30000)
            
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
            
            await browser.close()
            
            print(f"✅ Successfully extracted {len(vc_links)} VC firms:")
            for i, vc in enumerate(vc_links[:5], 1):
                print(f"  {i}. {vc['name']} - {vc['url']}")
            
            if len(vc_links) > 5:
                print(f"  ... and {len(vc_links) - 5} more")
            
            return vc_links
            
    except Exception as e:
        print(f"❌ Error extracting VC list: {str(e)}")
        return []


async def test_single_vc_crawl(vc_url: str, vc_name: str):
    """Test crawling a single VC website."""
    try:
        from playwright.async_api import async_playwright
        
        print(f"\n🌐 Testing crawl of {vc_name} at {vc_url}")
        
        async with async_playwright() as p:
            browser = await p.chromium.launch(headless=True)
            page = await browser.new_page()
            
            # Navigate to VC website
            await page.goto(vc_url, timeout=30000)
            
            # Extract basic content
            content = await page.evaluate("""
                () => {
                    return {
                        title: document.title,
                        textLength: document.body.innerText.length,
                        linkCount: document.querySelectorAll('a').length,
                        emailCount: (document.body.innerText.match(/[a-zA-Z0-9._%+-]+@[a-zA-Z0-9.-]+\.[a-zA-Z]{2,}/g) || []).length
                    };
                }
            """)
            
            await browser.close()
            
            print(f"✅ Successfully crawled {vc_name}:")
            print(f"  Title: {content['title']}")
            print(f"  Text length: {content['textLength']} characters")
            print(f"  Links found: {content['linkCount']}")
            print(f"  Emails detected: {content['emailCount']}")
            
            return content
            
    except Exception as e:
        print(f"❌ Error crawling {vc_name}: {str(e)}")
        return None


async def main():
    """Main test function."""
    print("🚀 VC Crawler Test Suite")
    print("=" * 50)
    
    # Test 1: Extract VC list
    vc_list = await test_vc_list_extraction()
    
    if not vc_list:
        print("❌ Failed to extract VC list. Exiting.")
        return
    
    # Test 2: Crawl a few VCs
    test_vcs = vc_list[:3]  # Test first 3 VCs
    
    for vc in test_vcs:
        await test_single_vc_crawl(vc['url'], vc['name'])
        await asyncio.sleep(1)  # Be nice to the servers
    
    print("\n✅ Test suite completed!")
    print(f"📊 Summary: {len(vc_list)} VCs discovered, {len(test_vcs)} tested")


if __name__ == "__main__":
    try:
        asyncio.run(main())
    except KeyboardInterrupt:
        print("\n🛑 Test interrupted by user")
    except Exception as e:
        print(f"\n❌ Test failed: {str(e)}")
        sys.exit(1)