#!/usr/bin/env python3
"""
Comprehensive VC Crawler Test - Deep Analysis of First VC
Tests complete data extraction pipeline with enhanced form analysis
"""

import asyncio
import json
import re
from datetime import datetime
from playwright.async_api import async_playwright, TimeoutError as PlaywrightTimeoutError
from typing import Dict, List, Optional, Any

class ComprehensiveVCAnalyzer:
    """Enhanced VC analyzer with deep form analysis and contingency handling"""
    
    def __init__(self):
        self.browser = None
        self.context = None
        self.page = None
        
    async def setup(self):
        """Initialize browser with enhanced capabilities"""
        self.playwright = await async_playwright().start()
        self.browser = await self.playwright.chromium.launch(
            headless=False,  # Show browser for debugging
            args=['--no-sandbox', '--disable-dev-shm-usage']
        )
        self.context = await self.browser.new_context(
            viewport={'width': 1920, 'height': 1080},
            user_agent='Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) AppleWebKit/537.36'
        )
        self.page = await self.context.new_page()
        
    async def cleanup(self):
        """Clean shutdown"""
        if self.browser:
            await self.browser.close()
        if hasattr(self, 'playwright'):
            await self.playwright.stop()
            
    async def get_first_vc_from_list(self) -> Optional[Dict]:
        """Get the first VC from the main list"""
        print("🔍 Extracting first VC from main list...")
        
        try:
            await self.page.goto('https://50vcs.super.site/', wait_until='networkidle')
            await self.page.wait_for_timeout(3000)
            
            # Multiple selector strategies for VC cards
            selectors = [
                '.w-dyn-item',
                '[data-w-dyn="list"] > div',
                '.collection-item',
                '.vc-card',
                'div[class*="dyn"]'
            ]
            
            vc_element = None
            for selector in selectors:
                try:
                    vc_element = await self.page.wait_for_selector(selector, timeout=5000)
                    if vc_element:
                        print(f"✅ Found VC element with selector: {selector}")
                        break
                except:
                    continue
                    
            if not vc_element:
                print("❌ Could not find any VC elements")
                return None
                
            # Extract data with multiple strategies
            name = await self.extract_text_with_fallbacks(vc_element, [
                'h3', 'h2', 'h4', '.name', '[class*="name"]', 'strong'
            ])
            
            website = await self.extract_link_with_fallbacks(vc_element, [
                'a[href*="http"]', 'a', '[href]'
            ])
            
            description = await self.extract_text_with_fallbacks(vc_element, [
                'p', '.description', '[class*="desc"]', 'div:not(h1):not(h2):not(h3)'
            ])
            
            vc_data = {
                'name': name or 'Unknown VC',
                'website': website,
                'description': description or 'No description found'
            }
            
            print(f"📋 First VC Found:")
            print(f"   Name: {vc_data['name']}")
            print(f"   Website: {vc_data['website']}")
            print(f"   Description: {vc_data['description'][:100]}...")
            
            return vc_data
            
        except Exception as e:
            print(f"❌ Error extracting first VC: {e}")
            return None
            
    async def extract_text_with_fallbacks(self, element, selectors: List[str]) -> Optional[str]:
        """Extract text using multiple selector fallbacks"""
        for selector in selectors:
            try:
                sub_element = await element.query_selector(selector)
                if sub_element:
                    text = await sub_element.inner_text()
                    if text and text.strip():
                        return text.strip()
            except:
                continue
        return None
        
    async def extract_link_with_fallbacks(self, element, selectors: List[str]) -> Optional[str]:
        """Extract link using multiple selector fallbacks"""
        for selector in selectors:
            try:
                sub_element = await element.query_selector(selector)
                if sub_element:
                    href = await sub_element.get_attribute('href')
                    if href and ('http' in href):
                        return href
            except:
                continue
        return None
        
    async def comprehensive_vc_analysis(self, vc_data: Dict) -> Dict[str, Any]:
        """Perform comprehensive analysis of a VC website"""
        print(f"\n🎯 COMPREHENSIVE ANALYSIS: {vc_data['name']}")
        print("=" * 60)
        
        if not vc_data.get('website'):
            print("❌ No website URL available")
            return {'error': 'No website URL'}
            
        analysis_result = {
            'vc_name': vc_data['name'],
            'website': vc_data['website'],
            'timestamp': datetime.now().isoformat(),
            'analysis': {}
        }
        
        try:
            print(f"🌐 Navigating to: {vc_data['website']}")
            await self.page.goto(vc_data['website'], wait_until='networkidle', timeout=30000)
            await self.page.wait_for_timeout(3000)
            
            # 1. Extract Investment Focus
            investment_focus = await self.extract_investment_focus()
            analysis_result['analysis']['investment_focus'] = investment_focus
            
            # 2. Extract Contact Information
            contact_info = await self.extract_contact_information()
            analysis_result['analysis']['contact_info'] = contact_info
            
            # 3. Find and Analyze Submission Forms
            forms_analysis = await self.analyze_submission_forms()
            analysis_result['analysis']['forms'] = forms_analysis
            
            # 4. Extract Additional Metadata
            metadata = await self.extract_metadata()
            analysis_result['analysis']['metadata'] = metadata
            
            print(f"\n✅ Analysis complete for {vc_data['name']}")
            return analysis_result
            
        except Exception as e:
            print(f"❌ Error during analysis: {e}")
            analysis_result['error'] = str(e)
            return analysis_result
            
    async def extract_investment_focus(self) -> Dict[str, Any]:
        """Extract what the VC invests in with multiple strategies"""
        print("📊 Extracting investment focus...")
        
        focus_data = {
            'sectors': [],
            'stages': [],
            'geographies': [],
            'investment_size': [],
            'criteria': []
        }
        
        # Keywords to look for
        sector_keywords = [
            'fintech', 'healthtech', 'edtech', 'enterprise', 'saas', 'b2b', 'b2c',
            'marketplace', 'ai', 'machine learning', 'blockchain', 'crypto',
            'mobility', 'transportation', 'energy', 'climate', 'sustainability'
        ]
        
        stage_keywords = [
            'seed', 'series a', 'series b', 'pre-seed', 'early stage', 'growth',
            'late stage', 'venture', 'growth equity'
        ]
        
        geo_keywords = [
            'us', 'usa', 'europe', 'uk', 'global', 'north america', 'asia',
            'silicon valley', 'san francisco', 'new york', 'london'
        ]
        
        try:
            # Get all text from the page
            page_text = await self.page.inner_text('body')
            page_text_lower = page_text.lower()
            
            # Extract sectors
            for keyword in sector_keywords:
                if keyword in page_text_lower:
                    focus_data['sectors'].append(keyword)
                    
            # Extract stages
            for keyword in stage_keywords:
                if keyword in page_text_lower:
                    focus_data['stages'].append(keyword)
                    
            # Extract geographies
            for keyword in geo_keywords:
                if keyword in page_text_lower:
                    focus_data['geographies'].append(keyword)
                    
            # Look for investment amounts
            amount_patterns = [
                r'\$[\d,]+[kmb]?',
                r'[\d,]+\s*million',
                r'[\d,]+\s*billion',
                r'[\d,]+\s*thousand'
            ]
            
            for pattern in amount_patterns:
                matches = re.findall(pattern, page_text_lower)
                focus_data['investment_size'].extend(matches)
                
            # Look for specific investment criteria sections
            criteria_selectors = [
                'h2:has-text("Investment")',
                'h3:has-text("Focus")',
                'h2:has-text("Portfolio")',
                'h3:has-text("Criteria")'
            ]
            
            for selector in criteria_selectors:
                try:
                    elements = await self.page.query_selector_all(selector)
                    for element in elements:
                        parent = await element.query_selector('..')
                        if parent:
                            criteria_text = await parent.inner_text()
                            focus_data['criteria'].append(criteria_text[:200])
                except:
                    continue
                    
            print(f"   Sectors: {focus_data['sectors']}")
            print(f"   Stages: {focus_data['stages']}")
            print(f"   Geographies: {focus_data['geographies']}")
            
        except Exception as e:
            print(f"   ❌ Error extracting focus: {e}")
            
        return focus_data
        
    async def extract_contact_information(self) -> Dict[str, Any]:
        """Extract contact information with multiple strategies"""
        print("📧 Extracting contact information...")
        
        contact_data = {
            'emails': [],
            'phone_numbers': [],
            'addresses': [],
            'social_links': {},
            'contact_forms': []
        }
        
        try:
            # Get page text for pattern matching
            page_text = await self.page.inner_text('body')
            
            # Extract emails
            email_pattern = r'\b[A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+\.[A-Z|a-z]{2,}\b'
            emails = re.findall(email_pattern, page_text)
            contact_data['emails'] = list(set(emails))
            
            # Extract phone numbers
            phone_patterns = [
                r'\+?1?[-.\s]?\(?[0-9]{3}\)?[-.\s]?[0-9]{3}[-.\s]?[0-9]{4}',
                r'\+?[0-9]{1,3}[-.\s]?[0-9]{3,4}[-.\s]?[0-9]{3,4}[-.\s]?[0-9]{3,4}'
            ]
            
            for pattern in phone_patterns:
                phones = re.findall(pattern, page_text)
                contact_data['phone_numbers'].extend(phones)
                
            # Look for social media links
            social_platforms = ['linkedin', 'twitter', 'facebook', 'instagram']
            links = await self.page.query_selector_all('a[href]')
            
            for link in links:
                href = await link.get_attribute('href')
                if href:
                    for platform in social_platforms:
                        if platform in href.lower():
                            contact_data['social_links'][platform] = href
                            
            # Look for contact page links
            contact_links = await self.page.query_selector_all('a[href*="contact"], a[href*="Contact"]')
            for link in contact_links:
                href = await link.get_attribute('href')
                text = await link.inner_text()
                if href:
                    contact_data['contact_forms'].append({'url': href, 'text': text})
                    
            print(f"   Emails: {contact_data['emails']}")
            print(f"   Social: {list(contact_data['social_links'].keys())}")
            print(f"   Contact Forms: {len(contact_data['contact_forms'])}")
            
        except Exception as e:
            print(f"   ❌ Error extracting contact info: {e}")
            
        return contact_data
        
    async def analyze_submission_forms(self) -> Dict[str, Any]:
        """Deep analysis of submission forms with field details"""
        print("📝 Analyzing submission forms...")
        
        forms_data = {
            'forms_found': [],
            'submission_emails': [],
            'application_links': [],
            'form_fields_analysis': []
        }
        
        try:
            # Look for forms on current page
            forms = await self.page.query_selector_all('form')
            
            for i, form in enumerate(forms):
                form_analysis = await self.analyze_single_form(form, f"form_{i}")
                if form_analysis:
                    forms_data['forms_found'].append(form_analysis)
                    
            # Look for submission/application keywords
            submission_keywords = [
                'submit', 'application', 'apply', 'pitch', 'deck',
                'proposal', 'investment', 'funding', 'contact'
            ]
            
            for keyword in submission_keywords:
                # Find links containing keywords
                links = await self.page.query_selector_all(f'a:has-text("{keyword}")')
                for link in links:
                    href = await link.get_attribute('href')
                    text = await link.inner_text()
                    if href:
                        forms_data['application_links'].append({
                            'url': href,
                            'text': text,
                            'keyword': keyword
                        })
                        
            # Navigate to contact/application pages if found
            contact_pages = []
            for app_link in forms_data['application_links'][:3]:  # Limit to first 3
                if 'http' in app_link['url'] or app_link['url'].startswith('/'):
                    contact_pages.append(app_link)
                    
            for contact_page in contact_pages:
                try:
                    print(f"🔍 Analyzing contact page: {contact_page['text']}")
                    await self.analyze_external_contact_page(contact_page, forms_data)
                except Exception as e:
                    print(f"   ❌ Error analyzing {contact_page['text']}: {e}")
                    
            print(f"   Forms found: {len(forms_data['forms_found'])}")
            print(f"   Application links: {len(forms_data['application_links'])}")
            
        except Exception as e:
            print(f"   ❌ Error analyzing forms: {e}")
            
        return forms_data
        
    async def analyze_single_form(self, form, form_id: str) -> Optional[Dict]:
        """Analyze a single form's fields and requirements"""
        try:
            form_data = {
                'form_id': form_id,
                'action': await form.get_attribute('action'),
                'method': await form.get_attribute('method') or 'GET',
                'fields': []
            }
            
            # Get all input fields
            inputs = await form.query_selector_all('input, textarea, select')
            
            for input_elem in inputs:
                field_data = {
                    'type': await input_elem.get_attribute('type') or 'text',
                    'name': await input_elem.get_attribute('name'),
                    'placeholder': await input_elem.get_attribute('placeholder'),
                    'required': await input_elem.get_attribute('required') is not None,
                    'id': await input_elem.get_attribute('id')
                }
                
                # Get associated label
                if field_data['id']:
                    label = await form.query_selector(f'label[for="{field_data["id"]}"]')
                    if label:
                        field_data['label'] = await label.inner_text()
                        
                form_data['fields'].append(field_data)
                
            if form_data['fields']:  # Only return if we found fields
                return form_data
                
        except Exception as e:
            print(f"   ❌ Error analyzing form {form_id}: {e}")
            
        return None
        
    async def analyze_external_contact_page(self, contact_page: Dict, forms_data: Dict):
        """Navigate to external contact/application page and analyze"""
        original_url = self.page.url
        
        try:
            # Construct full URL if relative
            if contact_page['url'].startswith('/'):
                base_url = '/'.join(original_url.split('/')[:-1])
                full_url = base_url + contact_page['url']
            else:
                full_url = contact_page['url']
                
            await self.page.goto(full_url, wait_until='networkidle', timeout=15000)
            await self.page.wait_for_timeout(2000)
            
            # Analyze forms on this page
            forms = await self.page.query_selector_all('form')
            for i, form in enumerate(forms):
                form_analysis = await self.analyze_single_form(form, f"external_form_{i}")
                if form_analysis:
                    form_analysis['source_page'] = contact_page['text']
                    form_analysis['source_url'] = full_url
                    forms_data['forms_found'].append(form_analysis)
                    
            # Look for email addresses on contact page
            page_text = await self.page.inner_text('body')
            email_pattern = r'\b[A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+\.[A-Z|a-z]{2,}\b'
            emails = re.findall(email_pattern, page_text)
            forms_data['submission_emails'].extend(emails)
            
        except Exception as e:
            print(f"   ❌ Error on external page: {e}")
        finally:
            # Return to original page
            try:
                await self.page.goto(original_url, wait_until='networkidle', timeout=10000)
            except:
                pass
                
    async def extract_metadata(self) -> Dict[str, Any]:
        """Extract additional metadata from the website"""
        print("🔍 Extracting metadata...")
        
        metadata = {
            'title': '',
            'description': '',
            'keywords': '',
            'team_size': None,
            'founded': None,
            'location': ''
        }
        
        try:
            # Extract meta tags
            title = await self.page.title()
            metadata['title'] = title
            
            meta_desc = await self.page.query_selector('meta[name="description"]')
            if meta_desc:
                metadata['description'] = await meta_desc.get_attribute('content')
                
            meta_keywords = await self.page.query_selector('meta[name="keywords"]')
            if meta_keywords:
                metadata['keywords'] = await meta_keywords.get_attribute('content')
                
            # Look for team/about information
            page_text = await self.page.inner_text('body')
            
            # Look for founding year
            year_pattern = r'founded\s+in\s+(\d{4})|established\s+(\d{4})|since\s+(\d{4})'
            year_match = re.search(year_pattern, page_text.lower())
            if year_match:
                metadata['founded'] = year_match.group(1) or year_match.group(2) or year_match.group(3)
                
            print(f"   Title: {metadata['title']}")
            print(f"   Founded: {metadata['founded']}")
            
        except Exception as e:
            print(f"   ❌ Error extracting metadata: {e}")
            
        return metadata

