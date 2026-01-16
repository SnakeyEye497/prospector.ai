"""
Unit tests for CSV processor.

Run with: pytest tests/
"""

import pytest
from pathlib import Path
import pandas as pd
from csv_processor import CSVProcessor
from models import Company


class TestCSVProcessor:
    """Test CSV processor functionality."""
    
    @pytest.fixture
    def processor(self):
        """Create CSV processor instance."""
        return CSVProcessor()
    
    @pytest.fixture
    def sample_csv(self, tmp_path):
        """Create sample CSV file for testing."""
        csv_file = tmp_path / "test_companies.csv"
        data = pd.DataFrame([
            {"name": "Company A", "website": "https://companya.com", "email": "info@companya.com"},
            {"name": "Company B", "website": "https://companyb.com", "industry": "Technology"},
            {"name": "Company C", "city": "San Francisco", "country": "USA"},
        ])
        data.to_csv(csv_file, index=False)
        return csv_file
    
    def test_read_valid_csv(self, processor, sample_csv):
        """Test reading valid CSV file."""
        result = processor.read_csv(sample_csv)
        assert result.total_records == 3
        assert result.successful == 3
        assert result.failed == 0
    
    def test_get_companies(self, processor, sample_csv):
        """Test retrieving processed companies."""
        processor.read_csv(sample_csv)
        companies = processor.get_companies()
        assert len(companies) == 3
        assert all(isinstance(c, Company) for c in companies)
    
    def test_write_csv(self, processor, tmp_path):
        """Test writing companies to CSV."""
        companies = [
            Company(name="Test 1", website="https://test1.com"),
            Company(name="Test 2", email="info@test2.com"),
        ]
        output_file = tmp_path / "output.csv"
        result = processor.write_csv(companies, output_file)
        
        assert result.successful == 2
        assert output_file.exists()
        
        # Verify content
        df = pd.read_csv(output_file)
        assert len(df) == 2
        assert "name" in df.columns
    
    def test_column_normalization(self, processor, tmp_path):
        """Test automatic column name normalization."""
        csv_file = tmp_path / "test.csv"
        data = pd.DataFrame([
            {"Company Name": "Test Corp", "Website URL": "https://test.com"},
        ])
        data.to_csv(csv_file, index=False)
        
        result = processor.read_csv(csv_file)
        assert result.successful == 1
        companies = processor.get_companies()
        assert companies[0].name == "Test Corp"


if __name__ == "__main__":
    pytest.main([__file__, "-v"])
