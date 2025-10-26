#!/usr/bin/env python3
"""
Enhanced Contact & Submission Analysis - Focused on finding submission forms
"""

import asyncio
import json
import re
from datetime import datetime
from playwright.async_api import async_playwright

class SubmissionFormAnalyzer:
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
            
    async def analyze_backed_vc_submission_process(self):
        """Deep dive into Backed VC's submission process"""
        print("🎯 DEEP DIVE: Backed VC Submission Process")
        print("=" * 50)
        
        analysis = {
            'vc_name': 'Backed VC',
            'website': 'https://backed.vc',
            'timestamp': datetime.now().isoformat(),
            'pages_analyzed': [],
            'submission_processes': [],
            'contact_methods': [],
            'application_requirements': [],
            'form_details': []
        }
        
        # Pages to systematically check
        pages_to_check = [
            {'url': 'https://backed.vc', 'name': 'Home Page'},
            {'url': 'https://backed.vc/team', 'name': 'Team Page'},
            {'url': 'https://backed.vc/about', 'name': 'About Page'},
            {'url': 'https://backed.vc/contact', 'name': 'Contact Page'},
            {'url': 'https://backed.vc/apply', 'name': 'Apply Page'},
            {'url': 'https://backed.vc/portfolio', 'name': 'Portfolio Page'},
            {'url': 'https://backed.vc/founders', 'name': 'Founders Page'},
            {'url': 'https://backed.vc/pitch', 'name': 'Pitch Page'},
            {'url': 'https://backed.vc/submit', 'name': 'Submit Page'}
        ]
        
        for page_info in pages_to_check:
            try:
                print(f"\n📄 Analyzing: {page_info['name']}")
                page_analysis = await self.analyze_page_for_submissions(page_info)
                if page_analysis:
                    analysis['pages_analyzed'].append(page_analysis)
                    
            except Exception as e:
                print(f"   ❌ Error analyzing {page_info['name']}: {e}")
                
        # Look for submission patterns across all analyzed pages
        await self.extract_submission_patterns(analysis)
        
        return analysis
        
    async def analyze_page_for_submissions(self, page_info):
        """Analyze a specific page for submission information"""
        try:
            await self.page.goto(page_info['url'], wait_until='networkidle', timeout=15000)
            await self.page.wait_for_timeout(2000)
            
            page_analysis = {
                'page_name': page_info['name'],
                'url': page_info['url'],
                'accessible': True,
                'forms': [],
                'emails': [],
                'submission_instructions': [],
                'key_content': ''
            }
            
            # Check if page is accessible
            title = await self.page.title()
            if not title or '404' in title or 'error' in title.lower():
                page_analysis['accessible'] = False
                print(f"   ❌ Page not accessible")
                return page_analysis
                
            print(f"   ✅ Page accessible: {title}")
            
            # Extract all text content
            page_text = await self.page.inner_text('body')
            page_analysis['key_content'] = page_text
            
            # Find forms
            forms = await self.page.query_selector_all('form')
            for i, form in enumerate(forms):
                form_data = await self.analyze_form_comprehensive(form, f"{page_info['name']}_form_{i}")
                if form_data:
                    page_analysis['forms'].append(form_data)
                    
            # Extract emails
            email_pattern = r'\b[A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+\.[A-Z|a-z]{2,}\b'
            emails = re.findall(email_pattern, page_text)
            page_analysis['emails'] = list(set(emails))
            
            # Look for submission keywords and extract context
            submission_keywords = [
                'submit', 'send us', 'pitch', 'deck', 'proposal', 'apply',
                'contact us', 'get in touch', 'reach out', 'application'
            ]
            
            for keyword in submission_keywords:
                if keyword in page_text.lower():
                    # Extract sentences containing the keyword
                    sentences = re.split(r'[.!?]+', page_text)
                    for sentence in sentences:
                        if keyword in sentence.lower():
                            page_analysis['submission_instructions'].append(sentence.strip())
                            
            print(f"   Forms found: {len(page_analysis['forms'])}")
            print(f"   Emails found: {len(page_analysis['emails'])}")
            print(f"   Submission instructions: {len(page_analysis['submission_instructions'])}")
            
            return page_analysis
            
        except Exception as e:
            print(f"   ❌ Error: {e}")
            return {
                'page_name': page_info['name'],
                'url': page_info['url'],
                'accessible': False,
                'error': str(e)
            }
            
    async def analyze_form_comprehensive(self, form, form_id):
        """Comprehensive form analysis with all details"""
        try:
            form_data = {
                'form_id': form_id,
                'action': await form.get_attribute('action'),
                'method': await form.get_attribute('method') or 'GET',
                'encoding': await form.get_attribute('enctype'),
                'fields': [],
                'buttons': [],
                'validation_rules': []
            }
            
            # Get all form elements
            form_elements = await form.query_selector_all('input, textarea, select, button')
            
            for element in form_elements:
                tag_name = await element.evaluate('el => el.tagName.toLowerCase()')
                
                if tag_name in ['input', 'textarea', 'select']:
                    field_data = {
                        'tag': tag_name,
                        'type': await element.get_attribute('type') if tag_name == 'input' else tag_name,
                        'name': await element.get_attribute('name'),
                        'id': await element.get_attribute('id'),
                        'placeholder': await element.get_attribute('placeholder'),
                        'required': await element.get_attribute('required') is not None,
                        'value': await element.get_attribute('value'),
                        'maxlength': await element.get_attribute('maxlength'),
                        'pattern': await element.get_attribute('pattern'),
                        'autocomplete': await element.get_attribute('autocomplete')
                    }
                    
                    # Get label
                    if field_data['id']:
                        label = await form.query_selector(f'label[for="{field_data["id"]}"]')
                        if label:
                            field_data['label'] = await label.inner_text()
                            
                    # For select elements, get options
                    if tag_name == 'select':
                        options = await element.query_selector_all('option')
                        field_data['options'] = []
                        for option in options:
                            option_text = await option.inner_text()
                            option_value = await option.get_attribute('value')
                            field_data['options'].append({
                                'text': option_text,
                                'value': option_value
                            })
                            
                    form_data['fields'].append(field_data)
                    
                elif tag_name == 'button':
                    button_data = {
                        'type': await element.get_attribute('type') or 'button',
                        'text': await element.inner_text(),
                        'value': await element.get_attribute('value'),
                        'name': await element.get_attribute('name')
                    }
                    form_data['buttons'].append(button_data)
                    
            # Check for client-side validation
            form_html = await form.inner_html()
            if 'required' in form_html:
                form_data['validation_rules'].append('HTML5 required fields')
            if 'pattern=' in form_html:
                form_data['validation_rules'].append('Pattern validation')
                
            return form_data if form_data['fields'] or form_data['buttons'] else None
            
        except Exception as e:
            print(f"   ❌ Error analyzing form {form_id}: {e}")
            return None
            
    async def extract_submission_patterns(self, analysis):
        """Extract patterns from all analyzed pages"""
        print(f"\n🔍 EXTRACTING SUBMISSION PATTERNS")
        
        all_emails = []
        all_forms = []
        all_instructions = []
        
        for page in analysis['pages_analyzed']:
            if page.get('accessible'):
                all_emails.extend(page.get('emails', []))
                all_forms.extend(page.get('forms', []))
                all_instructions.extend(page.get('submission_instructions', []))
                
        # Deduplicate
        unique_emails = list(set(all_emails))
        
        analysis['submission_processes'] = {
            'total_emails_found': unique_emails,
            'total_forms_found': len(all_forms),
            'submission_methods': [],
            'requirements_analysis': []
        }
        
        # Analyze submission methods
        if unique_emails:
            analysis['submission_processes']['submission_methods'].append({
                'method': 'Email',
                'details': f"Found {len(unique_emails)} email addresses",
                'emails': unique_emails
            })
            
        if all_forms:
            analysis['submission_processes']['submission_methods'].append({
                'method': 'Web Forms',
                'details': f"Found {len(all_forms)} forms across pages",
                'form_count': len(all_forms)
            })
            
        # Analyze requirements from instructions
        requirement_keywords = [
            'pitch deck', 'business plan', 'executive summary', 'team',
            'market size', 'revenue', 'traction', 'funding', 'equity'
        ]
        
        all_text = ' '.join(all_instructions).lower()
        found_requirements = []
        for keyword in requirement_keywords:
            if keyword in all_text:
                found_requirements.append(keyword)
                
        analysis['submission_processes']['requirements_analysis'] = found_requirements
        
        print(f"   Total unique emails: {len(unique_emails)}")
        print(f"   Total forms: {len(all_forms)}")
        print(f"   Requirements found: {found_requirements}")

