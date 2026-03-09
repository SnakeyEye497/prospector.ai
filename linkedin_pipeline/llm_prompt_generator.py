"""
LLM Prompt Generator for LinkedIn Company Discovery
Converts frontend filters into smart prompts for LLM to find companies with LinkedIn URLs
"""

import json
from typing import Dict, List, Optional
from dataclasses import dataclass
from datetime import datetime

@dataclass
class CompanySearchCriteria:
    """Structured representation of search criteria from frontend"""
    included_industries: List[str] = None
    excluded_industries: List[str] = None
    required_keywords: List[str] = None
    excluded_keywords: List[str] = None
    min_employee_size: Optional[str] = None
    max_employee_size: Optional[str] = None
    target_countries: List[str] = None
    excluded_countries: List[str] = None
    required_certifications: List[str] = None
    required_product_categories: List[str] = None
    max_results: int = 20

class LLMPromptGenerator:
    """
    Generates intelligent prompts for LLM to find companies matching criteria
    with their LinkedIn URLs
    """
    
    @staticmethod
    def generate_company_discovery_prompt(criteria: CompanySearchCriteria) -> str:
        """
        Generate a comprehensive prompt for LLM to find companies with LinkedIn URLs
        """
        
        # Current date for context
        current_date = datetime.now().strftime("%B %Y")
        
        # Build the prompt components
        prompt_parts = []
        
        # System prompt
        prompt_parts.append(f"""
You are an expert business intelligence assistant specializing in precise company discovery and market research.
Your task is to find real, active companies that EXACTLY match ALL the specified criteria below.

Current Date: {current_date}

**CRITICAL REQUIREMENTS:**
1. Only suggest REAL, ACTIVE companies that exist as of {current_date}
2. Each company MUST EXACTLY match ALL criteria listed below - NO exceptions
3. Each company MUST have a valid LinkedIn company page
4. Provide the EXACT LinkedIn URL in format: https://www.linkedin.com/company/[company-handle]/
5. Focus on companies that are currently operating and publicly visible
6. Avoid startups that may have shut down or companies with inactive LinkedIn pages
7. STRICTLY ADHERE to geographic, industry, and size constraints

**FILTERING IMPORTANCE:**
The user has provided specific filters. Companies that do NOT match ALL criteria should be REJECTED.
Do not include "close matches" or "similar" companies - only exact matches.

**OUTPUT FORMAT:**
Return ONLY a JSON array with exactly {criteria.max_results} companies. Each company should have:
```json
{{
  "company_name": "Exact company name",
  "linkedin_url": "https://www.linkedin.com/company/company-handle/",
  "industry": "Primary industry/sector",
  "headquarters": "City, Country",
  "employee_range": "1-50, 51-200, 201-500, 501-1000, 1001-5000, 5001+",
  "brief_description": "One-line description of what they do"
}}
```

**MANDATORY SEARCH CRITERIA (ALL MUST BE MET):**
""")
        
        # Add inclusion criteria
        if criteria.included_industries:
            industries_text = ", ".join(criteria.included_industries)
            prompt_parts.append(f"✅ MUST be in industries: {industries_text} - REJECT companies from other industries")
        
        if criteria.required_keywords:
            keywords_text = ", ".join(criteria.required_keywords)
            prompt_parts.append(f"✅ MUST have keywords/focus areas: {keywords_text} - REJECT companies without these focus areas")
        
        if criteria.required_product_categories:
            products_text = ", ".join(criteria.required_product_categories)
            prompt_parts.append(f"✅ MUST offer products/services in: {products_text} - REJECT companies in other domains")
        
        if criteria.required_certifications:
            certs_text = ", ".join(criteria.required_certifications)
            prompt_parts.append(f"✅ MUST have certifications: {certs_text} - REJECT non-certified companies")
        
        if criteria.target_countries:
            countries_text = ", ".join(criteria.target_countries)
            prompt_parts.append(f"✅ MUST be based in countries: {countries_text} - REJECT companies from other countries")
        
        # Add size criteria
        if criteria.min_employee_size or criteria.max_employee_size:
            size_text = "Employee count MUST be "
            if criteria.min_employee_size and criteria.max_employee_size:
                size_text += f"between {criteria.min_employee_size} and {criteria.max_employee_size} employees"
            elif criteria.min_employee_size:
                size_text += f"at least {criteria.min_employee_size} employees"
            elif criteria.max_employee_size:
                size_text += f"at most {criteria.max_employee_size} employees"
            prompt_parts.append(f"✅ {size_text} - REJECT companies outside this range")
        
        # Add exclusion criteria
        if criteria.excluded_industries:
            ex_industries_text = ", ".join(criteria.excluded_industries)
            prompt_parts.append(f"❌ MUST NOT be in industries: {ex_industries_text}")
        
        if criteria.excluded_keywords:
            ex_keywords_text = ", ".join(criteria.excluded_keywords)
            prompt_parts.append(f"❌ MUST NOT have keywords: {ex_keywords_text}")
        
        if criteria.excluded_countries:
            ex_countries_text = ", ".join(criteria.excluded_countries)
            prompt_parts.append(f"❌ MUST NOT be in countries: {ex_countries_text}")
        
        # Final instructions
        prompt_parts.append(f"""

**CRITICAL QUALITY GUIDELINES:**
- Only include companies that EXACTLY match ALL criteria above
- NO partial matches or "close enough" companies
- Prioritize well-established companies with strong online presence
- Include a mix of company sizes within the EXACT specified range
- Verify LinkedIn URLs follow the exact format: https://www.linkedin.com/company/[handle]/
- Ensure strict geographic compliance - companies MUST be in specified countries only
- Double-check industry classification - companies MUST be in specified industries
- Verify employee count is within the exact specified range

**VERIFICATION CHECKLIST:**
Before including each company, verify:
□ Industry exactly matches inclusion criteria
□ Geographic location exactly matches target countries  
□ Employee count is within specified range
□ Keywords/focus areas are present in company description
□ LinkedIn URL is valid and accessible
□ Company is currently active and operating

**IMPORTANT:** Return ONLY the JSON array, no additional text or explanations.
If you cannot find {criteria.max_results} companies that meet ALL criteria, return fewer companies rather than including partial matches.
""")
        
        return "\n".join(prompt_parts)
    
    @staticmethod
    def generate_linkedin_verification_prompt(companies: List[Dict]) -> str:
        """
        Generate prompt to verify and clean LinkedIn URLs from LLM response
        """
        
        companies_text = json.dumps(companies, indent=2)
        
        return f"""
You are a LinkedIn URL verification assistant. Your task is to verify and correct LinkedIn company URLs.

**INPUT COMPANIES:**
{companies_text}

**TASKS:**
1. Verify each LinkedIn URL follows the correct format: https://www.linkedin.com/company/[company-handle]/
2. Fix any malformed URLs (remove extra slashes, correct domains, etc.)
3. Ensure company handles are likely to be real (no special characters, reasonable length)
4. Remove any companies with obviously fake or placeholder LinkedIn URLs

**OUTPUT FORMAT:**
Return ONLY the verified JSON array with the same structure, but with corrected LinkedIn URLs.
Remove any companies that you cannot verify or fix.

**IMPORTANT:** Return ONLY the JSON array, no additional text.
"""

    @staticmethod 
    def convert_frontend_filters(frontend_filters: Dict) -> CompanySearchCriteria:
        """
        Convert frontend filter format to CompanySearchCriteria
        """
        
        def parse_comma_separated(value: str) -> List[str]:
            if not value or not value.strip():
                return []
            return [item.strip() for item in value.split(",") if item.strip()]
        
        return CompanySearchCriteria(
            included_industries=parse_comma_separated(frontend_filters.get("incIndustries", "")),
            excluded_industries=parse_comma_separated(frontend_filters.get("excIndustries", "")),
            required_keywords=parse_comma_separated(frontend_filters.get("reqKeywords", "")),
            excluded_keywords=parse_comma_separated(frontend_filters.get("excKeywords", "")),
            min_employee_size=frontend_filters.get("minEmployees"),
            max_employee_size=frontend_filters.get("maxEmployees"),
            target_countries=parse_comma_separated(frontend_filters.get("targetCountries", "")),
            excluded_countries=parse_comma_separated(frontend_filters.get("excCountries", "")),
            required_certifications=parse_comma_separated(frontend_filters.get("certifications", "")),
            required_product_categories=parse_comma_separated(frontend_filters.get("productCategories", "")),
            max_results=frontend_filters.get("maxResults", 20)
        )

# Example usage and testing
if __name__ == "__main__":
    # Test with sample criteria
    sample_criteria = CompanySearchCriteria(
        included_industries=["Technology", "Software"],
        required_keywords=["AI", "Machine Learning"],
        target_countries=["India", "Singapore"],
        min_employee_size="50",
        max_employee_size="500",
        excluded_industries=["Gaming"],
        max_results=10
    )
    
    generator = LLMPromptGenerator()
    prompt = generator.generate_company_discovery_prompt(sample_criteria)
    
    print("Generated Prompt:")
    print("=" * 80)
    print(prompt)