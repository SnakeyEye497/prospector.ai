# 🎯 Prospector - Company Intelligence Tool

> **Professional company data prospecting and validation system**  
> Built for real-world deployment with enterprise-grade architecture

[![Python 3.10+](https://img.shields.io/badge/python-3.10+-blue.svg)](https://www.python.org/downloads/)
[![Code style: black](https://img.shields.io/badge/code%20style-black-000000.svg)](https://github.com/psf/black)
[![License: MIT](https://img.shields.io/badge/License-MIT-yellow.svg)](https://opensource.org/licenses/MIT)

---

## 📋 Overview

Prospector is a production-ready tool for collecting, validating, and processing company intelligence data. Built with modern Python best practices, it currently supports CSV processing with a foundation for future web scraping capabilities.

### ✨ Key Features

- ✅ **Robust CSV Processing** - Parse, validate, and clean company data
- 🔍 **Data Validation** - Automatic validation using Pydantic models
- 🌐 **Web Scraping Ready** - Foundation for Phase 2 scraping implementation
- 📊 **Beautiful CLI** - User-friendly command-line interface with Typer
- 📝 **Comprehensive Logging** - Track all operations with Loguru
- 🎨 **Rich Output** - Colorful tables and formatted results
- 🧪 **Type Safe** - Full type hints and validation throughout

---

## 🏗️ Architecture

### Project Structure

```
prospector/
├── main.py                 # CLI entry point (Typer-based)
├── models.py              # Data models (Pydantic)
├── csv_processor.py       # CSV handling (Pandas)
├── scraper.py             # Web scraping foundation
├── config.py              # Configuration management
├── logger_config.py       # Logging setup (Loguru)
├── utils.py               # Utility functions
├── requirements.txt       # Dependencies
├── .env.example          # Environment template
├── .gitignore            # Git ignore rules
├── data/                 # Data directories
│   ├── input/           # Input CSV files
│   ├── output/          # Processed results
│   └── processed/       # Validated data
├── logs/                # Application logs
└── tests/              # Unit tests (Phase 2)
```

### Technology Stack

| Component | Technology | Why? |
|-----------|-----------|------|
| **Language** | Python 3.10+ | Industry standard, rich ecosystem |
| **Data Processing** | Pandas 2.2+ | Best-in-class for tabular data |
| **Validation** | Pydantic 2.6+ | Runtime type validation, used by FastAPI |
| **CLI Framework** | Typer 0.9+ | Modern, type-safe CLI by FastAPI creator |
| **Logging** | Loguru 0.7+ | Beautiful, simple logging |
| **Web Scraping** | BeautifulSoup4, Scrapy | Industry-standard scraping tools |
| **Testing** | Pytest 7.4+ | Most popular Python testing framework |
| **Code Quality** | Black, Flake8, MyPy | Professional code standards |

---

## 🚀 Quick Start

### Prerequisites

- Python 3.10 or higher
- pip (Python package manager)
- Virtual environment (recommended)

### Installation

1. **Clone or download this project**

```bash
cd prospector
```

2. **Create and activate virtual environment**

```bash
# Windows
python -m venv venv
venv\Scripts\activate

# macOS/Linux
python3 -m venv venv
source venv/bin/activate
```

3. **Install dependencies**

```bash
pip install -r requirements.txt
```

4. **Set up environment**

```bash
# Copy example environment file
copy .env.example .env  # Windows
# OR
cp .env.example .env    # macOS/Linux

# Edit .env if needed (optional for basic usage)
```

5. **Create data directories**

```bash
python -c "from config import settings; settings.create_directories()"
```

---

## 💻 Usage

### Command Overview

```bash
# View all commands
python main.py --help

# Create sample CSV for testing
python main.py create-sample

# Validate CSV file
python main.py validate data/input/sample_companies.csv

# Process CSV with output
python main.py process data/input/sample_companies.csv --output-dir data/output

# View application info
python main.py info

# Scrape website (Phase 2 - Basic implementation)
python main.py scrape https://example.com
```

### Detailed Command Guide

#### 1. Create Sample Data

Generate a sample CSV file for testing:

```bash
python main.py create-sample
```

**Output:** `data/input/sample_companies.csv`

#### 2. Validate CSV File

Check data quality and validation errors:

```bash
python main.py validate data/input/companies.csv

# Save valid records to new file
python main.py validate data/input/companies.csv --output data/output/clean.csv

# Hide error details
python main.py validate data/input/companies.csv --hide-errors
```

**What it does:**
- Reads CSV file
- Validates each company record
- Reports statistics (success/failure rates)
- Optionally saves only valid records

#### 3. Process Company Data

Full processing pipeline with output:

```bash
python main.py process data/input/companies.csv

# Specify output directory
python main.py process data/input/companies.csv --output-dir ./results

# Disable auto-naming (uses fixed filename)
python main.py process data/input/companies.csv --no-auto-name
```

**What it does:**
- Validates all records
- Displays processing statistics
- Saves processed data with timestamp
- Shows preview table

#### 4. Web Scraping (Phase 2 - Beta)

Basic website scraping:

```bash
python main.py scrape https://example.com

# Different scraper types
python main.py scrape https://example.com --type generic
python main.py scrape https://linkedin.com/company/example --type linkedin  # Not implemented yet

# Don't save to CSV
python main.py scrape https://example.com --no-save
```

**Note:** Full scraping functionality is planned for Phase 2.

---

## 📊 CSV File Format

### Required Columns

- `name` - Company name (required)

### Optional Columns

All other fields are optional:

| Column | Description | Example |
|--------|-------------|---------|
| `website` | Company website | https://example.com |
| `email` | Contact email | contact@example.com |
| `phone` | Phone number | +1-555-0123 |
| `industry` | Industry type | Technology, Finance, etc. |
| `company_size` | Employee count range | 1-10, 11-50, 51-200, etc. |
| `address` | Physical address | 123 Main St |
| `city` | City | San Francisco |
| `state` | State/Province | CA |
| `country` | Country | USA |
| `postal_code` | ZIP/Postal code | 94102 |
| `description` | Company description | Leading tech provider... |
| `founded_year` | Year founded | 2015 |
| `revenue` | Annual revenue | $10M - $50M |

### Sample CSV

```csv
name,website,email,industry,city,country
TechCorp,https://techcorp.com,info@techcorp.com,Technology,San Francisco,USA
HealthPlus,https://healthplus.com,contact@healthplus.com,Healthcare,Boston,USA
```

### Column Name Flexibility

The system automatically maps common variations:

- `company_name`, `company`, `organization` → `name`
- `website_url`, `web`, `url` → `website`
- `email_address`, `contact_email` → `email`
- `phone_number`, `tel`, `telephone` → `phone`

---

## 🔧 Configuration

### Environment Variables

Edit `.env` file to customize settings:

```env
# Application
APP_NAME=Prospector
ENVIRONMENT=development  # or production

# Logging
LOG_LEVEL=INFO  # DEBUG, INFO, WARNING, ERROR
LOG_FILE=logs/prospector.log

# Data Paths
INPUT_DIR=data/input
OUTPUT_DIR=data/output
PROCESSED_DIR=data/processed

# Web Scraping (Phase 2)
SCRAPER_DELAY=2  # Seconds between requests
SCRAPER_TIMEOUT=30
MAX_RETRIES=3
```

### Industry Types (Predefined)

- Technology
- Finance
- Healthcare
- Retail
- Manufacturing
- Education
- Real Estate
- Consulting
- Other

### Company Sizes

- `1-10` - Startup
- `11-50` - Small
- `51-200` - Medium
- `201-1000` - Large
- `1000+` - Enterprise

---

## 🧪 Data Validation

Prospector uses **Pydantic** for automatic data validation:

### What Gets Validated?

✅ **Email Format** - Must be valid email  
✅ **Website URL** - Must be valid URL (auto-adds https://)  
✅ **Founded Year** - Must be between 1800-2026  
✅ **Required Fields** - Company name cannot be empty  
✅ **Field Lengths** - Name max 200 chars, description max 2000 chars  
✅ **Data Types** - Automatic type conversion and validation  

### Validation Examples

```python
# ✅ Valid
Company(name="TechCorp", website="techcorp.com")  # Auto-adds https://
Company(name="HealthCo", email="info@healthco.com")

# ❌ Invalid (will show errors)
Company(name="", website="invalid")  # Empty name
Company(name="Test", email="notanemail")  # Invalid email
Company(name="Test", founded_year=1500)  # Invalid year
```

---

## 📈 Roadmap

### ✅ Phase 1 - CSV Processing (Current)

- [x] CSV reading and writing
- [x] Data validation with Pydantic
- [x] CLI interface with Typer
- [x] Comprehensive logging
- [x] Error handling and reporting
- [x] Sample data generation

### 🚧 Phase 2 - Web Scraping (Planned)

- [ ] Generic website scraper
- [ ] LinkedIn integration (API)
- [ ] Company database scrapers
- [ ] Playwright for JavaScript sites
- [ ] Rate limiting and proxy support
- [ ] Duplicate detection
- [ ] Data enrichment

### 🎯 Phase 3 - Advanced Features (Future)

- [ ] REST API with FastAPI
- [ ] Database integration (PostgreSQL)
- [ ] Web dashboard
- [ ] Scheduled scraping jobs
- [ ] AI-powered data extraction
- [ ] Export to multiple formats (JSON, Excel)

---

## 🛡️ Best Practices

### For Production Use

1. **Set LOG_LEVEL to WARNING or ERROR** in production
2. **Use absolute paths** for data directories
3. **Enable log rotation** (already configured)
4. **Validate all inputs** before processing
5. **Monitor logs** regularly
6. **Backup processed data**

### Code Quality

This project follows industry best practices:

- ✅ Type hints throughout
- ✅ Docstrings for all public methods
- ✅ Consistent code style (Black)
- ✅ Error handling everywhere
- ✅ Logging for debugging
- ✅ Modular, reusable code

---

## 🐛 Troubleshooting

### Common Issues

**Issue:** `ModuleNotFoundError: No module named 'pydantic'`  
**Solution:** Install dependencies: `pip install -r requirements.txt`

**Issue:** `FileNotFoundError: data/input not found`  
**Solution:** Create directories: `python -c "from config import settings; settings.create_directories()"`

**Issue:** CSV validation errors  
**Solution:** Check CSV format matches required columns, ensure proper encoding (UTF-8)

**Issue:** Permission denied on Windows  
**Solution:** Run terminal as Administrator or check file permissions

---

## 📚 Additional Resources

### Learning Resources

- [Pydantic Documentation](https://docs.pydantic.dev/)
- [Pandas User Guide](https://pandas.pydata.org/docs/user_guide/index.html)
- [Typer Documentation](https://typer.tiangolo.com/)
- [Web Scraping Best Practices](https://www.scraperapi.com/blog/web-scraping-best-practices/)

### Extending the Project

Want to add custom features? Check these files:

- `models.py` - Add new data fields
- `csv_processor.py` - Customize processing logic
- `scraper.py` - Implement new scrapers
- `main.py` - Add new CLI commands

---

## 👥 Contributing

This is a professional project for company submission. For questions or improvements:

1. Document all changes
2. Follow existing code style
3. Add tests for new features
4. Update this README

---

## 📄 License

MIT License - See LICENSE file for details

---

## 🙏 Acknowledgments

Built with industry-leading open-source tools:

- **Pandas** - Data manipulation
- **Pydantic** - Data validation
- **Typer** - CLI framework
- **Loguru** - Logging
- **Rich** - Beautiful terminal output

---

**Built with ❤️ for real-world deployment**

*For support or questions, check the logs in `logs/prospector.log`*
