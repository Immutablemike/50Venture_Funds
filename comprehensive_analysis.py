#!/usr/bin/env python3
"""
Comprehensive VC Analysis - Using actual page structure
"""

import asyncio
import json
import re
from datetime import datetime
from playwright.async_api import async_playwright

class VCComprehensiveAnalyzer:
    def __init__(self):
        self.browser = None
        self.context = None
        self.page = None
        
    async def setup(self):
        """Initialize browser"""
        self.playwright = await async_playwright().start()
        self.browser = await self.playwright.chromium.launch(headless=False)
        self.context = await self.browser.new_context(
            viewport={'width': 1920, 'height': 1080}
        )
        self.page = await self.context.new_page()
        
    async def cleanup(self):
        """Clean shutdown"""
        if self.browser:
            await self.browser.close()
        if hasattr(self, 'playwright'):
            await self.playwright.stop()
            
    async def get_first_vc(self):
        """Get the first VC from the list using the actual structure"""
        print("🔍 Extracting first VC from 50vcs.super.site...")
        
        try:
            await self.page.goto('https://50vcs.super.site/', wait_until='networkidle')
            await self.page.wait_for_timeout(3000)
            
            # Get all external links (these are the VC websites)
            external_links = await self.page.query_selector_all('a[href*="http"]:not([href*="super.site"])')
            
            if external_links:
                first_link = external_links[0]
                name = await first_link.inner_text()
                website = await first_link.get_attribute('href')
                
                vc_data = {
                    'name': name.strip(),
                    'website': website,
                    'description': f"VC firm from 50vcs.super.site list"
                }
                
                print(f"✅ First VC Found:")
                print(f"   Name: {vc_data['name']}")
                print(f"   Website: {vc_data['website']}")
                
                return vc_data
            else:
                print("❌ No external links found")
                return None
                
        except Exception as e:
            print(f"❌ Error: {e}")
            return None
            
    async def comprehensive_analysis(self, vc_data):
        """Deep analysis of the VC website"""
        print(f"\n🎯 COMPREHENSIVE ANALYSIS: {vc_data['name']}")
        print("=" * 60)
        
        analysis = {
            'vc_name': vc_data['name'],
            'website': vc_data['website'],
            'timestamp': datetime.now().isoformat(),
            'investment_focus': {},
            'contact_info': {},
            'submission_analysis': {},
            'problems_encountered': [],
            'contingencies_applied': []
        }
        
        try:
            print(f"🌐 Navigating to: {vc_data['website']}")
            
            # Enhanced navigation with multiple retry strategies
            success = await self.navigate_with_contingencies(vc_data['website'], analysis)
            if not success:
                return analysis
                
            # 1. Investment Focus Analysis
            print("\n📊 Analyzing Investment Focus...")
            analysis['investment_focus'] = await self.analyze_investment_focus()
            
            # 2. Contact Information Extraction
            print("\n📧 Extracting Contact Information...")
            analysis['contact_info'] = await self.extract_contact_info()
            
            # 3. Submission Form Deep Analysis
            print("\n📝 Deep Submission Form Analysis...")
            analysis['submission_analysis'] = await self.analyze_submission_forms_comprehensive()
            
            # 4. Contingency Testing - Try different pages
            print("\n🔄 Testing Alternative Pages...")
            await self.test_alternative_pages(analysis)
            
            return analysis
            
        except Exception as e:
            analysis['problems_encountered'].append(f"Critical error: {str(e)}")
            print(f"❌ Critical error: {e}")
            return analysis
            
    async def navigate_with_contingencies(self, url, analysis):
        """Navigate with multiple fallback strategies"""
        contingencies = [
            {"timeout": 30000, "wait": "networkidle"},
            {"timeout": 20000, "wait": "domcontentloaded"},
            {"timeout": 15000, "wait": "load"},
            {"timeout": 10000, "wait": None}
        ]
        
        for i, strategy in enumerate(contingencies):
            try:
                print(f"   Attempt {i+1}: timeout={strategy['timeout']}, wait={strategy['wait']}")
                
                if strategy['wait']:
                    await self.page.goto(url, wait_until=strategy['wait'], timeout=strategy['timeout'])
                else:
                    await self.page.goto(url, timeout=strategy['timeout'])
                    
                await self.page.wait_for_timeout(2000)
                
                # Verify page loaded
                title = await self.page.title()
                if title and len(title) > 0:
                    print(f"   ✅ Success with strategy {i+1}")
                    analysis['contingencies_applied'].append(f"Navigation strategy {i+1} successful")
                    return True
                    
            except Exception as e:
                print(f"   ❌ Strategy {i+1} failed: {e}")
                analysis['problems_encountered'].append(f"Navigation attempt {i+1}: {str(e)}")
                continue
                
        print("   ❌ All navigation strategies failed")
        return False
        
    async def analyze_investment_focus(self):
        """Extract investment focus with keyword analysis"""
        focus_data = {
            'sectors': [],
            'stages': [],
            'geographies': [],
            'investment_amounts': [],
            'key_criteria': []
        }
        
        try:
            # Get all page text
            page_text = await self.page.inner_text('body')
            text_lower = page_text.lower()
            
            # Sector keywords (expanded list)
            sectors = {
                'fintech': ['fintech', 'financial technology', 'payments', 'banking', 'lending'],
                'healthtech': ['healthtech', 'healthcare', 'medical', 'biotech', 'digital health'],
                'saas': ['saas', 'software as a service', 'enterprise software', 'b2b software'],
                'consumer': ['consumer', 'b2c', 'marketplace', 'e-commerce', 'retail'],
                'ai': ['artificial intelligence', 'ai', 'machine learning', 'ml', 'deep learning'],
                'mobility': ['mobility', 'transportation', 'automotive', 'logistics'],
                'edtech': ['edtech', 'education', 'learning', 'training'],
                'climate': ['climate', 'sustainability', 'green tech', 'clean energy'],
                'crypto': ['crypto', 'blockchain', 'web3', 'defi', 'bitcoin']
            }
            
            for sector, keywords in sectors.items():
                for keyword in keywords:
                    if keyword in text_lower:
                        focus_data['sectors'].append(sector)
                        break
                        
            # Investment stages
            stages = ['pre-seed', 'seed', 'series a', 'series b', 'growth', 'late stage']
            for stage in stages:
                if stage in text_lower:
                    focus_data['stages'].append(stage)
                    
            # Geographic focus
            geos = ['us', 'usa', 'europe', 'global', 'uk', 'silicon valley', 'san francisco', 'new york']
            for geo in geos:
                if geo in text_lower:
                    focus_data['geographies'].append(geo)
                    
            # Investment amounts
            amount_patterns = [
                r'\$[\d,]+[kmb]',
                r'[\d,]+\s*million',
                r'[\d,]+\s*billion'
            ]
            
            for pattern in amount_patterns:
                matches = re.findall(pattern, text_lower)
                focus_data['investment_amounts'].extend(matches[:5])  # Limit to 5
                
            print(f"   Sectors: {focus_data['sectors']}")
            print(f"   Stages: {focus_data['stages']}")
            print(f"   Geographies: {focus_data['geographies']}")
            
        except Exception as e:
            print(f"   ❌ Error analyzing focus: {e}")
            
        return focus_data
        
    async def extract_contact_info(self):
        """Extract contact information with pattern matching"""
        contact_data = {
            'emails': [],
            'phone_numbers': [],
            'social_links': {},
            'contact_pages': [],
            'team_emails': []
        }
        
        try:
            page_text = await self.page.inner_text('body')
            
            # Email extraction
            email_pattern = r'\b[A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+\.[A-Z|a-z]{2,}\b'
            emails = re.findall(email_pattern, page_text)
            contact_data['emails'] = list(set(emails))
            
            # Phone extraction
            phone_patterns = [
                r'\+?1?[-.\s]?\(?[0-9]{3}\)?[-.\s]?[0-9]{3}[-.\s]?[0-9]{4}',
                r'\+?[0-9]{1,3}[-.\s]?[0-9]{3,4}[-.\s]?[0-9]{3,4}'
            ]
            
            for pattern in phone_patterns:
                phones = re.findall(pattern, page_text)
                contact_data['phone_numbers'].extend(phones)
                
            # Social media links
            social_platforms = ['linkedin', 'twitter', 'facebook', 'instagram']
            all_links = await self.page.query_selector_all('a[href]')
            
            for link in all_links:
                href = await link.get_attribute('href')
                if href:
                    for platform in social_platforms:
                        if platform in href.lower():
                            contact_data['social_links'][platform] = href
                            
            # Contact page links
            contact_keywords = ['contact', 'team', 'about', 'partners']
            for keyword in contact_keywords:
                links = await self.page.query_selector_all(f'a:has-text("{keyword}")')
                for link in links:
                    href = await link.get_attribute('href')
                    text = await link.inner_text()
                    if href:
                        contact_data['contact_pages'].append({
                            'url': href,
                            'text': text,
                            'keyword': keyword
                        })
                        
            print(f"   Emails: {len(contact_data['emails'])}")
            print(f"   Contact pages: {len(contact_data['contact_pages'])}")
            print(f"   Social links: {list(contact_data['social_links'].keys())}")
            
        except Exception as e:
            print(f"   ❌ Error extracting contact info: {e}")
            
        return contact_data
        
    async def analyze_submission_forms_comprehensive(self):
        """Comprehensive form analysis with detailed field reporting"""
        submission_data = {
            'forms_on_main_page': [],
            'contact_page_forms': [],
            'submission_emails': [],
            'application_processes': [],
            'form_field_details': []
        }
        
        try:
            # Analyze forms on current page
            forms = await self.page.query_selector_all('form')
            
            for i, form in enumerate(forms):
                form_analysis = await self.analyze_form_fields(form, f"main_page_form_{i}")
                if form_analysis:
                    submission_data['forms_on_main_page'].append(form_analysis)
                    
            # Navigate to contact pages and analyze
            contact_pages = await self.page.query_selector_all('a:has-text("contact"), a:has-text("Contact"), a:has-text("team"), a:has-text("apply")')
            
            for i, contact_link in enumerate(contact_pages[:3]):  # Limit to 3 pages
                try:
                    href = await contact_link.get_attribute('href')
                    text = await contact_link.inner_text()
                    
                    if href:
                        print(f"   📋 Analyzing: {text}")
                        contact_analysis = await self.analyze_contact_page(href, text)
                        if contact_analysis:
                            submission_data['contact_page_forms'].append(contact_analysis)
                            
                except Exception as e:
                    print(f"   ❌ Error with contact page {i}: {e}")
                    
            print(f"   Forms on main page: {len(submission_data['forms_on_main_page'])}")
            print(f"   Contact page forms: {len(submission_data['contact_page_forms'])}")
            
        except Exception as e:
            print(f"   ❌ Error analyzing forms: {e}")
            
        return submission_data
        
    async def analyze_form_fields(self, form, form_id):
        """Detailed analysis of form fields"""
        try:
            form_data = {
                'form_id': form_id,
                'action': await form.get_attribute('action'),
                'method': await form.get_attribute('method') or 'GET',
                'fields': [],
                'submit_buttons': []
            }
            
            # Analyze input fields
            inputs = await form.query_selector_all('input, textarea, select')
            
            for input_elem in inputs:
                field_info = {
                    'type': await input_elem.get_attribute('type') or 'text',
                    'name': await input_elem.get_attribute('name'),
                    'id': await input_elem.get_attribute('id'),
                    'placeholder': await input_elem.get_attribute('placeholder'),
                    'required': await input_elem.get_attribute('required') is not None,
                    'value': await input_elem.get_attribute('value')
                }
                
                # Find associated label
                if field_info['id']:
                    label = await form.query_selector(f'label[for="{field_info["id"]}"]')
                    if label:
                        field_info['label'] = await label.inner_text()
                        
                form_data['fields'].append(field_info)
                
            # Find submit buttons
            submit_buttons = await form.query_selector_all('input[type="submit"], button[type="submit"], button:not([type])')
            for button in submit_buttons:
                button_text = await button.inner_text()
                form_data['submit_buttons'].append(button_text)
                
            if form_data['fields']:  # Only return if we found fields
                return form_data
                
        except Exception as e:
            print(f"   ❌ Error analyzing form {form_id}: {e}")
            
        return None
        
    async def analyze_contact_page(self, href, page_name):
        """Navigate to contact page and analyze forms"""
        original_url = self.page.url
        
        try:
            # Handle relative URLs
            if href.startswith('/'):
                base_url = '/'.join(original_url.split('/')[:3])
                full_url = base_url + href
            else:
                full_url = href
                
            await self.page.goto(full_url, timeout=15000)
            await self.page.wait_for_timeout(2000)
            
            page_analysis = {
                'page_name': page_name,
                'url': full_url,
                'forms': [],
                'emails_found': [],
                'submission_instructions': []
            }
            
            # Analyze forms on this page
            forms = await self.page.query_selector_all('form')
            for i, form in enumerate(forms):
                form_analysis = await self.analyze_form_fields(form, f"{page_name}_form_{i}")
                if form_analysis:
                    page_analysis['forms'].append(form_analysis)
                    
            # Look for submission instructions
            page_text = await self.page.inner_text('body')
            
            # Extract emails from this page
            email_pattern = r'\b[A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+\.[A-Z|a-z]{2,}\b'
            emails = re.findall(email_pattern, page_text)
            page_analysis['emails_found'] = list(set(emails))
            
            # Look for submission instructions
            instruction_keywords = ['submit', 'send', 'email', 'pitch', 'deck', 'proposal']
            for keyword in instruction_keywords:
                if keyword in page_text.lower():
                    # Get context around the keyword
                    pattern = r'.{0,100}' + keyword + r'.{0,100}'
                    matches = re.findall(pattern, page_text.lower(), re.IGNORECASE)
                    page_analysis['submission_instructions'].extend(matches[:3])
                    
            return page_analysis
            
        except Exception as e:
            print(f"   ❌ Error analyzing contact page: {e}")
            return None
        finally:
            # Return to original page
            try:
                await self.page.goto(original_url, timeout=10000)
            except:
                pass
                
    async def test_alternative_pages(self, analysis):
        """Test common alternative pages for more information"""
        alternative_paths = ['/team', '/about', '/portfolio', '/contact', '/apply']
        
        for path in alternative_paths:
            try:
                current_url = self.page.url
                test_url = current_url.rstrip('/') + path
                
                print(f"   Testing: {test_url}")
                
                response = await self.page.goto(test_url, timeout=10000)
                if response and response.ok:
                    print(f"   ✅ Found: {path}")
                    
                    # Quick analysis of this page
                    page_text = await self.page.inner_text('body')
                    emails = re.findall(r'\b[A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+\.[A-Z|a-z]{2,}\b', page_text)
                    
                    if emails:
                        if 'alternative_pages' not in analysis:
                            analysis['alternative_pages'] = {}
                        analysis['alternative_pages'][path] = {
                            'emails': list(set(emails))
                        }
                        
            except Exception as e:
                print(f"   ❌ {path} not accessible: {e}")
                
