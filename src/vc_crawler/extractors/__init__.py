"""Data extraction logic for VC websites."""

import re
from typing import List, Dict, Any, Optional
from urllib.parse import urljoin, urlparse

from bs4 import BeautifulSoup

from ..models import VCInfo, ContactInfo


class VCDataExtractor:
    """Extract structured data from VC website content."""
    
    # Investment focus keywords
    INVESTMENT_KEYWORDS = [
        "invest", "portfolio", "sectors", "focus", "areas", "industries",
        "verticals", "markets", "thesis", "stage", "seed", "series",
        "early", "growth", "b2b", "saas", "fintech", "healthtech",
        "edtech", "climate", "ai", "ml", "crypto", "web3", "mobile",
        "enterprise", "consumer", "marketplace", "platform"
    ]
    
    # Contact keywords
    CONTACT_KEYWORDS = [
        "contact", "reach", "email", "phone", "address", "office",
        "location", "team", "partners", "about"
    ]
    
    # Submission keywords
    SUBMISSION_KEYWORDS = [
        "apply", "submit", "pitch", "application", "contact", "funding",
        "investment", "portfolio", "entrepreneurs", "founders"
    ]
    
    def __init__(self) -> None:
        # Email regex pattern
        self.email_pattern = re.compile(
            r'\b[A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+\.[A-Z|a-z]{2,}\b'
        )
        
        # Phone regex pattern
        self.phone_pattern = re.compile(
            r'(\+?1[-.\s]?)?\(?([0-9]{3})\)?[-.\s]?([0-9]{3})[-.\s]?([0-9]{4})'
        )
    
    def extract_investment_focus(
        self, 
        text: str, 
        html: str, 
        links: List[Dict[str, str]]
    ) -> List[str]:
        """Extract investment focus areas from website content."""
        focus_areas = set()
        
        # Convert to lowercase for keyword matching
        text_lower = text.lower()
        html_lower = html.lower()
        
        # Look for common investment focus patterns
        focus_patterns = [
            r'we invest in ([^.]+)',
            r'focus(?:es)? on ([^.]+)',
            r'sectors?:?\s*([^.]+)',
            r'industries:?\s*([^.]+)',
            r'verticals?:?\s*([^.]+)',
            r'thesis:?\s*([^.]+)',
            r'areas?:?\s*([^.]+)'
        ]
        
        for pattern in focus_patterns:
            matches = re.findall(pattern, text_lower)
            for match in matches:
                # Clean up and split the match
                areas = re.split(r'[,;]|\sand\s', match.strip())
                for area in areas:
                    area = area.strip().title()
                    if len(area) > 3 and len(area) < 50:
                        focus_areas.add(area)
        
        # Look for keyword matches in text
        for keyword in self.INVESTMENT_KEYWORDS:
            if keyword in text_lower:
                # Extract context around keyword
                pattern = rf'.{{0,50}}{keyword}.{{0,50}}'
                matches = re.findall(pattern, text_lower)
                for match in matches:
                    if len(match) > 10:
                        focus_areas.add(keyword.title())
        
        return list(focus_areas)[:10]  # Limit to 10 focus areas
    
    def extract_contact_info(
        self, 
        text: str, 
        html: str, 
        links: List[Dict[str, str]]
    ) -> ContactInfo:
        """Extract contact information from website content."""
        # Extract emails
        emails = list(set(self.email_pattern.findall(text)))
        emails = [email for email in emails if self._is_valid_email(email)]
        
        # Extract phone numbers
        phone_matches = self.phone_pattern.findall(text)
        phones = []
        for match in phone_matches:
            if isinstance(match, tuple):
                phone = ''.join(match)
            else:
                phone = match
            phones.append(phone)
        
        # Extract addresses (basic pattern)
        address_patterns = [
            r'\d+\s+[A-Za-z\s,]+(?:Street|St|Avenue|Ave|Road|Rd|Boulevard|Blvd|Drive|Dr)',
            r'[A-Za-z\s,]+,\s*[A-Z]{2}\s*\d{5}',
        ]
        
        addresses = []
        for pattern in address_patterns:
            matches = re.findall(pattern, text)
            addresses.extend(matches)
        
        # Extract social media links
        social_media = {}
        social_patterns = {
            'twitter': r'twitter\.com/([A-Za-z0-9_]+)',
            'linkedin': r'linkedin\.com/(?:company/)?([A-Za-z0-9_-]+)',
            'facebook': r'facebook\.com/([A-Za-z0-9_.-]+)',
            'instagram': r'instagram\.com/([A-Za-z0-9_.]+)'
        }
        
        for platform, pattern in social_patterns.items():
            matches = re.findall(pattern, text)
            if matches:
                social_media[platform] = f"https://{platform}.com/{matches[0]}"
        
        return ContactInfo(
            emails=emails[:5],  # Limit to 5 emails
            phones=phones[:3],  # Limit to 3 phones
            addresses=addresses[:3],  # Limit to 3 addresses
            social_media=social_media
        )
    
    def extract_submission_info(
        self, 
        text: str, 
        html: str, 
        links: List[Dict[str, str]],
        base_url: str
    ) -> tuple[List[str], List[str]]:
        """Extract submission links and emails."""
        submission_links = []
        submission_emails = []
        
        # Look for submission-related links
        for link in links:
            href = link.get('href', '')
            text_content = link.get('text', '').lower()
            
            if any(keyword in text_content for keyword in self.SUBMISSION_KEYWORDS):
                if href.startswith('mailto:'):
                    email = href.replace('mailto:', '').split('?')[0]
                    if self._is_valid_email(email):
                        submission_emails.append(email)
                elif href.startswith('http'):
                    submission_links.append(href)
                elif href.startswith('/'):
                    submission_links.append(urljoin(base_url, href))
        
        # Look for submission emails in text
        submission_email_patterns = [
            r'(?:pitch|application|submission|funding)[@\s]*([a-zA-Z0-9._%+-]+@[a-zA-Z0-9.-]+\.[a-zA-Z]{2,})',
            r'([a-zA-Z0-9._%+-]+@[a-zA-Z0-9.-]+\.[a-zA-Z]{2,}).*(?:pitch|application|submission)'
        ]
        
        for pattern in submission_email_patterns:
            matches = re.findall(pattern, text, re.IGNORECASE)
            for match in matches:
                if self._is_valid_email(match):
                    submission_emails.append(match)
        
        return (
            list(set(submission_links))[:5], 
            list(set(submission_emails))[:3]
        )
    
    def extract_additional_info(
        self, 
        text: str, 
        html: str, 
        links: List[Dict[str, str]]
    ) -> Dict[str, Any]:
        """Extract additional information like stages, geography, etc."""
        info = {}
        
        # Investment stages
        stage_patterns = [
            r'(seed|pre-seed|series [abc]|growth|late[- ]stage)',
            r'\$([0-9]+[km]?) (?:check|investment)',
            r'([0-9]+[km]?)\s*-\s*([0-9]+[km]?)\s*(?:check|investment)'
        ]
        
        stages = []
        check_sizes = []
        
        for pattern in stage_patterns:
            matches = re.findall(pattern, text.lower())
            if matches:
                if 'check' in pattern or 'investment' in pattern:
                    check_sizes.extend(matches)
                else:
                    stages.extend(matches)
        
        if stages:
            info['investment_stage'] = list(set(stages))[:5]
        if check_sizes:
            info['check_size'] = ', '.join(set(check_sizes))[:100]
        
        # Geographic focus
        geo_patterns = [
            r'(silicon valley|san francisco|new york|london|berlin|austin|boston|seattle|los angeles|chicago|toronto|tel aviv)',
            r'focus(?:es)? on ([A-Za-z\s]+) (?:market|region|companies)',
        ]
        
        locations = []
        for pattern in geo_patterns:
            matches = re.findall(pattern, text.lower())
            locations.extend(matches)
        
        if locations:
            info['geographic_focus'] = list(set(locations))[:5]
        
        return info
    
    def _is_valid_email(self, email: str) -> bool:
        """Validate email address."""
        if not email or len(email) < 5 or len(email) > 100:
            return False
        
        # Exclude common non-email patterns
        invalid_patterns = [
            'example.com', 'test.com', 'placeholder', 'your-email',
            'no-reply', 'noreply', 'donotreply'
        ]
        
        email_lower = email.lower()
        return not any(pattern in email_lower for pattern in invalid_patterns)
    
    def extract_all(
        self, 
        text: str, 
        html: str, 
        links: List[Dict[str, str]],
        base_url: str
    ) -> Dict[str, Any]:
        """Extract all available information from VC website."""
        investment_focus = self.extract_investment_focus(text, html, links)
        contact_info = self.extract_contact_info(text, html, links)
        submission_links, submission_emails = self.extract_submission_info(
            text, html, links, base_url
        )
        additional_info = self.extract_additional_info(text, html, links)
        
        return {
            'investment_focus': investment_focus,
            'contact_info': contact_info,
            'submission_links': submission_links,
            'submission_emails': submission_emails,
            **additional_info
        }