async def main():
    """Main execution"""
    analyzer = SubmissionFormAnalyzer()
    
    try:
        await analyzer.setup()
        
        # Deep analysis of Backed VC
        analysis = await analyzer.analyze_backed_vc_submission_process()
        
        # Save results
        timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
        filename = f"backed_vc_submission_analysis_{timestamp}.json"
        
        with open(filename, 'w', encoding='utf-8') as f:
            json.dump(analysis, f, indent=2, default=str)
            
        print(f"\n📊 SUBMISSION ANALYSIS COMPLETE!")
        print(f"📁 Results saved to: {filename}")
        
        # Print comprehensive summary
        await print_submission_summary(analysis)
        
    except Exception as e:
        print(f"❌ Critical error: {e}")
        
    finally:
        await analyzer.cleanup()

async def print_submission_summary(analysis):
    """Print comprehensive submission analysis summary"""
    print(f"\n🎯 BACKED VC SUBMISSION ANALYSIS")
    print("=" * 60)
    
    pages = analysis.get('pages_analyzed', [])
    accessible_pages = [p for p in pages if p.get('accessible')]
    
    print(f"Pages analyzed: {len(pages)}")
    print(f"Accessible pages: {len(accessible_pages)}")
    
    # Show accessible pages
    print(f"\n✅ ACCESSIBLE PAGES:")
    for page in accessible_pages:
        print(f"   • {page['page_name']}: {page['url']}")
        if page.get('forms'):
            print(f"     - Forms: {len(page['forms'])}")
        if page.get('emails'):
            print(f"     - Emails: {page['emails']}")
            
    # Show forms in detail
    print(f"\n📝 DETAILED FORM ANALYSIS:")
    form_count = 0
    for page in accessible_pages:
        for form in page.get('forms', []):
            form_count += 1
            print(f"\n   Form {form_count}: {form['form_id']}")
            print(f"   Page: {page['page_name']}")
            print(f"   Action: {form.get('action', 'None')}")
            print(f"   Method: {form.get('method', 'GET')}")
            
            if form.get('fields'):
                print(f"   Fields ({len(form['fields'])}):")
                for field in form['fields']:
                    required = "*" if field.get('required') else " "
                    field_name = field.get('label') or field.get('name') or field.get('placeholder') or 'Unnamed'
                    field_type = field.get('type', 'unknown')
                    print(f"     {required} {field_name} ({field_type})")
                    
                    # Show additional details for complex fields
                    if field.get('options'):
                        print(f"       Options: {[opt['text'] for opt in field['options'][:3]]}")
                    if field.get('pattern'):
                        print(f"       Pattern: {field['pattern']}")
                    if field.get('maxlength'):
                        print(f"       Max length: {field['maxlength']}")
                        
            if form.get('buttons'):
                print(f"   Buttons: {[btn['text'] for btn in form['buttons']]}")
                
    # Show submission processes
    submission = analysis.get('submission_processes', {})
    if submission:
        print(f"\n📬 SUBMISSION METHODS FOUND:")
        for method in submission.get('submission_methods', []):
            print(f"   • {method['method']}: {method['details']}")
            
        requirements = submission.get('requirements_analysis', [])
        if requirements:
            print(f"\n📋 SUBMISSION REQUIREMENTS DETECTED:")
            for req in requirements:
                print(f"   • {req}")
                
    # Show all unique emails
    all_emails = submission.get('total_emails_found', [])
    if all_emails:
        print(f"\n📧 ALL CONTACT EMAILS FOUND:")
        for email in all_emails:
            print(f"   • {email}")

if __name__ == "__main__":
    asyncio.run(main())