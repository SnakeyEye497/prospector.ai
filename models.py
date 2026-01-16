"""
Core data models for company information.

Why Pydantic?
- Automatic data validation (ensures data quality)
- Type safety (catches errors early)
- JSON serialization built-in
- Great error messages for invalid data
- Used by major companies (Uber, Microsoft, etc.)
"""

from datetime import datetime
from enum import Enum
from typing import Optional
from pydantic import BaseModel, Field, HttpUrl, field_validator, ConfigDict
import validators


class IndustryType(str, Enum):
    """Predefined industry categories for standardization."""
    TECHNOLOGY = "Technology"
    FINANCE = "Finance"
    HEALTHCARE = "Healthcare"
    RETAIL = "Retail"
    MANUFACTURING = "Manufacturing"
    EDUCATION = "Education"
    REAL_ESTATE = "Real Estate"
    CONSULTING = "Consulting"
    OTHER = "Other"


class CompanySize(str, Enum):
    """Company size categories based on employee count."""
    STARTUP = "1-10"
    SMALL = "11-50"
    MEDIUM = "51-200"
    LARGE = "201-1000"
    ENTERPRISE = "1000+"


class Company(BaseModel):
    """
    Comprehensive company data model with validation.
    
    This model ensures all company data is validated before processing,
    preventing data quality issues downstream.
    """
    
    model_config = ConfigDict(
        str_strip_whitespace=True,  # Auto-trim whitespace
        use_enum_values=True,        # Use enum values not names
    )
    
    # Required Fields
    name: str = Field(..., min_length=1, max_length=200, description="Company name")
    
    # Optional Fields with Validation
    website: Optional[str] = Field(None, description="Company website URL")
    email: Optional[str] = Field(None, description="Contact email")
    phone: Optional[str] = Field(None, description="Contact phone number")
    
    industry: Optional[IndustryType] = Field(None, description="Industry category")
    company_size: Optional[CompanySize] = Field(None, description="Company size by employees")
    
    # Location
    address: Optional[str] = Field(None, max_length=500, description="Physical address")
    city: Optional[str] = Field(None, max_length=100, description="City")
    state: Optional[str] = Field(None, max_length=100, description="State/Province")
    country: Optional[str] = Field(None, max_length=100, description="Country")
    postal_code: Optional[str] = Field(None, max_length=20, description="Postal/ZIP code")
    
    # Additional Info
    description: Optional[str] = Field(None, max_length=2000, description="Company description")
    founded_year: Optional[int] = Field(None, ge=1800, le=2026, description="Year founded")
    revenue: Optional[str] = Field(None, description="Annual revenue")
    
    # Metadata
    source: str = Field(default="csv", description="Data source (csv, web, api)")
    scraped_at: Optional[datetime] = Field(None, description="When data was collected")
    notes: Optional[str] = Field(None, description="Additional notes")
    
    @field_validator("website")
    @classmethod
    def validate_website(cls, v: Optional[str]) -> Optional[str]:
        """Validate website URL format."""
        if v is None or v == "":
            return None
        
        # Add protocol if missing
        if not v.startswith(("http://", "https://")):
            v = f"https://{v}"
        
        # Validate URL format
        if not validators.url(v):
            raise ValueError(f"Invalid website URL: {v}")
        
        return v
    
    @field_validator("email")
    @classmethod
    def validate_email(cls, v: Optional[str]) -> Optional[str]:
        """Validate email format."""
        if v is None or v == "":
            return None
        
        if not validators.email(v):
            raise ValueError(f"Invalid email format: {v}")
        
        return v.lower()
    
    @field_validator("name")
    @classmethod
    def validate_name(cls, v: str) -> str:
        """Ensure company name is not empty after stripping."""
        if not v or not v.strip():
            raise ValueError("Company name cannot be empty")
        return v.strip()
    
    def to_dict(self) -> dict:
        """Convert model to dictionary for CSV export."""
        return self.model_dump(mode="json", exclude_none=False)


class ProcessingResult(BaseModel):
    """
    Result of processing operations with statistics.
    Useful for providing feedback to users.
    """
    total_records: int = 0
    successful: int = 0
    failed: int = 0
    errors: list[str] = Field(default_factory=list)
    
    @property
    def success_rate(self) -> float:
        """Calculate success percentage."""
        if self.total_records == 0:
            return 0.0
        return (self.successful / self.total_records) * 100
    
    def add_error(self, error: str) -> None:
        """Add an error message."""
        self.errors.append(error)
        self.failed += 1
    
    def add_success(self) -> None:
        """Increment successful count."""
        self.successful += 1
    
    def summary(self) -> str:
        """Generate a human-readable summary."""
        return (
            f"Processing Summary:\n"
            f"  Total: {self.total_records}\n"
            f"  Successful: {self.successful}\n"
            f"  Failed: {self.failed}\n"
            f"  Success Rate: {self.success_rate:.1f}%"
        )
