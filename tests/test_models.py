"""
Unit tests for Company model and validation.

Run with: pytest tests/
"""

import pytest
from datetime import datetime
from models import Company, IndustryType, CompanySize, ProcessingResult


class TestCompanyModel:
    """Test Company model validation."""
    
    def test_valid_company_minimal(self):
        """Test creating company with minimum required fields."""
        company = Company(name="Test Corp")
        assert company.name == "Test Corp"
        assert company.source == "csv"
    
    def test_valid_company_full(self):
        """Test creating company with all fields."""
        company = Company(
            name="TechCorp",
            website="https://techcorp.com",
            email="info@techcorp.com",
            phone="+1-555-0123",
            industry=IndustryType.TECHNOLOGY,
            company_size=CompanySize.MEDIUM,
            city="San Francisco",
            state="CA",
            country="USA",
            founded_year=2015,
        )
        assert company.name == "TechCorp"
        assert company.industry == "Technology"
    
    def test_website_validation_adds_https(self):
        """Test website URL auto-adds https://"""
        company = Company(name="Test", website="example.com")
        assert company.website == "https://example.com"
    
    def test_email_validation(self):
        """Test email validation."""
        company = Company(name="Test", email="info@example.com")
        assert company.email == "info@example.com"
    
    def test_invalid_email(self):
        """Test invalid email raises error."""
        with pytest.raises(ValueError, match="Invalid email"):
            Company(name="Test", email="notanemail")
    
    def test_invalid_website(self):
        """Test invalid website raises error."""
        with pytest.raises(ValueError, match="Invalid website"):
            Company(name="Test", website="ht!tp://invalid")
    
    def test_empty_name_fails(self):
        """Test empty name raises error."""
        with pytest.raises(Exception):  # Pydantic raises ValidationError for empty string
            Company(name="")
    
    def test_founded_year_validation(self):
        """Test founded year range validation."""
        # Valid year
        company = Company(name="Test", founded_year=2020)
        assert company.founded_year == 2020
        
        # Invalid year (too old)
        with pytest.raises(ValueError):
            Company(name="Test", founded_year=1500)
    
    def test_whitespace_trimming(self):
        """Test automatic whitespace trimming."""
        company = Company(name="  Test Corp  ")
        assert company.name == "Test Corp"


class TestProcessingResult:
    """Test ProcessingResult statistics."""
    
    def test_initial_result(self):
        """Test initial empty result."""
        result = ProcessingResult()
        assert result.total_records == 0
        assert result.successful == 0
        assert result.failed == 0
        assert result.success_rate == 0.0
    
    def test_add_success(self):
        """Test adding successful records."""
        result = ProcessingResult(total_records=10)
        result.add_success()
        result.add_success()
        assert result.successful == 2
        assert result.success_rate == 20.0
    
    def test_add_error(self):
        """Test adding errors."""
        result = ProcessingResult(total_records=10)
        result.add_error("Test error")
        assert result.failed == 1
        assert len(result.errors) == 1
        assert "Test error" in result.errors
    
    def test_success_rate_calculation(self):
        """Test success rate calculation."""
        result = ProcessingResult(total_records=100)
        for _ in range(75):
            result.add_success()
        assert result.success_rate == 75.0


if __name__ == "__main__":
    pytest.main([__file__, "-v"])