async def main():
    """Main execution"""
    analyzer = VCComprehensiveAnalyzer()
    
    try:
        await analyzer.setup()
        
        # Get first VC
        first_vc = await analyzer.get_first_vc()
        if not first_vc:
            print("❌ Could not get first VC")
            return
            
        # Comprehensive analysis
        analysis_result = await analyzer.comprehensive_analysis(first_vc)
        
        # Save results
        timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
        filename = f"comprehensive_vc_analysis_{timestamp}.json"
        
        with open(filename, 'w', encoding='utf-8') as f:
            json.dump(analysis_result, f, indent=2, default=str)
            
        print(f"\n📊 COMPREHENSIVE ANALYSIS COMPLETE!")
        print(f"📁 Results saved to: {filename}")
        
        # Print detailed summary
        await print_analysis_summary(analysis_result)
        
    except Exception as e:
        print(f"❌ Critical error: {e}")
        
    finally:
        await analyzer.cleanup()

async def print_analysis_summary(analysis):
    """Print detailed analysis summary"""
    print(f"\n🎯 ANALYSIS SUMMARY")
    print("=" * 50)
    print(f"VC: {analysis['vc_name']}")
    print(f"Website: {analysis['website']}")
    print(f"Timestamp: {analysis['timestamp']}")
    
    # Problems and solutions
    if analysis.get('problems_encountered'):
        print(f"\n⚠️  PROBLEMS ENCOUNTERED:")
        for problem in analysis['problems_encountered']:
            print(f"   • {problem}")
            
    if analysis.get('contingencies_applied'):
        print(f"\n✅ CONTINGENCIES APPLIED:")
        for contingency in analysis['contingencies_applied']:
            print(f"   • {contingency}")
    
    # Investment focus
    focus = analysis.get('investment_focus', {})
    if focus:
        print(f"\n📊 INVESTMENT FOCUS:")
        if focus.get('sectors'):
            print(f"   Sectors: {', '.join(focus['sectors'])}")
        if focus.get('stages'):
            print(f"   Stages: {', '.join(focus['stages'])}")
        if focus.get('geographies'):
            print(f"   Geographies: {', '.join(focus['geographies'])}")
    
    # Contact info
    contact = analysis.get('contact_info', {})
    if contact:
        print(f"\n📧 CONTACT INFORMATION:")
        if contact.get('emails'):
            print(f"   Emails: {contact['emails']}")
        if contact.get('social_links'):
            print(f"   Social: {list(contact['social_links'].keys())}")
            
    # Forms analysis
    submission = analysis.get('submission_analysis', {})
    if submission:
        print(f"\n📝 SUBMISSION FORMS ANALYSIS:")
        
        main_forms = submission.get('forms_on_main_page', [])
        contact_forms = submission.get('contact_page_forms', [])
        
        print(f"   Main page forms: {len(main_forms)}")
        print(f"   Contact page forms: {len(contact_forms)}")
        
        # Detailed form field analysis
        all_forms = main_forms + [form for page in contact_forms for form in page.get('forms', [])]
        
        if all_forms:
            print(f"\n📋 DETAILED FORM FIELD ANALYSIS:")
            for i, form in enumerate(all_forms):
                print(f"\n   Form {i+1}: {form.get('form_id', 'Unknown')}")
                print(f"   Action: {form.get('action', 'Not specified')}")
                print(f"   Method: {form.get('method', 'GET')}")
                print(f"   Fields ({len(form.get('fields', []))}):")
                
                for field in form.get('fields', []):
                    required = "*" if field.get('required') else " "
                    field_name = field.get('label') or field.get('name') or field.get('placeholder') or 'Unnamed'
                    field_type = field.get('type', 'text')
                    print(f"     {required} {field_name} ({field_type})")
                    
                if form.get('submit_buttons'):
                    print(f"   Submit buttons: {', '.join(form['submit_buttons'])}")

if __name__ == "__main__":
    asyncio.run(main())