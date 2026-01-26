# Prospector - Intelligent Company Discovery & Analysis System

 **A comprehensive AI-powered platform for discovering, scraping, and analyzing companies at scale**

## Table of Contents
- [Overview](#overview)
- [Project Structure](#project-structure)
- [Features](#features)
- [Installation](#installation)
- [Module 1: SERP API - Smart Company Discovery](#module-1-serp-api---smart-company-discovery)
- [Module 2: Intelligent Web Scraper](#module-2-intelligent-web-scraper)
- [Module 3: Insighter - AI Analysis (Work in Progress)](#module-3-insighter---ai-analysis-work-in-progress)
- [Main Orchestrator](#main-orchestrator)
- [Previous Versions](#previous-versions)
- [Configuration](#configuration)
- [Troubleshooting](#troubleshooting)

---

## Overview

**Prospector** is an end-to-end automated system for company intelligence gathering that combines:
1. **SERP API Discovery** - Smart search engine queries to discover companies
2. **Intelligent Web Scraping** - Multi-page crawling with AI-powered data extraction
3. **Advanced Filtering** - 18+ customizable filters to find target companies
4. **AI Analysis** - Gemini-powered structured data extraction

### Use Cases
- B2B lead generation
- Market research and competitive analysis
- Investment due diligence
- Partnership discovery
- Recruitment and talent sourcing

---

## Project Structure

```
prospector/
│
├── searp_api_demo/              # Module 1: Company Discovery via SERP
│   ├── searp_api_query.py       # Smart SERP API with advanced querying
│   └── serp_results/            # JSON outputs from discovery
│       └── smart_discovery_*.json
│
├── crawl_best/                  # Module 2: Main Intelligence Gathering
│   └── crawling_scrap/
│       ├── main.py              # 🚀 Main Orchestrator API
│       ├── requirements.txt     # All dependencies
│       ├── filtered_companies_*.json  # Filtered results
│       │
│       ├── crawler/             # Core Scraping Engine
│       │   ├── intelligent_scraper.py  # Smart scraper with validation
│       │   ├── scrap.py         # Production crawler with Gemini AI
│       │   ├── filter_system.py # Advanced filtering (18 filters)
│       │   └── output/          # Scraper outputs
│       │       └── scrape_*.json
│       │
│       └── Insighter/           # AI Analysis Module (WIP)
│           ├── main.py          # Insighter entry point
│           └── backend/
│               ├── app/         # FastAPI application
│               ├── core/        # Analysis pipeline
│               ├── models/      # Data schemas
│               └── utils/       # LLM client & optimization
│
└── scrap_module/                # Previous Versions (Reference)
    ├── comp_scrap/              # Old company scraper
    └── Scrapper_e.g/            # Example scrapers (Accion, Arrow)
        ├── accion_labs_scrapper/
        └── arrow_technology_scraper/
```

---

## Features

### SERP API Discovery
- **Smart Query Generation**: 9 different search strategies
- **Anti-Listicle Filtering**: Excludes directories and rankings
- **Multi-Source**: LinkedIn, Crunchbase, Google Maps integration
- **Quality Scoring**: Automatic data quality assessment
- **Deduplication**: Intelligent merging of duplicate entries

### Intelligent Scraper
- **Multi-Page Crawling**: About, Products, Contact, Certifications, etc.
- **JavaScript Support**: Playwright integration for SPA sites
- **Email Discovery**: Smart extraction from contact pages
- **Phone Validation**: International format validation
- **Employee Extraction**: Team member discovery
- **Location Detection**: Multi-source location identification
- **Social Media Discovery**: LinkedIn, Twitter, Facebook profiles

### Advanced Filtering
18 customizable filters including:
- Industry inclusion/exclusion
- Keywords (required/excluded)
- Employee size ranges
- Geographic targeting
- Certifications & compliance
- Technology stack
- Target market (B2B/B2C)
- Confidence thresholds

### AI-Powered Analysis
- **Google Gemini Integration**: Structured data extraction
- **Confidence Scoring**: Data reliability assessment
- **Multi-page Analysis**: Comprehensive company profiling
- **Error Handling**: Robust retry mechanisms

---

## Installation

### Prerequisites
- Python 3.8+
- pip package manager
- Google SERP API key ([Get here](https://serpapi.com/))
- Google Gemini API key ([Get here](https://ai.google.dev/))

### Step 1: Clone Repository
```bash
cd prospector
```

### Step 2: Create Virtual Environment
```bash
python -m venv venv

# Windows
venv\Scripts\activate

# macOS/Linux
source venv/bin/activate
```

### Step 3: Install Dependencies
```bash
# Main project dependencies
cd crawl_best/crawling_scrap
pip install -r requirements.txt

# Install Playwright browsers
playwright install chromium
```

### Step 4: Environment Configuration
Create a `.env` file in the project root:

```env
# SERP API Configuration
SERPAPI_KEY=your_serpapi_key_here

# Google Gemini API
GEMINI_API_KEY=your_gemini_api_key_here

# Service URLs (default ports)
CRAWLER_API_URL=http://127.0.0.1:8001/scrape
INSIGHTER_ANALYZE_SCRAPED=http://127.0.0.1:8000/api/v1/analyze_scraped
CRAWLER_HEALTH=http://127.0.0.1:8001/
INSIGHTER_HEALTH=http://127.0.0.1:8000/

# Optional Settings
MAX_CONCURRENT_REQUESTS=8
TIMEOUT_SECONDS=30
```

---

## Module 1: SERP API - Smart Company Discovery

### Location
```
searp_api_demo/searp_api_query.py
```

### Description
Advanced SERP-based company discovery system that uses Google Search API with intelligent query generation and filtering to find real companies (not listicles or directories).

### Key Features
- **9 Search Strategies**:
  1. LinkedIn Company Search (most reliable)
  2. Careers Page Reverse Lookup
  3. Google Maps Local Business
  4. Certification-Based Search
  5. Product/Service Specific
  6. Press Release Mentions
  7. Crunchbase Startup Profiles
  8. About Us Page Discovery
  9. Contact Page Search

- **Anti-Listicle Protection**: Automatically excludes Forbes, Inc.com, directories
- **Multi-Source Integration**: LinkedIn, Crunchbase, Google Maps
- **Quality Scoring**: 0-1 score based on data completeness

### How to Run

#### Start the API Server
```bash
cd searp_api_demo
python searp_api_query.py
```

Server starts at: `http://127.0.0.1:8002`

### API Endpoints

#### 1. Discover Companies (Main Endpoint)
```bash
POST http://127.0.0.1:8002/discover_companies_smart
```

**Example Request:**
```bash
curl -X POST http://127.0.0.1:8002/discover_companies_smart \
  -H "Content-Type: application/json" \
  -d '{
    "included_industries": ["SaaS", "AI", "Machine Learning"],
    "target_countries": ["India", "USA"],
    "required_keywords": ["cloud", "enterprise"],
    "min_employee_size": "51-200",
    "max_employee_size": "501-1000",
    "required_certifications": ["ISO 9001", "SOC 2"],
    "use_linkedin": true,
    "use_google_maps": true,
    "max_results": 50,
    "language": "en",
    "region": "us"
  }'
```

**Response Fields:**
```json
{
  "discovery_metadata": {
    "queries_generated": 45,
    "queries_executed": 15,
    "total_results": 127,
    "unique_companies": 89,
    "linkedin_profiles": 34,
    "crunchbase_profiles": 12,
    "company_websites": 38,
    "google_maps_results": 5,
    "processing_time_seconds": 28.5,
    "timestamp": "2026-01-26T10:30:00"
  },
  "queries_used": [...],
  "companies": [
    {
      "company_name": "Example Corp",
      "domain": "example.com",
      "link": "https://example.com",
      "linkedin_profile": "https://linkedin.com/company/example",
      "crunchbase_profile": "https://crunchbase.com/organization/example",
      "emails_found": ["contact@example.com"],
      "phones_found": ["+1-555-1234"],
      "detected_location": "San Francisco, CA",
      "quality_score": 0.85,
      "source_type": "linkedin",
      "found_at": "2026-01-26T10:28:15"
    }
  ],
  "filters_applied": {...},
  "saved_to": "serp_results/smart_discovery_20260126_103000.json"
}
```

#### 2. Preview Queries (No API Calls)
```bash
POST http://127.0.0.1:8002/preview_queries
```

**Example Request:**
```bash
curl -X POST http://127.0.0.1:8002/preview_queries \
  -H "Content-Type: application/json" \
  -d '{
    "included_industries": ["Fintech"],
    "target_countries": ["Singapore"]
  }'
```

**Response:**
```json
{
  "total_queries": 12,
  "queries": [
    {
      "query": "site:linkedin.com/company \"Fintech\" \"Singapore\"",
      "type": "linkedin_company",
      "priority": "critical",
      "expected_result": "company_profile"
    }
  ],
  "note": "These are the exact queries that will be used..."
}
```

#### 3. Health Check
```bash
GET http://127.0.0.1:8002/health
```

### Output Format

Results are saved to: `searp_api_demo/serp_results/smart_discovery_YYYYMMDD_HHMMSS.json`

**Sample Output:**
```json
{
  "company_name": "TechCorp Solutions",
  "domain": "techcorp.com",
  "link": "https://www.techcorp.com",
  "title": "TechCorp Solutions - AI & Cloud Services",
  "snippet": "Leading provider of AI-powered cloud solutions...",
  "linkedin_profile": "https://linkedin.com/company/techcorp",
  "emails_found": ["info@techcorp.com", "sales@techcorp.com"],
  "phones_found": ["+1-800-555-0123"],
  "detected_location": "Boston, MA",
  "quality_score": 0.92,
  "source_type": "linkedin",
  "query_used": "site:linkedin.com/company \"AI\" \"USA\"",
  "query_type": "linkedin_company",
  "found_at": "2026-01-26T10:15:30.123456"
}
```

### Configuration Options

| Parameter | Type | Description | Example |
|-----------|------|-------------|---------|
| `included_industries` | List[str] | Industries to search for | `["SaaS", "Fintech"]` |
| `excluded_industries` | List[str] | Industries to avoid | `["Retail"]` |
| `required_keywords` | List[str] | Must appear in results | `["cloud", "AI"]` |
| `excluded_keywords` | List[str] | Must NOT appear | `["consulting"]` |
| `min_employee_size` | str | Minimum company size | `"51-200"` |
| `max_employee_size` | str | Maximum company size | `"501-1000"` |
| `target_countries` | List[str] | Countries to search | `["USA", "India"]` |
| `excluded_countries` | List[str] | Countries to avoid | `["China"]` |
| `required_certifications` | List[str] | Required certs | `["ISO 9001"]` |
| `use_linkedin` | bool | Enable LinkedIn search | `true` |
| `use_google_maps` | bool | Enable Maps search | `true` |
| `max_results` | int | Maximum companies | `50` |
| `language` | str | Search language | `"en"` |
| `region` | str | Geographic region | `"us"` |

---

## 🕷️ Module 2: Intelligent Web Scraper

### Location
```
crawl_best/crawling_scrap/crawler/
```

### Components

#### 2.1 Intelligent Scraper (`intelligent_scraper.py`)

**Description:** Advanced scraper with active data discovery and validation.

**Features:**
- Smart email discovery from multiple sources
- Phone number validation with international formats
- Employee name extraction from team pages
- Multi-source location detection
- Social media profile discovery
- Data confidence scoring

**How to Run:**

```bash
# Start as API
cd crawl_best/crawling_scrap/crawler
python intelligent_scraper.py
```

Server starts at: `http://127.0.0.1:8001`

**API Usage:**

```bash
# Scrape multiple companies
curl -X POST http://127.0.0.1:8001/scrape \
  -H "Content-Type: application/json" \
  -d '{
    "urls": [
      "https://www.accenture.com",
      "https://www.microsoft.com",
      "siemens.com"
    ],
    "timeout": 20,
    "max_workers": 5
  }'
```

**Example Query:**
```python
import requests

response = requests.post(
    'http://127.0.0.1:8001/scrape',
    json={
        'urls': ['example.com', 'another-company.com'],
        'timeout': 15,
        'max_workers': 3
    }
)

results = response.json()
```

**Output Structure:**
```json
{
  "total_scraped": 2,
  "successful": 2,
  "failed": 0,
  "processing_time": 12.5,
  "results": [
    {
      "domain": "example.com",
      "original_url": "https://example.com",
      "scraped_at": "2026-01-26T10:30:00",
      "basic_info": {
        "title": "Example Corp - Leading Solutions",
        "meta_description": "We provide..."
      },
      "contact_info": {
        "emails": [
          {
            "email": "contact@example.com",
            "source": "contact_page",
            "confidence": "high",
            "is_valid": true
          }
        ],
        "phones": [
          {
            "number": "+1-800-555-0123",
            "formatted": "+1 800-555-0123",
            "country": "US",
            "is_valid": true
          }
        ],
        "email_count": 3,
        "phone_count": 2
      },
      "location_info": {
        "detected_locations": ["New York, NY", "London, UK"],
        "primary_location": "New York, NY"
      },
      "employees": [
        {
          "name": "John Doe",
          "title": "CEO",
          "source": "team_page"
        }
      ],
      "social_media": {
        "linkedin": "https://linkedin.com/company/example",
        "twitter": "https://twitter.com/example"
      },
      "pages_scraped": ["homepage", "about", "contact", "team"],
      "confidence_scores": {
        "overall": 0.87,
        "email_confidence": 0.95,
        "phone_confidence": 0.80,
        "location_confidence": 0.90
      },
      "processing_time": 6.2
    }
  ]
}
```

#### 2.2 Production Crawler (`scrap.py`)

**Description:** Production-ready crawler with Google Gemini AI integration and multi-page crawling.

**Features:**
- Crawls 10+ pages per company (About, Products, Certifications, etc.)
- JavaScript rendering with Playwright
- Google Gemini AI for structured extraction
- Handles 50-100 companies in 15-20 minutes
- Automatic retry and error handling

**How to Run:**

```bash
cd crawl_best/crawling_scrap/crawler
python scrap.py
```

Server starts at: `http://127.0.0.1:8001`

**API Usage:**

```bash
curl -X POST http://127.0.0.1:8001/scrape_with_gemini \
  -H "Content-Type: application/json" \
  -d '{
    "urls": ["accenture.com", "deloitte.com"],
    "use_gemini": true,
    "max_pages_per_domain": 10
  }'
```

**Target Pages Crawled:**
1. Homepage
2. About Us / Company
3. Products / Services / Solutions
4. Certifications / Compliance
5. Contact / Locations
6. Team / Leadership
7. Careers
8. Case Studies / Portfolio
9. Partners
10. Press / News

**Gemini AI Extraction:**
The crawler uses Google Gemini to extract structured data:

```json
{
  "company_name": "Accenture",
  "industry": "Professional Services",
  "description": "Global professional services company...",
  "products": [
    "Cloud Migration Services",
    "AI & Analytics",
    "Cybersecurity"
  ],
  "certifications": ["ISO 9001", "ISO 27001", "SOC 2"],
  "employee_count": "500,000+",
  "headquarters": "Dublin, Ireland",
  "founded_year": 1989,
  "key_clients": ["Fortune 500 companies"],
  "technologies": ["Azure", "AWS", "Salesforce"],
  "target_market": "B2B"
}
```

**Output Location:** `crawl_best/crawling_scrap/crawler/output/scrape_*.json`

#### 2.3 Filter System (`filter_system.py`)

**Description:** Advanced filtering system with 18 customizable filters.

**How to Use:**

```python
from filter_system import CompanyFilter

# Load scraped data
with open('crawler/output/scrape_latest.json') as f:
    companies = json.load(f)

# Configure filters
filter_engine = CompanyFilter()

filter_engine \
    .included_industries(['SaaS', 'AI', 'Cloud']) \
    .excluded_industries(['Retail', 'E-commerce']) \
    .required_keywords(['enterprise', 'B2B']) \
    .excluded_keywords(['consumer', 'gaming']) \
    .employee_size_range(min_size='51-200', max_size='1000+') \
    .target_countries(['USA', 'UK', 'India']) \
    .excluded_countries(['China']) \
    .required_certifications(['ISO 9001', 'SOC 2']) \
    .required_product_categories(['Cloud Platform', 'Analytics']) \
    .required_technologies(['Python', 'React']) \
    .target_market('B2B') \
    .founded_year_range(2000, 2025) \
    .must_have_careers_page(True) \
    .must_have_contact_info(True) \
    .min_confidence_score(0.7) \
    .must_have_social_media(['linkedin']) \
    .custom_filter(lambda c: c.get('annual_revenue', 0) > 1000000)

# Apply filters
filtered = filter_engine.apply(companies)

# Save results
filter_engine.save_results(
    filtered, 
    'filtered_companies.json',
    include_metadata=True
)
```

**18 Available Filters:**

| # | Filter | Description | Example |
|---|--------|-------------|---------|
| 1 | `included_industries` | Industries to include | `['SaaS', 'AI']` |
| 2 | `excluded_industries` | Industries to exclude | `['Retail']` |
| 3 | `required_keywords` | Must have keywords | `['cloud']` |
| 4 | `excluded_keywords` | Must not have | `['consulting']` |
| 5 | `employee_size_range` | Min/max employees | `'51-200'` to `'1000+'` |
| 6 | `target_countries` | Countries to include | `['USA', 'India']` |
| 7 | `excluded_countries` | Countries to exclude | `['China']` |
| 8 | `required_certifications` | Must have certs | `['ISO 9001']` |
| 9 | `required_product_categories` | Product categories | `['Cloud']` |
| 10 | `required_technologies` | Tech stack | `['Python', 'AWS']` |
| 11 | `target_market` | B2B/B2C/Both | `'B2B'` |
| 12 | `founded_year_range` | Year range | `2000-2025` |
| 13 | `must_have_careers_page` | Has careers section | `True/False` |
| 14 | `must_have_contact_info` | Has contact details | `True/False` |
| 15 | `min_confidence_score` | Minimum quality | `0.0-1.0` |
| 16 | `must_have_social_media` | Social presence | `['linkedin']` |
| 17 | `min_annual_revenue` | Revenue filter | `1000000` |
| 18 | `custom_filter` | Lambda function | `lambda c: ...` |

**Filter Output:**
```json
{
  "filter_metadata": {
    "total_input": 150,
    "total_output": 23,
    "filter_rate": "15.3%",
    "filters_applied": 12,
    "timestamp": "2026-01-26T10:45:00"
  },
  "filters_used": {
    "included_industries": ["SaaS", "AI"],
    "employee_size_range": {"min": "51-200"},
    "required_certifications": ["ISO 9001"]
  },
  "companies": [...]
}
```

---

## 🤖 Module 3: Insighter - AI Analysis (Work in Progress)

### Location
```
crawl_best/crawling_scrap/Insighter/
```

### Status:  **Under Development - Not Production Ready**

### Description
AI-powered analysis pipeline that processes scraped company data and provides structured insights using LLM technology.

### Architecture

```
Insighter/
├── main.py                      # Entry point
└── backend/
    ├── app/
    │   ├── main.py             # FastAPI application
    │   ├── config.py           # Configuration
    │   ├── dependencies.py     # Dependency injection
    │   └── api/
    │       └── endpoints.py    # API routes
    ├── core/
    │   ├── analyzer.py         # LLM analysis logic
    │   ├── filter.py           # Filtering engine
    │   ├── pipeline.py         # Processing pipeline
    │   └── scraper.py          # Integration layer
    ├── models/
    │   └── schemas.py          # Pydantic models
    └── utils/
        ├── llm_client.py       # LLM interface
        └── token_optimizer.py  # Token management
```

### Planned Features
- Multi-model LLM support (GPT-4, Claude, Gemini)
- Advanced company profiling
- Competitive analysis
- Market trend detection
- Risk assessment
- Investment scoring

### How to Run (When Complete)

```bash
cd crawl_best/crawling_scrap/Insighter/backend/app
python main.py
```

**Planned Endpoint:**
```bash
POST http://127.0.0.1:8000/api/v1/analyze_scraped
```

---

## 🎯 Main Orchestrator

### Location
```
crawl_best/crawling_scrap/main.py
```

### Description
Main orchestrator that coordinates crawler and Insighter modules to provide end-to-end analysis.

### How to Run

#### Prerequisites
Make sure all services are running:
1. Crawler API (port 8001)
2. Insighter API (port 8000) - when available

#### Start the Orchestrator

```bash
cd crawl_best/crawling_scrap
python main.py
```

Server starts at: `http://127.0.0.1:8003`

### API Endpoint

```bash
POST http://127.0.0.1:8003/analyze_sites
```

**Request:**
```json
{
  "urls": [
    "https://www.accenture.com",
    "https://www.wipro.com",
    "microsoft.com"
  ]
}
```

**Response:**
```json
{
  "total_analyzed": 3,
  "results": [
    {
      "domain": "accenture.com",
      "scraping_status": "success",
      "analysis_status": "success",
      "basic_info": {...},
      "contact_info": {...},
      "ai_insights": {...}
    }
  ],
  "processing_time": 45.2
}
```

### Workflow

```mermaid
graph LR
    A[User Request] --> B[Orchestrator]
    B --> C[Crawler Service]
    C --> D[Scrape Data]
    D --> E[Insighter Service]
    E --> F[AI Analysis]
    F --> G[Return Results]
```

---

## Previous Versions

### Location
```
scrap_module/
```

### Description
Archive of previous scraper versions and example outputs. Kept for reference and comparison.

### Contents

#### 1. Company Scraper (`comp_scrap/`)
Old version using Scrapy framework.

**Structure:**
```
comp_scrap/company_scraper/
├── scrapy.cfg
├── company_scraper/
│   ├── spiders/
│   │   └── company_profile.py
│   ├── items.py
│   ├── pipelines.py
│   └── settings.py
└── data/
    ├── siemens.json
    └── esds.json
```

**How to Run:**
```bash
cd scrap_module/comp_scrap/company_scraper
scrapy crawl company_profile -a url=https://example.com
```

#### 2. Example Scrapers (`Scrapper_e.g/`)

**Accion Labs Scraper:**
```bash
cd scrap_module/Scrapper_e.g/accion_labs_scrapper/accion_scraper
scrapy crawl accion
# Output: accion_data.json, accion_full_data.json
```

**Arrow Technology Scraper:**
```bash
cd scrap_module/Scrapper_e.g/arrow_technology_scraper
scrapy crawl arrow
# Output: arrow_data.json
```

### Sample Outputs

Example JSON structure from previous versions:
```json
{
  "company_name": "ESDS Software Solution",
  "url": "https://www.esds.co.in/",
  "about": "Cloud and Data Center provider...",
  "services": ["Cloud Hosting", "Dedicated Servers"],
  "contact": {
    "email": "info@esds.co.in",
    "phone": "+91-22-12345678"
  }
}
```

---

## Configuration

### Environment Variables

Create a `.env` file in the root directory:

```env
# Required API Keys
SERPAPI_KEY=your_serpapi_key_here
GEMINI_API_KEY=your_gemini_api_key_here

# Service Configuration
CRAWLER_API_URL=http://127.0.0.1:8001/scrape
INSIGHTER_ANALYZE_SCRAPED=http://127.0.0.1:8000/api/v1/analyze_scraped
CRAWLER_HEALTH=http://127.0.0.1:8001/
INSIGHTER_HEALTH=http://127.0.0.1:8000/

# Scraper Settings
MAX_CONCURRENT_REQUESTS=8
CONCURRENT_REQUESTS_PER_DOMAIN=2
DOWNLOAD_DELAY=0.5
DOWNLOAD_TIMEOUT=30
RETRY_TIMES=2
DEPTH_LIMIT=2

# Playwright Settings
PLAYWRIGHT_BROWSER_TYPE=chromium
PLAYWRIGHT_HEADLESS=true
PLAYWRIGHT_TIMEOUT=30000

# LLM Settings (for Insighter)
DEFAULT_LLM_MODEL=gemini-1.5-flash
LLM_TEMPERATURE=0.7
MAX_TOKENS=2048
```

### Dependencies (`requirements.txt`)

Key dependencies:
```
fastapi==0.104.1
uvicorn[standard]==0.24.0
beautifulsoup4==4.14.3
scrapy==2.14.1
scrapy-playwright==0.0.46
playwright==1.57.0
google-generativeai==0.8.6
python-dotenv==1.0.0
httpx>=0.24,<0.26
phonenumbers==8.13.0
email-validator==2.1.0
requests==2.31.0
lxml==6.0.2
```

---

## Troubleshooting

### Common Issues

#### 1. **Playwright Installation Failed**
```bash
# Solution:
pip install playwright
playwright install chromium
```

#### 2. **SERP API Key Not Found**
```bash
# Error: "SERPAPI_KEY environment variable not set"
# Solution: Add to .env file
echo "SERPAPI_KEY=your_key_here" >> .env
```

#### 3. **Port Already in Use**
```bash
# Error: "Address already in use: 8001"
# Solution: Find and kill the process
# Windows:
netstat -ano | findstr :8001
taskkill /PID <PID> /F

# Linux/Mac:
lsof -i :8001
kill -9 <PID>
```

#### 4. **Gemini API Rate Limit**
```python
# Solution: Add delays in scrap.py
time.sleep(2)  # Between API calls
```

#### 5. **Memory Issues with Large Datasets**
```python
# Solution: Process in batches
batch_size = 10
for i in range(0, len(urls), batch_size):
    batch = urls[i:i+batch_size]
    process_batch(batch)
```

#### 6. **Timeout Errors**
```bash
# Increase timeout in requests
# Edit intelligent_scraper.py or scrap.py:
timeout = 30  # Increase from 15
```

---

## Performance Benchmarks

### SERP API Discovery
- **Query Generation**: ~50 queries in <1 second
- **Search Execution**: 15 queries in ~30 seconds
- **Typical Output**: 50-100 unique companies

### Intelligent Scraper
- **Single Company**: 5-10 seconds (3-5 pages)
- **Batch (10 companies)**: 60-120 seconds
- **Success Rate**: ~85-90%

### Production Crawler (with Gemini)
- **50 Companies**: 15-20 minutes
- **100 Companies**: 30-40 minutes
- **Pages per Company**: 8-12 pages
- **Gemini API Calls**: ~2-3 per company

### Filtering
- **100 Companies**: <1 second
- **1000 Companies**: 2-3 seconds

---

## Example Workflows

### Workflow 1: Complete Discovery Pipeline

```bash
# Step 1: Discover companies via SERP
curl -X POST http://127.0.0.1:8002/discover_companies_smart \
  -H "Content-Type: application/json" \
  -d '{
    "included_industries": ["SaaS"],
    "target_countries": ["USA"],
    "max_results": 50
  }' > discovered.json

# Step 2: Extract URLs from discovered companies
# (Use jq or Python script)
jq -r '.companies[].link' discovered.json > urls.txt

# Step 3: Scrape with intelligent scraper
curl -X POST http://127.0.0.1:8001/scrape \
  -H "Content-Type: application/json" \
  -d "{\"urls\": $(cat urls.txt | jq -R . | jq -s .)}" > scraped.json

# Step 4: Filter results
python filter_companies.py scraped.json --filters config.json
```

### Workflow 2: Direct Scraping with Filtering

```python
import requests
import json

# 1. Scrape target companies
response = requests.post(
    'http://127.0.0.1:8001/scrape',
    json={'urls': ['accenture.com', 'deloitte.com', 'wipro.com']}
)
scraped = response.json()['results']

# 2. Apply filters
from crawler.filter_system import CompanyFilter

filter_engine = CompanyFilter() \
    .included_industries(['Professional Services']) \
    .employee_size_range(min_size='1000+') \
    .min_confidence_score(0.8)

filtered = filter_engine.apply(scraped)

# 3. Save results
filter_engine.save_results(filtered, 'final_results.json')
```

---

## Support & Contact

For issues, questions, or contributions:
- Check existing issues in the repository
- Review troubleshooting section
- Consult API documentation

---

## License

See [LICENSE](LICENSE) file for details.

---

## Roadmap

### Current Version (v2.0)
- SERP API discovery
- Intelligent web scraping
- Multi-page crawling
- Gemini AI integration
- Advanced filtering (18 filters)
- Insighter AI analysis (WIP)

### Upcoming Features (v3.0)
- [ ] Database integration (PostgreSQL)
- [ ] Real-time monitoring dashboard
- [ ] Scheduled crawling
- [ ] Email verification API
- [ ] Phone number verification
- [ ] Company enrichment from multiple sources
- [ ] ML-based duplicate detection
- [ ] API rate limiting
- [ ] User authentication
- [ ] Webhook notifications

---

**Last Updated:** January 26, 2026  
**Version:** 2.0.0  
**Status:** Production Ready (except Insighter module)
