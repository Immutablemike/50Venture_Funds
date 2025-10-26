#!/bin/bash

# VC Crawler Setup Script
echo "🚀 Setting up VC Crawler..."

# Check if Poetry is installed
if ! command -v poetry &> /dev/null; then
    echo "❌ Poetry not found. Installing..."
    curl -sSL https://install.python-poetry.org | python3 -
    export PATH="$HOME/.local/bin:$PATH"
fi

# Install dependencies
echo "📦 Installing dependencies..."
poetry install

# Install Playwright browsers
echo "🎭 Installing Playwright browsers..."
poetry run playwright install

# Create necessary directories
mkdir -p logs data exports

# Copy environment file
if [ ! -f .env ]; then
    cp .env.example .env
    echo "📝 Created .env file from .env.example"
fi

# Run basic health check
echo "🔍 Testing basic setup..."
poetry run python -c "
try:
    from src.vc_crawler.models import VCInfo, CrawlStatus
    from src.vc_crawler.config import settings
    print('✅ Models and config imported successfully')
except ImportError as e:
    print(f'❌ Import error: {e}')
"

echo "✅ Setup complete!"
echo ""
echo "Next steps:"
echo "  1. Activate the environment: poetry shell"
echo "  2. Start the server: make run"
echo "  3. Visit http://localhost:8000/docs for API documentation"
echo "  4. Test health: make health"