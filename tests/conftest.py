"""Test configuration and fixtures."""

import pytest
from fastapi.testclient import TestClient

from src.vc_crawler.main import app


@pytest.fixture
def client():
    """Test client fixture."""
    return TestClient(app)


@pytest.fixture
def sample_vc_data():
    """Sample VC data for testing."""
    return {
        "name": "Test VC",
        "website": "https://testvc.com",
        "investment_focus": ["B2B SaaS", "Fintech"],
        "contact_info": {
            "emails": ["hello@testvc.com"],
            "phones": ["+1-555-0123"],
            "addresses": ["123 Test St, San Francisco, CA"],
            "social_media": {"twitter": "https://twitter.com/testvc"}
        },
        "submission_links": ["https://testvc.com/apply"],
        "submission_emails": ["pitch@testvc.com"]
    }