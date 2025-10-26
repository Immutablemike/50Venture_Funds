#!/usr/bin/env python3
"""
Quick test script to verify the VC crawler functionality.
Fixed version with proper selectors and error handling.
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
            print("  📡 Navigating to site...")
            await page.goto("https://50vcs.super.site/", timeout=30000)
            
            # Wait for the page to load completely
            await page.wait_for_load_state('networkidle')
            
            # Try multiple selectors
            print("  🔍 Looking for VC links...")
            
            # First try the specific selector
            try:
                await page.wait_for_selector('article ul li a', timeout=5000)
                selector = 'article ul li a'
            except:
                # Fallback to more general selector
                await page.wait_for_selector('a[href*="http"]', timeout=5000)
                selector = 'a[href*="http"]:not([href*="super.so"])'
            
            # Extract all VC links
            vc_links = await page.evaluate(f"""
                () => {{
                    const links = Array.from(
                        document.querySelectorAll('{selector}')
                    );
                    return links
                        .map(link => ({{
                            name: link.textContent.trim(),
                            url: link.href
                        }}))
                        .filter(item => item.name && item.url && 
                               !item.url.includes('super.so') &&
                               item.name.length > 1);
                }}
            """)
            
            await browser.close()
            
            print(f"✅ Successfully extracted {len(vc_links)} VC firms:")
            for i, vc in enumerate(vc_links[:10], 1):
                print(f"  {i}. {vc['name']} - {vc['url']}")
            
            if len(vc_links) > 10:
                print(f"  ... and {len(vc_links) - 10} more")
            
            return vc_links
            
    except Exception as e:
        print(f"❌ Error extracting VC list: {str(e)}")
        import traceback
        traceback.print_exc()
        return []


async def test_single_vc_crawl(vc_url: str, vc_name: str):
    """Test crawling a single VC website."""
    try:
        from playwright.async_api import async_playwright
        
        print(f"\n🌐 Testing crawl of {vc_name}")
        print(f"  📡 URL: {vc_url}")
        
        async with async_playwright() as p:
            browser = await p.chromium.launch(headless=True)
            page = await browser.new_page()
            
            # Set user agent to avoid blocking
            await page.set_extra_http_headers({
                'User-Agent': 'Mozilla/5.0 (compatible; VCCrawler/1.0; +info@example.com)'
            })
            
            # Navigate to VC website
            await page.goto(vc_url, timeout=30000)
            await page.wait_for_load_state('networkidle', timeout=10000)
            
            # Extract basic content
            content = await page.evaluate("""
                () => {
                    const emailRegex = /[a-zA-Z0-9._%+-]+@[a-zA-Z0-9.-]+\\.[a-zA-Z]{2,}/g;
                    const text = document.body.innerText || '';
                    const emails = text.match(emailRegex) || [];
                    
                    return {
                        title: document.title,
                        textLength: text.length,
                        linkCount: document.querySelectorAll('a').length,
                        emailCount: emails.length,
                        emails: emails.slice(0, 3), // First 3 emails found
                        hasContactPage: text.toLowerCase().includes('contact'),
                        hasInvestmentInfo: text.toLowerCase().includes('invest'),
                        hasApplicationInfo: text.toLowerCase().includes('apply') || text.toLowerCase().includes('pitch')
                    };
                }
            """)
            
            await browser.close()
            
            print(f"✅ Successfully crawled {vc_name}:")
            print(f"  📄 Title: {content['title'][:60]}...")
            print(f"  📊 Text length: {content['textLength']:,} characters")
            print(f"  🔗 Links found: {content['linkCount']}")
            print(f"  📧 Emails detected: {content['emailCount']}")
            if content['emails']:
                print(f"  📬 Sample emails: {', '.join(content['emails'])}")
            print(f"  🔍 Has contact page: {'✅' if content['hasContactPage'] else '❌'}")
            print(f"  💰 Has investment info: {'✅' if content['hasInvestmentInfo'] else '❌'}")
            print(f"  📝 Has application info: {'✅' if content['hasApplicationInfo'] else '❌'}")
            
            return content
            
    except Exception as e:
        print(f"❌ Error crawling {vc_name}: {str(e)}")
        return None


async def main():
    """Main test function."""
    print("🚀 VC Crawler Test Suite - Enhanced Version")
    print("=" * 60)
    
    # Test 1: Extract VC list
    vc_list = await test_vc_list_extraction()
    
    if not vc_list:
        print("❌ Failed to extract VC list. Exiting.")
        return
    
    print(f"\n📋 Found {len(vc_list)} VC firms total")
    
    # Test 2: Crawl a few VCs (pick some reliable ones)
    test_vcs = []
    
    # Pick some well-known VCs that should be accessible
    reliable_names = ['500', 'Hustle Fund', 'Boost VC', 'Backed VC']
    for vc in vc_list:
        if any(name.lower() in vc['name'].lower() for name in reliable_names):
            test_vcs.append(vc)
        if len(test_vcs) >= 3:
            break
    
    # If we didn't find the reliable ones, just use the first 3
    if len(test_vcs) < 3:
        test_vcs = vc_list[:3]
    
    print(f"\n🧪 Testing {len(test_vcs)} VC websites...")
    
    for i, vc in enumerate(test_vcs, 1):
        print(f"\n--- Test {i}/{len(test_vcs)} ---")
        await test_single_vc_crawl(vc['url'], vc['name'])
        if i < len(test_vcs):
            print("  ⏱️  Waiting 2 seconds to be respectful...")
            await asyncio.sleep(2)
    
    print("\n✅ Test suite completed!")
    print(f"📊 Summary: {len(vc_list)} VCs discovered, {len(test_vcs)} tested")
    print("\n🚀 Ready to run the full crawler!")
    print("   Next: poetry run uvicorn src.vc_crawler.main:app --reload")


if __name__ == "__main__":
    try:
        asyncio.run(main())
    except KeyboardInterrupt:
        print("\n🛑 Test interrupted by user")
    except Exception as e:
        print(f"\n❌ Test failed: {str(e)}")
        import traceback
        traceback.print_exc()
        sys.exit(1)