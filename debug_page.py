#!/usr/bin/env python3
"""
Debug the VC list page structure
"""

import asyncio
from playwright.async_api import async_playwright

async def debug_page_structure():
    """Debug what's actually on the page"""
    playwright = await async_playwright().start()
    browser = await playwright.chromium.launch(headless=False)
    context = await browser.new_context()
    page = await context.new_page()
    
    try:
        print("🔍 Loading https://50vcs.super.site/...")
        await page.goto('https://50vcs.super.site/', wait_until='networkidle')
        await page.wait_for_timeout(5000)  # Wait for full load
        
        print("\n📄 Page title:", await page.title())
        print("📄 Page URL:", page.url)
        
        # Check all possible container elements
        containers = [
            '.w-dyn-list',
            '.w-dyn-items', 
            '[data-w-dyn="list"]',
            '.collection-list',
            '.collection-items',
            'div[class*="collection"]',
            'div[class*="dyn"]'
        ]
        
        print("\n🔍 Checking for container elements:")
        for container in containers:
            try:
                elements = await page.query_selector_all(container)
                if elements:
                    print(f"✅ Found {len(elements)} elements with: {container}")
                    # Get the first element and check its structure
                    if elements:
                        html = await elements[0].inner_html()
                        print(f"   First 200 chars: {html[:200]}")
                else:
                    print(f"❌ No elements found: {container}")
            except Exception as e:
                print(f"❌ Error with {container}: {e}")
                
        # Check all divs and their classes
        print("\n🔍 All divs with classes:")
        divs = await page.query_selector_all('div[class]')
        class_counts = {}
        for div in divs[:20]:  # Check first 20
            classes = await div.get_attribute('class')
            if classes:
                for cls in classes.split():
                    class_counts[cls] = class_counts.get(cls, 0) + 1
                    
        print("Top classes found:")
        for cls, count in sorted(class_counts.items(), key=lambda x: x[1], reverse=True)[:10]:
            print(f"   .{cls}: {count} elements")
            
        # Try to find any links that might be VC websites
        print("\n🔍 Looking for external links:")
        links = await page.query_selector_all('a[href*="http"]:not([href*="super.site"])')
        print(f"Found {len(links)} external links")
        
        for i, link in enumerate(links[:5]):  # Show first 5
            href = await link.get_attribute('href')
            text = await link.inner_text()
            print(f"   {i+1}. {text[:30]} -> {href}")
            
        # Check the page source structure
        print("\n🔍 Page structure analysis:")
        body_html = await page.inner_html('body')
        if 'w-dyn' in body_html:
            print("✅ Webflow dynamic content detected")
        if 'collection' in body_html.lower():
            print("✅ Collection structure detected")
            
        # Wait and see if content loads dynamically
        print("\n⏳ Waiting for dynamic content...")
        await page.wait_for_timeout(3000)
        
        # Try scrolling to trigger lazy loading
        await page.evaluate("window.scrollTo(0, document.body.scrollHeight)")
        await page.wait_for_timeout(2000)
        
        # Check again for VC elements
        print("\n🔍 Re-checking after scroll:")
        potential_selectors = [
            'div:has-text("VC")',
            'div:has-text("Venture")',
            'div:has-text("Capital")',
            'a[href*="vc"]',
            'a[href*="venture"]',
            'a[href*="capital"]'
        ]
        
        for selector in potential_selectors:
            try:
                elements = await page.query_selector_all(selector)
                if elements:
                    print(f"✅ Found {len(elements)} elements: {selector}")
                    if elements:
                        text = await elements[0].inner_text()
                        print(f"   First element text: {text[:50]}")
            except:
                continue
                
        # Save screenshot for manual inspection
        await page.screenshot(path='debug_page.png')
        print("\n📸 Screenshot saved as debug_page.png")
        
    except Exception as e:
        print(f"❌ Error: {e}")
        
    finally:
        await browser.close()
        await playwright.stop()

if __name__ == "__main__":
    asyncio.run(debug_page_structure())