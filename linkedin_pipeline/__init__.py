"""
LinkedIn Pipeline Module
AI-powered company discovery using LLM + LinkedIn + Apify
"""

__version__ = "1.0.0"

try:
    from .orchestrator import LinkedInPipelineOrchestrator, linkedin_company_discovery
    from .llm_prompt_generator import LLMPromptGenerator, CompanySearchCriteria
    from .llm_service import LLMService  
    from .apify_scraper import ApifyLinkedInScraper, LinkedInCompanyData
except ImportError:
    # Fallback to absolute imports when relative imports fail
    from linkedin_pipeline.orchestrator import LinkedInPipelineOrchestrator, linkedin_company_discovery
    from linkedin_pipeline.llm_prompt_generator import LLMPromptGenerator, CompanySearchCriteria
    from linkedin_pipeline.llm_service import LLMService  
    from linkedin_pipeline.apify_scraper import ApifyLinkedInScraper, LinkedInCompanyData

__all__ = [
    "LinkedInPipelineOrchestrator",
    "linkedin_company_discovery", 
    "LLMPromptGenerator",
    "CompanySearchCriteria",
    "LLMService",
    "ApifyLinkedInScraper", 
    "LinkedInCompanyData"
]