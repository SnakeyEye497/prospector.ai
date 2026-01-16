# Quick Start Guide - Prospector

## 🎯 5-Minute Setup

### Step 1: Install Python Dependencies

```bash
# Navigate to project directory
cd prospector

# Create virtual environment
python -m venv venv

# Activate virtual environment
# Windows:
venv\Scripts\activate
# macOS/Linux:
source venv/bin/activate

# Install all dependencies
pip install -r requirements.txt
```

### Step 2: Initialize Environment

```bash
# Copy environment template
copy .env.example .env  # Windows
# OR
cp .env.example .env    # macOS/Linux

# Create data directories
python -c "from config import settings; settings.create_directories()"
```

### Step 3: Test the Application

```bash
# View application info
python main.py info

# Create sample data
python main.py create-sample

# Validate the sample data
python main.py validate data/input/sample_companies.csv

# Process and save results
python main.py process data/input/sample_companies.csv
```

## 📊 Working with Your Own Data

### Option 1: Prepare CSV File

Create a CSV file with at least a `name` column:

```csv
name,website,email,industry,city,country
TechCorp,https://techcorp.com,info@techcorp.com,Technology,San Francisco,USA
HealthCo,https://healthco.com,contact@healthco.com,Healthcare,Boston,USA
```

Save to `data/input/my_companies.csv`

### Option 2: Use the Sample

The sample file includes:
- TechCorp Solutions (Technology)
- HealthPlus Medical (Healthcare)
- Green Finance Group (Finance)

### Process Your Data

```bash
# Validate data quality
python main.py validate data/input/my_companies.csv --show-errors

# Clean and save valid records
python main.py validate data/input/my_companies.csv --output data/output/clean.csv

# Full processing with auto-timestamped output
python main.py process data/input/my_companies.csv
```

## 🔍 Understanding Output

### Validation Output

```
Processing Results
┌────────────────┬───────┐
│ Metric         │ Value │
├────────────────┼───────┤
│ Total Records  │ 100   │
│ Successful     │ 95    │
│ Failed         │ 5     │
│ Success Rate   │ 95.0% │
└────────────────┴───────┘
```

### Error Messages

Errors are detailed and actionable:
- `Row 5: Invalid email format: notanemail`
- `Row 12: Company name cannot be empty`
- `Row 23: Invalid website URL: ht!tp://bad-url`

## 📁 File Locations

After processing, find your files in:

- **Input**: `data/input/` - Place your CSV files here
- **Output**: `data/output/` - Processed files saved here
- **Logs**: `logs/prospector.log` - Detailed operation logs

## 🚀 Next Steps

1. **Phase 1 (Current)**: Master CSV processing
2. **Phase 2 (Future)**: Implement web scraping
   - LinkedIn scraping
   - Company database integration
   - Real-time data enrichment

## 💡 Tips

- Always validate before processing
- Check logs if something goes wrong
- Use `--help` on any command for details
- Start with small datasets for testing

## 📞 Need Help?

Check the main README.md for:
- Detailed command reference
- CSV format specifications
- Troubleshooting guide
- Advanced configuration
