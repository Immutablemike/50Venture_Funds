# VC Crawler Service

🚀 **Production-ready VC website crawler and contact information extractor**

## 🎯 **What It Does**

Crawls the "50 VCs YOU SHOULD EMAIL" website and extracts:
- 📊 **Investment Focus** - What sectors and industries each VC invests in
- 📧 **Contact Information** - Email addresses, phone numbers, office locations
- 🔗 **Submission Links** - Application and pitch submission pages
- 📬 **Submission Emails** - Direct email addresses for startup applications

## 🔧 **Quick Start**

### Prerequisites
- Python 3.11+
- Poetry (for dependency management)

### Installation
```bash
# Clone and setup
git clone <repository-url>
cd vc-crawler

# Install dependencies
poetry install

# Install playwright browsers
poetry run playwright install

# Start the service
poetry run uvicorn src.vc_crawler.main:app --reload
```

### Usage
```bash
# Crawl all VCs and get structured data
curl "http://localhost:8000/api/v1/crawl/all"

# Get specific VC information
curl "http://localhost:8000/api/v1/vc/backed-vc"

# Health check
curl "http://localhost:8000/health"
```

## 📊 **API Endpoints**

| Endpoint | Method | Description |
|----------|--------|-------------|
| `/health` | GET | Service health check |
| `/api/v1/crawl/all` | POST | Crawl all VCs and extract data |
| `/api/v1/crawl/batch` | POST | Crawl specific list of VCs |
| `/api/v1/vc/{vc_id}` | GET | Get cached VC information |
| `/api/v1/export/csv` | GET | Export data as CSV |
| `/api/v1/export/json` | GET | Export data as JSON |

## 🏗️ **Architecture**

```
vc-crawler/
├── src/vc_crawler/           # Main application code
│   ├── api/                  # FastAPI routes and endpoints
│   ├── crawler/              # Website crawling logic
│   ├── extractors/           # Data extraction algorithms
│   ├── models/               # Pydantic data models
│   └── services/             # Business logic services
├── tests/                    # Comprehensive test suite
├── docker/                   # Containerization
└── docs/                     # Documentation
```

## 🔒 **Features**

- ✅ **Rate Limited** - Respects websites and prevents blocking
- ✅ **Robust Error Handling** - Graceful failures and retries
- ✅ **Async Processing** - High-performance concurrent crawling
- ✅ **Data Validation** - Pydantic models ensure data quality
- ✅ **Comprehensive Logging** - Full audit trail of operations
- ✅ **Production Ready** - Docker, monitoring, and deployment configs

## 🚀 **Production Deployment**

```bash
# Build and run with Docker
docker build -t vc-crawler .
docker run -p 8000:8000 vc-crawler

# Or use docker-compose
docker-compose up -d
```

## 📈 **Performance**

- **Concurrent Processing** - Crawls multiple VCs simultaneously
- **Smart Caching** - Redis-backed caching to avoid re-crawling
- **Rate Limiting** - Configurable delays to respect target websites
- **Memory Efficient** - Streaming data processing for large datasets

## 🧪 **Testing**

```bash
# Run all tests
poetry run pytest

# Run with coverage
poetry run pytest --cov=src/vc_crawler

# Run specific test categories
poetry run pytest tests/unit/
poetry run pytest tests/integration/
```

## ⚙️ **Configuration**

Set environment variables:
```bash
# Service configuration
VC_CRAWLER_PORT=8000
VC_CRAWLER_LOG_LEVEL=INFO

# Crawling behavior
CRAWLER_DELAY_MIN=1
CRAWLER_DELAY_MAX=3
CRAWLER_TIMEOUT=30
CRAWLER_MAX_CONCURRENT=5

# Redis caching
REDIS_URL=redis://localhost:6379

# Optional: Proxy settings
HTTP_PROXY=http://your-proxy:8080
```

## 📝 **Output Format**

```json
{
  "vc_name": "Backed VC",
  "website": "https://backed.vc",
  "investment_focus": [
    "B2B SaaS",
    "Fintech",
    "Enterprise Software"
  ],
  "contact_info": {
    "email": "hello@backed.vc",
    "phone": "+1-555-0123",
    "address": "London, UK"
  },
  "submission_links": [
    "https://backed.vc/apply"
  ],
  "submission_emails": [
    "pitch@backed.vc"
  ],
  "crawled_at": "2025-10-26T10:30:00Z",
  "status": "success"
}
```

## 🐛 **Troubleshooting**

Common issues and solutions:

**Playwright browser not found:**
```bash
poetry run playwright install
```

**Rate limiting errors:**
```bash
# Increase delays in .env
CRAWLER_DELAY_MIN=2
CRAWLER_DELAY_MAX=5
```

**Memory issues:**
```bash
# Reduce concurrent crawling
CRAWLER_MAX_CONCURRENT=2
```

## 📄 **License**

MIT License - see LICENSE file for details.

## 🤝 **Contributing**

1. Fork the repository
2. Create feature branch: `git checkout -b feature/amazing-feature`
3. Commit changes: `git commit -m 'Add amazing feature'`
4. Push to branch: `git push origin feature/amazing-feature`
5. Open Pull Request

---

Built with ❤️ for startup founders who need to find the right VCs quickly.