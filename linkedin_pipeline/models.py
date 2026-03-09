"""
Data models for LinkedIn pipeline
"""

from dataclasses import dataclass
from typing import Optional, List, Dict


@dataclass
class SearchCriteria:
    """Search criteria for finding companies via LinkedIn"""
    
    industry: str
    company_size: Optional[str] = None
    location: Optional[str] = None
    additional_keywords: Optional[List[str]] = None
    funding_stage: Optional[str] = None
    
    def __post_init__(self):
        """Convert additional_keywords to list if string"""
        if isinstance(self.additional_keywords, str):
            self.additional_keywords = [self.additional_keywords]


@dataclass 
class LinkedInCompanyData:
    """Structured data for a LinkedIn company"""
    
    company_name: str
    linkedin_url: str
    website_url: Optional[str] = None
    industry: Optional[str] = None
    company_size: Optional[str] = None
    headquarters: Optional[str] = None
    description: Optional[str] = None
    follower_count: Optional[int] = None
    founded_year: Optional[int] = None
    specialties: Optional[List[str]] = None
    employee_count_range: Optional[str] = None


# For backward compatibility with existing imports
try:
    from .llm_prompt_generator import CompanySearchCriteria
except ImportError:
    from linkedin_pipeline.llm_prompt_generator import CompanySearchCriteria