async def main():
    """Main execution function"""
    analyzer = ComprehensiveVCAnalyzer()
    
    try:
        await analyzer.setup()
        
        # Step 1: Get first VC from list
        first_vc = await analyzer.get_first_vc_from_list()
        if not first_vc:
            print("❌ Could not extract first VC from list")
            return
            
        # Step 2: Comprehensive analysis
        analysis_result = await analyzer.comprehensive_vc_analysis(first_vc)
        
        # Step 3: Save results
        timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
        filename = f"comprehensive_analysis_{timestamp}.json"
        
        with open(filename, 'w') as f:
            json.dump(analysis_result, f, indent=2, default=str)
            
        print(f"\n📊 ANALYSIS COMPLETE!")
        print(f"Results saved to: {filename}")
        
        # Print summary
        if 'analysis' in analysis_result:
            analysis = analysis_result['analysis']
            print(f"\n📋 SUMMARY:")
            print(f"VC Name: {analysis_result['vc_name']}")
            print(f"Website: {analysis_result['website']}")
            
            if 'investment_focus' in analysis:
                focus = analysis['investment_focus']
                print(f"Sectors: {', '.join(focus['sectors'][:5])}")
                print(f"Stages: {', '.join(focus['stages'][:3])}")
                
            if 'contact_info' in analysis:
                contact = analysis['contact_info']
                print(f"Emails found: {len(contact['emails'])}")
                print(f"Contact forms: {len(contact['contact_forms'])}")
                
            if 'forms' in analysis:
                forms = analysis['forms']
                print(f"Forms analyzed: {len(forms['forms_found'])}")
                print(f"Application links: {len(forms['application_links'])}")
                
                # Detailed form analysis
                if forms['forms_found']:
                    print(f"\n📝 FORM FIELD ANALYSIS:")
                    for form in forms['forms_found'][:2]:  # Show first 2 forms
                        print(f"Form: {form.get('source_page', form['form_id'])}")
                        print(f"Fields: {len(form['fields'])}")
                        for field in form['fields']:
                            required = "* " if field['required'] else "  "
                            print(f"  {required}{field['type']}: {field.get('label', field.get('name', 'unnamed'))}")
        
    except Exception as e:
        print(f"❌ Critical error: {e}")
        
    finally:
        await analyzer.cleanup()

if __name__ == "__main__":
    asyncio.run(main())