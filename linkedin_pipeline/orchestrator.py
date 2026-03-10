"""
LinkedIn Pipeline Orchestrator
Coordinates the full LinkedIn-based company discovery flow:
1. Frontend filters → LLM prompt
2. LLM → Company list with LinkedIn URLs
3. LinkedIn URLs → Apify scraper → Company details
4. Company details → Existing crawler pipeline
"""

import os
import json
import asyncio
import time
from typing import Dict, List, Optional, Any
from datetime import datetime

try:
    from .llm_prompt_generator import LLMPromptGenerator, CompanySearchCriteria
    from .models import SearchCriteria
    from .llm_service import LLMService
    from .apify_scraper import ApifyLinkedInScraper
except ImportError:
    # Fallback to absolute imports when relative imports fail
    from linkedin_pipeline.llm_prompt_generator import LLMPromptGenerator, CompanySearchCriteria
    from linkedin_pipeline.models import SearchCriteria
    from linkedin_pipeline.llm_service import LLMService
    from linkedin_pipeline.apify_scraper import ApifyLinkedInScraper, LinkedInCompanyData

class LinkedInPipelineOrchestrator:
    """
    Main orchestrator for LinkedIn-based company discovery
    """
    
    def __init__(self):
        self.prompt_generator = LLMPromptGenerator()
        self.llm_service = LLMService()
        self.linkedin_scraper = ApifyLinkedInScraper()
    
    async def discover_companies(self, frontend_filters: Dict) -> Dict[str, Any]:
        """
        Main pipeline execution
        
        Args:
            frontend_filters: Filters from frontend (AdvancedSearch.js format)
            
        Returns:
            Dictionary with discovered companies and metadata
        """
        
        pipeline_start = time.time()
        
        try:
            print(f"[PIPELINE] Starting LinkedIn company discovery pipeline")
            print(f"[PIPELINE] Frontend filters: {frontend_filters}")
            
            # Step 1: Convert frontend filters to search criteria
            print("\n[PIPELINE] Step 1: Converting frontend filters...")
            search_criteria = self.prompt_generator.convert_frontend_filters(frontend_filters)
            print(f"[PIPELINE] Search criteria: {search_criteria}")
            
            # Step 2: Generate LLM prompt for company discovery
            print("\n[PIPELINE] Step 2: Generating LLM prompt...")
            llm_prompt = self.prompt_generator.generate_company_discovery_prompt(search_criteria)
            print(f"[PIPELINE] Generated prompt ({len(llm_prompt)} chars)")
            
            # Step 3: Get companies with LinkedIn URLs from LLM
            print("\n[PIPELINE] Step 3: Querying LLM for companies...")
            llm_companies = await self.llm_service.generate_companies(llm_prompt)
            print(f"[PIPELINE] LLM returned {len(llm_companies)} companies")
            
            if not llm_companies:
                return {
                    "success": False,
                    "error": "No companies found by LLM",
                    "companies": [],
                    "pipeline_time": time.time() - pipeline_start
                }
            
            # Step 4: Extract LinkedIn URLs
            linkedin_urls = [comp["linkedin_url"] for comp in llm_companies if comp.get("linkedin_url")]
            print(f"[PIPELINE] Extracted {len(linkedin_urls)} LinkedIn URLs")
            
            # Debug: Log sample URLs
            if linkedin_urls:
                print(f"[PIPELINE] Sample URLs: {linkedin_urls[:3]}" + (f" (+{len(linkedin_urls)-3} more)" if len(linkedin_urls) > 3 else ""))
                
                # Check URL validity
                invalid_urls = [url for url in linkedin_urls if not url.startswith("https://www.linkedin.com/company/")]
                if invalid_urls:
                    print(f"[PIPELINE] Warning: Found {len(invalid_urls)} potentially invalid URLs")
                    print(f"[PIPELINE] Invalid URL examples: {invalid_urls[:3]}")
            
            if not linkedin_urls:
                return {
                    "success": False,
                    "error": "No valid LinkedIn URLs extracted from LLM response",
                    "companies": [],
                    "pipeline_time": time.time() - pipeline_start
                }
            
            # Step 5: Scrape LinkedIn data using Apify
            print("\n[PIPELINE] Step 5: Scraping LinkedIn data via Apify...")
            linkedin_data = await self.linkedin_scraper.scrape_companies(linkedin_urls)
            print(f"[PIPELINE] Scraped data for {len(linkedin_data)} companies")
            
            # Debug: Check if we lost companies during scraping
            if len(linkedin_data) < len(linkedin_urls):
                print(f"[PIPELINE] WARNING: Lost {len(linkedin_urls) - len(linkedin_data)} companies during Apify scraping")
                print(f"[PIPELINE] Success rate: {len(linkedin_data)}/{len(linkedin_urls)} ({len(linkedin_data)/len(linkedin_urls)*100:.1f}%)")
            
            if not linkedin_data:
                return {
                    "success": False, 
                    "error": "No data retrieved from Apify scraping",
                    "companies": [],
                    "pipeline_time": time.time() - pipeline_start
                }
            
            # Step 6: Convert to crawler format
            print("\n[PIPELINE] Step 6: Converting to crawler format...")
            crawler_companies = self.linkedin_scraper.convert_to_crawler_format(linkedin_data)
            
            # Step 7: Enhance with LLM suggestions
            enhanced_companies = self._enhance_with_llm_data(crawler_companies, llm_companies)
            
            # Step 8: Apply strict post-processing filters
            print(f"\n[PIPELINE] Step 8: Applying strict post-processing filters...")
            filtered_companies = self._apply_strict_filters(enhanced_companies, search_criteria)
            print(f"[PIPELINE] Filtered from {len(enhanced_companies)} to {len(filtered_companies)} companies")
            
            pipeline_time = time.time() - pipeline_start
            
            result = {
                "success": True,
                "pipeline_time": pipeline_time,
                "companies_found": len(filtered_companies),
                "companies": filtered_companies,
                "metadata": {
                    "llm_companies_generated": len(llm_companies),
                    "linkedin_urls_found": len(linkedin_urls),
                    "linkedin_data_scraped": len(linkedin_data),
                    "companies_before_filtering": len(enhanced_companies),
                    "companies_after_filtering": len(filtered_companies),
                    "search_criteria": search_criteria.__dict__,
                    "timestamp": datetime.now().isoformat()
                }
            }
            
            print(f"\n[PIPELINE] Pipeline completed in {pipeline_time:.2f} seconds")
            print(f"[PIPELINE] Found {len(enhanced_companies)} companies ready for crawler")
            
            return result
            
        except Exception as e:
            print(f"[PIPELINE] Pipeline error: {e}")
            return {
                "success": False,
                "error": str(e),
                "companies": [],
                "pipeline_time": time.time() - pipeline_start
            }
    
    def _enhance_with_llm_data(self, crawler_companies: List[Dict], llm_companies: List[Dict]) -> List[Dict]:
        """
        Enhance crawler company data with additional LLM insights
        """
        
        # Create lookup for LLM data by LinkedIn URL
        llm_lookup = {comp["linkedin_url"]: comp for comp in llm_companies}
        
        enhanced_companies = []
        
        for crawler_comp in crawler_companies:
            linkedin_url = crawler_comp.get("linkedin_profile", "")
            
            # Find matching LLM data
            llm_data = llm_lookup.get(linkedin_url, {})
            
            # Enhance with LLM insights
            enhanced_comp = crawler_comp.copy()
            
            # Add LLM-provided metadata
            if llm_data:
                enhanced_comp.update({
                    "llm_industry": llm_data.get("industry"),
                    "llm_description": llm_data.get("brief_description"),
                    "llm_employee_range": llm_data.get("employee_range"),
                    "llm_headquarters": llm_data.get("headquarters")
                })
            
            # Add discovery metadata
            enhanced_comp.update({
                "discovery_method": "linkedin_pipeline",
                "discovery_timestamp": datetime.now().isoformat(),
                "data_sources": ["llm_discovery", "linkedin_apify", "website_url"]
            })
            
            enhanced_companies.append(enhanced_comp)
        
        return enhanced_companies
    
    def _apply_strict_filters(self, companies: List[Dict], criteria: CompanySearchCriteria) -> List[Dict]:
        """
        Apply strict post-processing filters to ensure companies meet ALL criteria
        """
        filtered_companies = []
        
        for company in companies:
            # Extract location information 
            location = (company.get("location") or "").lower()
            llm_headquarters = (company.get("llm_headquarters") or "").lower()
            company_name = company.get("name", "Unknown")
            
            # Check target countries filter
            if criteria.target_countries:
                country_match = False
                for target_country in criteria.target_countries:
                    target_lower = target_country.lower()
                    if (target_lower in location or 
                        target_lower in llm_headquarters or
                        any(target_lower in loc for loc in [location, llm_headquarters])):
                        country_match = True
                        break
                
                if not country_match:
                    print(f"[FILTER] Rejecting {company_name}: location '{location}' not in target countries {criteria.target_countries}")
                    continue
            
            # Check excluded countries filter
            if criteria.excluded_countries:
                country_excluded = False
                for excluded_country in criteria.excluded_countries:
                    excluded_lower = excluded_country.lower()
                    if (excluded_lower in location or 
                        excluded_lower in llm_headquarters):
                        country_excluded = True
                        break
                
                if country_excluded:
                    print(f"[FILTER] Rejecting {company_name}: location '{location}' in excluded countries {criteria.excluded_countries}")
                    continue
            
            # Check employee count filters
            employee_count_str = (company.get("employee_count") or "").lower()
            if criteria.min_employee_size or criteria.max_employee_size:
                # Parse employee count from various formats
                employee_count = self._parse_employee_count(employee_count_str)
                
                if employee_count is not None:
                    if criteria.min_employee_size and employee_count < criteria.min_employee_size:
                        print(f"[FILTER] Rejecting {company_name}: {employee_count} employees below minimum {criteria.min_employee_size}")
                        continue
                    
                    if criteria.max_employee_size and employee_count > criteria.max_employee_size:
                        print(f"[FILTER] Rejecting {company_name}: {employee_count} employees above maximum {criteria.max_employee_size}")
                        continue
            
            # Company passed all filters
            print(f"[FILTER] Accepting {company_name}: meets all criteria")
            filtered_companies.append(company)
        
        return filtered_companies
    
    def _parse_employee_count(self, employee_str: str) -> Optional[int]:
        """
        Parse employee count from various string formats
        Returns the lower bound of the range for filtering
        """
        if not employee_str:
            return None
        
        import re
        
        # Handle ranges like "51-200", "201-500", etc.
        range_match = re.search(r'(\d+)-(\d+)', employee_str)
        if range_match:
            return int(range_match.group(1))  # Return lower bound
        
        # Handle single numbers
        number_match = re.search(r'(\d+)', employee_str)
        if number_match:
            return int(number_match.group(1))
        
        # Handle text descriptions
        if '2-10' in employee_str:
            return 2
        elif '11-50' in employee_str:
            return 11
        elif '51-200' in employee_str:
            return 51
        elif '201-500' in employee_str:
            return 201
        elif '501-1000' in employee_str:
            return 501
        elif '1001-5000' in employee_str:
            return 1001
        elif '5001+' in employee_str:
            return 5001
        
        return None
    
    async def test_pipeline(self) -> None:
        """
        Test the pipeline with sample data
        """
        
        # Sample frontend filters
        test_filters = {
            "incIndustries": "Technology, Software",
            "reqKeywords": "AI, Machine Learning",
            "targetCountries": "India, Singapore",
            "minEmployees": 50,
            "maxEmployees": 500,
            "maxResults": 5
        }
        
        print("Testing LinkedIn Pipeline with sample filters:")
        print(json.dumps(test_filters, indent=2))
        
        result = await self.discover_companies(test_filters)
        
        print("\n" + "="*80)
        print("PIPELINE TEST RESULTS")
        print("="*80)
        print(json.dumps(result, indent=2))
        
        if result["success"]:
            print(f"\n✅ Pipeline successful!")
            print(f"⏱️  Time: {result['pipeline_time']:.2f} seconds")
            print(f"🏢 Companies found: {result['companies_found']}")
            
            print("\nSample companies:")
            for i, company in enumerate(result["companies"][:3]):
                print(f"\n{i+1}. {company['company_name']}")
                print(f"   🌐 Website: {company['link']}")
                print(f"   💼 LinkedIn: {company['linkedin_profile']}")
                print(f"   🏭 Industry: {company.get('industry', 'N/A')}")
                print(f"   📍 Location: {company.get('detected_location', 'N/A')}")
        else:
            print(f"\n❌ Pipeline failed: {result['error']}")

# Integration function for existing unified API
async def linkedin_company_discovery(frontend_filters: Dict) -> List[Dict]:
    """
    Integration function for unified_api.py
    Replaces SERP API call with LinkedIn pipeline
    
    Args:
        frontend_filters: Raw frontend filters
        
    Returns:
        List of companies in format expected by existing crawler
    """
    
    orchestrator = LinkedInPipelineOrchestrator()
    result = await orchestrator.discover_companies(frontend_filters)
    
    if result["success"]:
        return result["companies"]
    else:
        print(f"[LINKEDIN_PIPELINE] Failed: {result['error']}")
        return []

# Command-line testing
if __name__ == "__main__":
    async def main():
        orchestrator = LinkedInPipelineOrchestrator()
        await orchestrator.test_pipeline()
    
    asyncio.run(main())