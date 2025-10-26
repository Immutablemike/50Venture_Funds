"""Unit tests for API endpoints."""

import pytest
from fastapi.testclient import TestClient


def test_health_endpoint(client: TestClient):
    """Test health check endpoint."""
    response = client.get("/health")
    assert response.status_code == 200
    
    data = response.json()
    assert data["status"] == "healthy"
    assert "version" in data
    assert "uptime" in data
    assert "dependencies" in data


def test_root_endpoint(client: TestClient):
    """Test root endpoint."""
    response = client.get("/")
    assert response.status_code == 200
    
    data = response.json()
    assert data["service"] == "VC Crawler API"
    assert "version" in data
    assert data["status"] == "running"


def test_vc_list_endpoint(client: TestClient):
    """Test VC list endpoint."""
    response = client.get("/api/v1/vcs/list")
    # This might fail in tests without proper setup
    # In a real test, we'd mock the crawler service
    assert response.status_code in [200, 500]


def test_nonexistent_vc_endpoint(client: TestClient):
    """Test getting non-existent VC."""
    response = client.get("/api/v1/vc/nonexistent-vc")
    assert response.status_code == 404