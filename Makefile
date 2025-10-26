#!/usr/bin/env make

.PHONY: help install test lint format run build clean docker-build docker-run

# Default target
help:
	@echo "VC Crawler - Available commands:"
	@echo "  install      Install dependencies with Poetry"
	@echo "  test         Run all tests"
	@echo "  lint         Run linting checks"
	@echo "  format       Format code with black and isort"
	@echo "  run          Run the development server"
	@echo "  build        Build the project"
	@echo "  clean        Clean build artifacts"
	@echo "  docker-build Build Docker image"
	@echo "  docker-run   Run with Docker Compose"

# Development setup
install:
	poetry install
	poetry run playwright install

# Testing
test:
	poetry run pytest -v

test-cov:
	poetry run pytest --cov=src/vc_crawler --cov-report=html

# Code quality
lint:
	poetry run flake8 src/ tests/
	poetry run mypy src/

format:
	poetry run black src/ tests/
	poetry run isort src/ tests/

# Development server
run:
	poetry run uvicorn src.vc_crawler.main:app --reload --host 0.0.0.0 --port 8000

# Build
build:
	poetry build

# Cleanup
clean:
	rm -rf dist/
	rm -rf build/
	rm -rf *.egg-info/
	rm -rf .pytest_cache/
	rm -rf .coverage
	rm -rf htmlcov/
	find . -type d -name __pycache__ -delete
	find . -type f -name "*.pyc" -delete

# Docker
docker-build:
	docker build -t vc-crawler .

docker-run:
	docker-compose up -d

docker-stop:
	docker-compose down

docker-logs:
	docker-compose logs -f vc-crawler

# Production deployment
deploy-build:
	docker build -t vc-crawler:latest .
	docker tag vc-crawler:latest vc-crawler:$(shell date +%Y%m%d_%H%M%S)

# Health check
health:
	curl -f http://localhost:8000/health

# Quick demo
demo:
	@echo "Starting VC Crawler demo..."
	@echo "1. Health check:"
	curl -s http://localhost:8000/health | jq .
	@echo "\n2. Getting VC list:"
	curl -s http://localhost:8000/api/v1/vcs/list | jq '.total_count'
	@echo "\n3. API documentation available at: http://localhost:8000/docs"