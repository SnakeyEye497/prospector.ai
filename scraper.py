"""
Web scraping module for company data collection.

This is a FOUNDATION for future Phase 2 implementation.
Currently provides base structure that can be extended with specific scrapers.

Why this architecture?
- BeautifulSoup: Simple, reliable HTML parsing
- Scrapy: Enterprise-grade scraping for large-scale operations
- Playwright: For JavaScript-heavy sites (headless browser)
- Rate limiting: Prevents IP bans and respects servers
- Retry logic: Handles network failures gracefully
"""

import time
from abc import ABC, abstractmethod
from typing import List, Optional, Dict, Any
from datetime import datetime
from pathlib import Path

import requests
from bs4 import BeautifulSoup
from loguru import logger

from models import Company, ProcessingResult
from config import settings


class BaseScraper(ABC):
    """
    Abstract base class for all scrapers.
    
    This ensures consistent interface across different scraper implementations.
    Implements common functionality like rate limiting, retries, and error handling.
    """
    
    def __init__(self):
        """Initialize scraper with settings."""
        self.user_agent = settings.scraper_user_agent
        self.timeout = settings.scraper_timeout
        self.max_retries = settings.max_retries
        self.delay = settings.scraper_delay
        self.session = requests.Session()
        self.session.headers.update({'User-Agent': self.user_agent})
    
    @abstractmethod
    def scrape(self, url: str) -> Optional[Company]:
        """
        Scrape company data from URL.
        
        Must be implemented by subclasses for specific websites.
        
        Args:
            url: Company website or profile URL
            
        Returns:
            Company object if successful, None otherwise
        """
        pass
    
    def scrape_multiple(self, urls: List[str]) -> ProcessingResult:
        """
        Scrape multiple URLs with rate limiting.
        
        Args:
            urls: List of URLs to scrape
            
        Returns:
            ProcessingResult with statistics
        """
        result = ProcessingResult(total_records=len(urls))
        companies: List[Company] = []
        
        for idx, url in enumerate(urls, 1):
            try:
                logger.info(f"Scraping {idx}/{len(urls)}: {url}")
                
                company = self.scrape(url)
                if company:
                    companies.append(company)
                    result.add_success()
                else:
                    result.add_error(f"Failed to scrape: {url}")
                
                # Rate limiting
                if idx < len(urls):
                    time.sleep(self.delay)
                
            except Exception as e:
                error_msg = f"Error scraping {url}: {str(e)}"
                logger.error(error_msg)
                result.add_error(error_msg)
        
        self._companies = companies
        return result
    
    def _get_page(self, url: str) -> Optional[BeautifulSoup]:
        """
        Fetch and parse HTML page with retry logic.
        
        Args:
            url: URL to fetch
            
        Returns:
            BeautifulSoup object if successful, None otherwise
        """
        for attempt in range(self.max_retries):
            try:
                response = self.session.get(url, timeout=self.timeout)
                response.raise_for_status()
                
                return BeautifulSoup(response.content, 'html.parser')
                
            except requests.RequestException as e:
                logger.warning(f"Attempt {attempt + 1}/{self.max_retries} failed: {e}")
                if attempt < self.max_retries - 1:
                    time.sleep(2 ** attempt)  # Exponential backoff
                else:
                    logger.error(f"Failed to fetch {url} after {self.max_retries} attempts")
                    return None
    
    def get_companies(self) -> List[Company]:
        """Get scraped companies from last operation."""
        return getattr(self, '_companies', [])
    
    def close(self):
        """Close session and cleanup resources."""
        self.session.close()


class GenericWebsiteScraper(BaseScraper):
    """
    Generic scraper that extracts basic company information from any website.
    
    PHASE 2 IMPLEMENTATION - Currently provides basic structure.
    
    Future enhancements:
    - AI-powered content extraction
    - Schema.org parsing for structured data
    - Social media integration
    - Contact form detection
    """
    
    def scrape(self, url: str) -> Optional[Company]:
        """
        Extract basic company info from website.
        
        Current implementation extracts:
        - Company name (from title tag)
        - Website URL
        - Basic metadata
        
        Args:
            url: Company website URL
            
        Returns:
            Company object with extracted data
        """
        soup = self._get_page(url)
        if not soup:
            return None
        
        try:
            # Extract company name from title tag
            title = soup.find('title')
            company_name = title.get_text(strip=True) if title else url
            
            # Basic company object
            company = Company(
                name=company_name,
                website=url,
                source="web_scraper",
                scraped_at=datetime.now(),
                notes="Scraped using GenericWebsiteScraper"
            )
            
            logger.success(f"Scraped company: {company_name}")
            return company
            
        except Exception as e:
            logger.error(f"Error parsing {url}: {e}")
            return None


class LinkedInScraper(BaseScraper):
    """
    LinkedIn company profile scraper.
    
    PLACEHOLDER for Phase 2 - Requires:
    - LinkedIn API credentials (preferred method)
    - OR Playwright for JavaScript rendering
    - Authentication handling
    - Respect robots.txt and LinkedIn's ToS
    """
    
    def scrape(self, url: str) -> Optional[Company]:
        """
        Scrape LinkedIn company profile.
        
        NOTE: This is a placeholder. Real implementation requires
        LinkedIn API access or proper authentication.
        """
        logger.warning("LinkedIn scraper not yet implemented. Use LinkedIn API in Phase 2.")
        return None


class CompanyDatabaseScraper(BaseScraper):
    """
    Scraper for public company databases (e.g., Crunchbase, OpenCorporates).
    
    PLACEHOLDER for Phase 2 - Each database requires specific implementation.
    """
    
    def scrape(self, url: str) -> Optional[Company]:
        """Scrape from company databases."""
        logger.warning("Database scraper not yet implemented. Requires API integration.")
        return None


# Factory function for getting appropriate scraper
def get_scraper(scraper_type: str = "generic") -> BaseScraper:
    """
    Factory function to get appropriate scraper instance.
    
    Args:
        scraper_type: Type of scraper ('generic', 'linkedin', 'database')
        
    Returns:
        Scraper instance
        
    Raises:
        ValueError: If scraper type is unknown
    """
    scrapers = {
        "generic": GenericWebsiteScraper,
        "linkedin": LinkedInScraper,
        "database": CompanyDatabaseScraper,
    }
    
    if scraper_type not in scrapers:
        raise ValueError(f"Unknown scraper type: {scraper_type}")
    
    return scrapers[scraper_type]()
