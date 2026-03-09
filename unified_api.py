"""
Unified API Orchestrator for Prospector.ai
Integrates: Frontend Filters → SERP API → Scraper → LLM → Structured Results

Pipeline:
1. Accept frontend search filters
2. Call SERP API to find companies
3. Extract company URLs from SERP results
4. Send URLs to scraper for raw data extraction
5. Process raw data with LLM for meaningful insights
6. Return structured table-like data for frontend display
"""

from fastapi import FastAPI, HTTPException, BackgroundTasks
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel
from typing import List, Dict, Optional, Any
import requests
import httpx
import json
import asyncio
import uvicorn
import os
import sys
from datetime import datetime
import uuid
from dotenv import load_dotenv

# Add LinkedIn pipeline to path
sys.path.append(os.path.join(os.path.dirname(__file__), "linkedin_pipeline"))

# Load environment variables from .env file
load_dotenv()

# Import LinkedIn pipeline (after path setup)
try:
    import sys
    import os
    # Add the current directory to Python path for absolute imports
    current_dir = os.path.dirname(os.path.abspath(__file__))
    if current_dir not in sys.path:
        sys.path.insert(0, current_dir)
    
    from linkedin_pipeline.orchestrator import LinkedInPipelineOrchestrator
    LINKEDIN_PIPELINE_AVAILABLE = True
    print("[UNIFIED] LinkedIn pipeline loaded successfully")
except ImportError as e:
    print(f"[UNIFIED] LinkedIn pipeline not available: {e}")
    import traceback
    traceback.print_exc()
    LINKEDIN_PIPELINE_AVAILABLE = False

app = FastAPI(title="Prospector.ai - Unified API", version="1.0.0")

# Add CORS middleware for frontend integration
app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:3000", "http://127.0.0.1:3000"],  # Next.js default
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Service URLs - matching your .env.example
SERP_API_URL = "http://127.0.0.1:8002"  # SERP API demo
SCRAPER_API_URL = "http://127.0.0.1:8001/scrape"  # Crawler service  
ORCHESTRATOR_API_URL = "http://127.0.0.1:8100/analyze_sites"  # Analysis orchestrator
INSIGHTER_API_URL = "http://127.0.0.1:8000/api/v1/analyze_scraped"  # LLM analysis
OLLAMA_API_URL = os.getenv("OLLAMA_API_URL", "http://127.0.0.1:11434")  # Ollama local LLM

# LLM settings from environment
OPENAI_API_KEY = os.getenv("OPENAI_API_KEY")
GROQ_API_KEY = os.getenv("GROQ_API_KEY")
GEMINI_API_KEY = os.getenv("GEMINI_API_KEY")
OLLAMA_MODEL = os.getenv("OLLAMA_MODEL", "llama3.2")  # Default Ollama model
LLM_MODEL = os.getenv("LLM_MODEL", "gpt-4o")  # Default to GPT-4o

class SearchFilters(BaseModel):
    """Frontend filters matching AdvancedSearch.js"""
    company: Optional[str] = None
    incIndustries: Optional[str] = None  # included_industries
    excIndustries: Optional[str] = None  # excluded_industries  
    reqKeywords: Optional[str] = None    # required_keywords
    excKeywords: Optional[str] = None    # excluded_keywords
    minEmployees: Optional[int] = None   # min_employee_size
    maxEmployees: Optional[int] = None   # max_employee_size
    targetCountries: Optional[str] = None # target_countries
    excCountries: Optional[str] = None   # excluded_countries
    certifications: Optional[str] = None # required_certifications
    productCategories: Optional[str] = None # required_product_categories
    
    # Search settings
    maxResults: Optional[int] = 20
    language: Optional[str] = "en"

class CompanyResult(BaseModel):
    """Structured company data for frontend table"""
    id: str
    company_name: str
    domain: str
    website_url: str
    industry: Optional[str] = None
    employee_count: Optional[str] = None
    location: Optional[str] = None
    description: Optional[str] = None
    
    # Contact information
    emails: List[str] = []
    phones: List[str] = []
    social_media: Dict[str, str] = {}
    
    # Business insights from LLM
    business_model: Optional[str] = None
    key_products: List[str] = []
    target_market: Optional[str] = None
    competitive_advantages: List[str] = []
    certifications: List[str] = []
    
    # Metadata
    confidence_score: float = 0.0
    last_updated: str
    data_completeness: str  # "high", "medium", "low"

class SearchResponse(BaseModel):
    """Response containing all found companies"""
    request_id: str
    search_filters: SearchFilters
    companies_found: int
    processing_time_seconds: float
    results: List[CompanyResult]
    status: str  # "completed", "processing", "error"
    error_message: Optional[str] = None

# In-memory storage for async processing
processing_jobs = {}

def convert_frontend_filters_to_serp(filters: SearchFilters) -> Dict:
    """Convert frontend filters to SERP API format"""
    serp_filters = {
        "max_results": filters.maxResults or 20,
        "language": filters.language or "en",
        "use_linkedin": True,
        "use_google_maps": True
    }
    
    # Convert string lists to actual lists
    if filters.incIndustries:
        serp_filters["included_industries"] = [x.strip() for x in filters.incIndustries.split(",")]
    if filters.excIndustries:
        serp_filters["excluded_industries"] = [x.strip() for x in filters.excIndustries.split(",")]
    if filters.reqKeywords:
        serp_filters["required_keywords"] = [x.strip() for x in filters.reqKeywords.split(",")]
    if filters.excKeywords:
        serp_filters["excluded_keywords"] = [x.strip() for x in filters.excKeywords.split(",")]
    if filters.targetCountries:
        serp_filters["target_countries"] = [x.strip() for x in filters.targetCountries.split(",")]
    if filters.excCountries:
        serp_filters["excluded_countries"] = [x.strip() for x in filters.excCountries.split(",")]
    if filters.certifications:
        serp_filters["required_certifications"] = [x.strip() for x in filters.certifications.split(",")]
    if filters.productCategories:
        serp_filters["required_product_categories"] = [x.strip() for x in filters.productCategories.split(",")]
    
    # Employee size
    if filters.minEmployees:
        serp_filters["min_employee_size"] = str(filters.minEmployees)
    if filters.maxEmployees:
        serp_filters["max_employee_size"] = str(filters.maxEmployees)
    
    return serp_filters

async def call_serp_api(filters: Dict) -> List[Dict]:
    """Call SERP API to discover companies"""
    try:
        print(f"[SERP API] Calling {SERP_API_URL}/discover_companies_smart")
        response = requests.post(
            f"{SERP_API_URL}/discover_companies_smart",
            json=filters,
            timeout=120  # Increased timeout for discovery
        )
        print(f"[SERP API] Response status: {response.status_code}")
        
        if response.status_code != 200:
            error_msg = response.text[:500] if response.text else "Unknown error"
            print(f"[SERP API] Error response: {error_msg}")
            raise Exception(f"SERP API returned status {response.status_code}: {error_msg}")
            
        data = response.json()
        print(f"[SERP API] Response keys: {data.keys() if isinstance(data, dict) else 'not a dict'}")
        
        companies = data.get("companies", [])
        print(f"[SERP API] Found {len(companies)} companies")
        
        if not companies:
            print(f"[SERP API] No companies in response")
            
        return companies
    except requests.exceptions.Timeout:
        print(f"[SERP API] Request timed out")
        raise Exception("SERP API request timed out")
    except requests.exceptions.ConnectionError as e:
        print(f"[SERP API] Connection error: {e}")
        raise Exception(f"Cannot connect to SERP API at {SERP_API_URL}. Is it running?")
    except Exception as e:
        print(f"[SERP API] Call failed: {e}")
        raise

def get_mock_companies(filters: Dict) -> List[Dict]:
    """Return mock company data for testing the frontend integration"""
    industries = filters.get("included_industries", ["Technology"])
    countries = filters.get("target_countries", ["India"])
    
    mock_companies = [
        {
            "company_name": "TechVision AI Solutions",
            "domain": "techvision.ai",
            "link": "https://techvision.ai",
            "snippet": "Leading AI and machine learning solutions provider specializing in enterprise automation and intelligent systems.",
            "linkedin_profile": "https://linkedin.com/company/techvision-ai",
            "emails_found": ["contact@techvision.ai", "sales@techvision.ai"],
            "phones_found": ["+91-80-4567-8901"],
            "detected_location": f"{countries[0] if countries else 'India'}",
            "quality_score": 0.92,
            "source_type": "linkedin"
        },
        {
            "company_name": "DataMind Analytics",
            "domain": "datamind.io", 
            "link": "https://datamind.io",
            "snippet": "Advanced data analytics and business intelligence platform with AI-powered insights.",
            "linkedin_profile": "https://linkedin.com/company/datamind-analytics",
            "emails_found": ["info@datamind.io", "support@datamind.io"],
            "phones_found": ["+91-22-2345-6789"],
            "detected_location": f"{countries[0] if countries else 'India'}",
            "quality_score": 0.88,
            "source_type": "directory"
        },
        {
            "company_name": "CloudFirst Technologies",
            "domain": "cloudfirst.tech",
            "link": "https://cloudfirst.tech",
            "snippet": "Cloud infrastructure and SaaS solutions for modern enterprises. ISO 27001 certified.",
            "linkedin_profile": "https://linkedin.com/company/cloudfirst-tech",
            "emails_found": ["hello@cloudfirst.tech"],
            "phones_found": ["+91-40-9876-5432"],
            "detected_location": f"{countries[0] if countries else 'India'}",
            "quality_score": 0.85,
            "source_type": "website"
        },
        {
            "company_name": "InnovateSoft Labs",
            "domain": "innovatesoft.com",
            "link": "https://innovatesoft.com",
            "snippet": "Custom software development and digital transformation services with focus on AI integration.",
            "linkedin_profile": "https://linkedin.com/company/innovatesoft-labs",
            "emails_found": ["contact@innovatesoft.com", "careers@innovatesoft.com"],
            "phones_found": ["+91-11-4321-8765"],
            "detected_location": f"{countries[0] if countries else 'India'}",
            "quality_score": 0.90,
            "source_type": "linkedin"
        },
        {
            "company_name": "SmartEdge Systems",
            "domain": "smartedge.in",
            "link": "https://smartedge.in",
            "snippet": "Edge computing and IoT solutions provider. Building intelligent connected systems.",
            "linkedin_profile": "https://linkedin.com/company/smartedge-systems",
            "emails_found": ["info@smartedge.in"],
            "phones_found": ["+91-80-5678-1234"],
            "detected_location": f"{countries[0] if countries else 'India'}",
            "quality_score": 0.82,
            "source_type": "maps"
        }
    ]
    
    # Add industry context to mock data
    for company in mock_companies:
        if industries:
            company["industry"] = industries[0]
    
    return mock_companies

async def extract_company_urls(serp_results: List[Dict]) -> List[str]:
    """Extract company website URLs from SERP results"""
    urls = []
    for company in serp_results:
        if "link" in company and company["link"]:
            urls.append(company["link"])
        elif "domain" in company and company["domain"]:
            # Construct URL from domain
            domain = company["domain"]
            if not domain.startswith("http"):
                domain = f"https://{domain}"
            urls.append(domain)
    return list(set(urls))  # Remove duplicates

async def call_crawler_service(urls: List[str]) -> List[Dict]:
    """Call the crawler service to scrape websites"""
    try:
        print(f"[CRAWLER] Calling {SCRAPER_API_URL} with {len(urls)} URLs")
        response = requests.post(
            SCRAPER_API_URL,
            json={
                "urls": urls,
                "timeout": 20,
                "max_workers": min(8, len(urls))
            },
            timeout=120  # 2 minutes for scraping
        )
        print(f"[CRAWLER] Response status: {response.status_code}")
        
        if response.status_code != 200:
            print(f"[CRAWLER] Error: {response.text[:500]}")
            return []
            
        data = response.json()
        results = data.get("results", [])
        print(f"[CRAWLER] Got {len(results)} scraped results")
        return results
    except requests.exceptions.ConnectionError:
        print(f"[CRAWLER] Cannot connect to crawler at {SCRAPER_API_URL}")
        return []
    except Exception as e:
        print(f"[CRAWLER] Call failed: {e}")
        return []

async def call_llm_analysis(scraped_data: List[Dict]) -> Dict:
    """Call LLM to analyze scraped company data - tries OpenAI GPT-4o first"""
    
    if not scraped_data:
        print("[LLM] No scraped data to analyze")
        return {}
    
    # Try OpenAI first (best quality), then Ollama (local), then simple extraction
    if OPENAI_API_KEY:
        result = await _call_openai_analysis(scraped_data)
        if result and result.get("companies"):
            return result
        print("[LLM] OpenAI failed, trying Ollama fallback...")
    
    result = await _call_ollama_analysis(scraped_data)
    if result and result.get("companies"):
        return result
    
    print("[LLM] Ollama failed, using simple extraction...")
    
    # Fallback: Simple extraction without LLM
    return _simple_extraction(scraped_data)

async def _call_openai_analysis(scraped_data: List[Dict]) -> Dict:
    """Use OpenAI GPT-4o for analysis"""
    try:
        print(f"[LLM] Analyzing {len(scraped_data)} companies with OpenAI GPT-4o")
        
        # Prepare the scraped content for analysis
        companies_text = ""
        for i, company in enumerate(scraped_data[:10], 1):  # Limit to 10 companies
            domain = company.get("domain", company.get("url", "unknown"))
            title = company.get("title", "")
            full_text = company.get("full_text", "")[:2000]  # Limit text per company
            
            companies_text += f"""
---
Company {i}: {domain}
Title: {title}
Content: {full_text}
---
"""
        
        prompt = f"""Analyze the following scraped company websites and extract structured information.

{companies_text}

For EACH company, return a JSON object with this EXACT structure:
{{
  "companies": [
    {{
      "domain": "company domain",
      "company_name": "Full company name",
      "description": "Brief description (2-3 sentences)",
      "industry": "Primary industry (e.g., AI/ML, Software, FinTech, etc.)",
      "employee_count": "Estimated size (e.g., '50-200', '1000+') or 'unknown'",
      "location": "HQ location or 'unknown'",
      "products_services": ["list of main products/services"],
      "technologies": ["technologies they use"],
      "certifications": ["certifications if mentioned"],
      "contact_email": "email if found or null",
      "contact_phone": "phone if found or null",
      "business_model": "B2B/B2C/SaaS/Enterprise/Other",
      "target_market": "Target customers description"
    }}
  ]
}}

Return ONLY valid JSON, nothing else."""

        async with httpx.AsyncClient(timeout=60.0) as client:
            response = await client.post(
                "https://api.openai.com/v1/chat/completions",
                headers={
                    "Authorization": f"Bearer {OPENAI_API_KEY}",
                    "Content-Type": "application/json"
                },
                json={
                    "model": "gpt-4o",
                    "messages": [
                        {"role": "system", "content": "You are a company intelligence analyst. Extract structured business information from website content. Always respond with valid JSON only."},
                        {"role": "user", "content": prompt}
                    ],
                    "temperature": 0.1,
                    "max_tokens": 4000,
                    "response_format": {"type": "json_object"}
                }
            )
            
            if response.status_code == 200:
                result = response.json()
                content = result["choices"][0]["message"]["content"]
                analysis = json.loads(content)
                print(f"[LLM] OpenAI successfully analyzed {len(analysis.get('companies', []))} companies")
                return analysis
            else:
                print(f"[LLM] OpenAI API error: {response.status_code} - {response.text[:500]}")
                return {}
                
    except Exception as e:
        print(f"[LLM] OpenAI analysis failed: {e}")
        return {}

async def _call_ollama_analysis(scraped_data: List[Dict]) -> Dict:
    """Use Ollama (local LLM) for analysis - no rate limits!"""
    try:
        print(f"[LLM] Analyzing {len(scraped_data)} companies with Ollama ({OLLAMA_MODEL})")
        
        # Prepare the scraped content for analysis
        companies_text = ""
        for i, company in enumerate(scraped_data[:10], 1):  # Limit to 10 companies
            domain = company.get("domain", company.get("url", "unknown"))
            title = company.get("title", "")
            full_text = company.get("full_text", "")[:1500]  # Limit text per company
            
            companies_text += f"""
---
Company {i}: {domain}
Title: {title}
Content: {full_text[:1500]}
---
"""
        
        prompt = f"""Analyze the following scraped company websites and extract structured information.

{companies_text}

For EACH company, return a JSON object with this EXACT structure:
{{
  "companies": [
    {{
      "domain": "company domain",
      "company_name": "Full company name",
      "description": "Brief description (2-3 sentences)",
      "industry": "Primary industry",
      "employee_count": "Estimated size or 'unknown'",
      "location": "HQ location or 'unknown'",
      "products_services": ["main products"],
      "certifications": ["certifications if any"],
      "contact_email": "email if found",
      "contact_phone": "phone if found",
      "business_model": "B2B/B2C/SaaS/Other",
      "target_market": "Target customers"
    }}
  ]
}}

Return ONLY valid JSON, nothing else."""

        async with httpx.AsyncClient(timeout=120.0) as client:
            response = await client.post(
                f"{OLLAMA_API_URL}/api/generate",
                json={
                    "model": OLLAMA_MODEL,
                    "prompt": prompt,
                    "stream": False,
                    "format": "json"
                }
            )
            
            if response.status_code == 200:
                result = response.json()
                response_text = result.get("response", "")
                
                # Clean up response
                response_text = response_text.strip()
                if response_text.startswith("```"):
                    response_text = response_text.split("```")[1]
                    if response_text.startswith("json"):
                        response_text = response_text[4:]
                    response_text = response_text.strip()
                
                analysis = json.loads(response_text)
                print(f"[LLM] Ollama successfully analyzed {len(analysis.get('companies', []))} companies")
                return analysis
            else:
                print(f"[LLM] Ollama API error: {response.status_code} - {response.text[:300]}")
                return {}
                
    except httpx.ConnectError:
        print(f"[LLM] Cannot connect to Ollama at {OLLAMA_API_URL}. Is Ollama running? Try: ollama serve")
        return {}
    except json.JSONDecodeError as e:
        print(f"[LLM] Ollama returned invalid JSON: {e}")
        return {}
    except Exception as e:
        print(f"[LLM] Ollama analysis failed: {e}")
        return {}

def _simple_extraction(scraped_data: List[Dict]) -> Dict:
    """Extract basic company info from scraped data without LLM"""
    print(f"[SIMPLE] Extracting info from {len(scraped_data)} companies without LLM")
    
    companies = []
    for data in scraped_data:
        domain = data.get("domain", data.get("url", "unknown"))
        if "://" in domain:
            domain = domain.split("://")[1].split("/")[0]
        domain = domain.replace("www.", "")
        
        title = data.get("title", "")
        full_text = data.get("full_text", "")[:3000]
        
        # Extract company name from title
        company_name = title.split("|")[0].split("-")[0].strip() if title else domain.split(".")[0].title()
        
        # Try to find emails
        import re
        emails = re.findall(r'[A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+\.[A-Za-z]{2,}', full_text)
        
        # Try to find phones
        phones = re.findall(r'[\+]?[(]?[0-9]{1,4}[)]?[-\s\./0-9]{7,}', full_text)
        phones = [p.strip() for p in phones if len(re.sub(r'\D', '', p)) >= 10][:3]
        
        # Extract description from first paragraph or meta
        description = ""
        paragraphs = data.get("paragraphs", [])
        if paragraphs:
            for p in paragraphs[:5]:
                if len(p) > 50 and len(p) < 500:
                    description = p
                    break
        if not description and full_text:
            # Get first substantial sentence
            sentences = full_text.split(".")
            for s in sentences[:10]:
                if len(s.strip()) > 50:
                    description = s.strip() + "."
                    break
        
        companies.append({
            "domain": domain,
            "company_name": company_name if len(company_name) > 2 else domain.split(".")[0].title(),
            "description": description[:300] if description else "No description available",
            "industry": None,  # Can't determine without LLM
            "employee_count": "unknown",
            "location": None,
            "products_services": [],
            "technologies": [],
            "certifications": [],
            "contact_email": emails[0] if emails else None,
            "contact_phone": phones[0] if phones else None,
            "business_model": None,
            "target_market": None
        })
    
    print(f"[SIMPLE] Extracted basic info for {len(companies)} companies")
    return {"companies": companies}

async def _call_gemini_analysis(scraped_data: List[Dict]) -> Dict:
    """Use Google Gemini for analysis"""
    try:
        print(f"[LLM] Analyzing {len(scraped_data)} companies with Gemini")
        
        import google.generativeai as genai
        genai.configure(api_key=GEMINI_API_KEY)
        
        # Prepare the scraped content for analysis
        companies_text = ""
        for i, company in enumerate(scraped_data[:10], 1):  # Limit to 10 companies
            domain = company.get("domain", company.get("url", "unknown"))
            title = company.get("title", "")
            full_text = company.get("full_text", "")[:2000]  # Limit text per company
            
            companies_text += f"""
---
Company {i}: {domain}
Title: {title}
Content: {full_text}
---
"""
        
        prompt = f"""Analyze the following scraped company websites and extract structured information for each company.

{companies_text}

For EACH company found in the content, extract and return a JSON object with this EXACT structure:
{{
  "companies": [
    {{
      "domain": "company domain from the content",
      "company_name": "Full company name",
      "description": "Brief description of what they do (2-3 sentences)",
      "industry": "Primary industry (e.g., AI/ML, Software, Consulting, etc.)",
      "employee_count": "Estimated size (e.g., '50-200', '1000+', or 'unknown')",
      "location": "Headquarters location if found, or 'unknown'",
      "products_services": ["list", "of", "main", "products", "or", "services"],
      "technologies": ["technologies", "they", "use", "or", "offer"],
      "certifications": ["any", "certifications", "mentioned"],
      "contact_email": "primary email if found, or null",
      "contact_phone": "phone if found, or null",
      "business_model": "B2B, B2C, SaaS, Enterprise, or Other",
      "target_market": "Who their customers are"
    }}
  ]
}}

IMPORTANT: Return ONLY valid JSON, no markdown code blocks, no other text. The response must start with {{ and end with }}."""

        model = genai.GenerativeModel('gemini-2.0-flash')
        response = model.generate_content(prompt)
        
        # Parse the response
        response_text = response.text.strip()
        
        # Clean up response if it has markdown code blocks
        if response_text.startswith("```"):
            response_text = response_text.split("```")[1]
            if response_text.startswith("json"):
                response_text = response_text[4:]
            response_text = response_text.strip()
        
        analysis = json.loads(response_text)
        print(f"[LLM] Gemini successfully analyzed {len(analysis.get('companies', []))} companies")
        return analysis
        
    except Exception as e:
        print(f"[LLM] Gemini analysis failed: {e}")
        import traceback
        traceback.print_exc()
        return {}

async def _call_groq_analysis(scraped_data: List[Dict]) -> Dict:
    """Use Groq for analysis (fallback)"""
    
    try:
        print(f"[LLM] Analyzing {len(scraped_data)} companies with {LLM_MODEL}")
        
        import httpx
        
        # Prepare the scraped content for analysis
        companies_text = ""
        for i, company in enumerate(scraped_data[:10], 1):  # Limit to 10 companies to avoid token limits
            domain = company.get("domain", company.get("url", "unknown"))
            title = company.get("title", "")
            full_text = company.get("full_text", "")[:2000]  # Limit text per company
            
            companies_text += f"""
---
Company {i}: {domain}
Title: {title}
Content: {full_text}
---
"""
        
        prompt = f"""Analyze the following scraped company websites and extract structured information for each company.

{companies_text}

For EACH company, extract and return a JSON object with this structure:
{{
  "companies": [
    {{
      "domain": "company domain",
      "company_name": "Full company name",
      "description": "Brief description of what they do",
      "industry": "Primary industry",
      "employee_count": "Estimated size (e.g., '50-200' or 'unknown')",
      "location": "Headquarters location if found",
      "products_services": ["list of main products/services"],
      "technologies": ["technologies they use or offer"],
      "certifications": ["any certifications mentioned"],
      "contact_email": "primary email if found",
      "contact_phone": "phone if found",
      "business_model": "B2B, B2C, SaaS, etc.",
      "target_market": "Who their customers are"
    }}
  ]
}}

Return ONLY valid JSON, no other text."""

        async with httpx.AsyncClient(timeout=60.0) as client:
            response = await client.post(
                "https://api.groq.com/openai/v1/chat/completions",
                headers={
                    "Authorization": f"Bearer {GROQ_API_KEY}",
                    "Content-Type": "application/json"
                },
                json={
                    "model": LLM_MODEL,
                    "messages": [
                        {"role": "system", "content": "You are a company intelligence analyst. Extract structured business information from website content. Always respond with valid JSON only."},
                        {"role": "user", "content": prompt}
                    ],
                    "temperature": 0.1,
                    "max_tokens": 4000,
                    "response_format": {"type": "json_object"}
                }
            )
            
            if response.status_code == 200:
                result = response.json()
                content = result["choices"][0]["message"]["content"]
                analysis = json.loads(content)
                print(f"[LLM] Successfully analyzed {len(analysis.get('companies', []))} companies")
                return analysis
            else:
                print(f"[LLM] API error: {response.status_code} - {response.text[:500]}")
                return {}
                
    except Exception as e:
        print(f"[LLM] Analysis failed: {e}")
        import traceback
        traceback.print_exc()
        return {}

async def call_scraper_and_llm(urls: List[str]) -> Dict:
    """Full pipeline: Scrape URLs then analyze with LLM"""
    print(f"[PIPELINE] Starting scraper + LLM pipeline for {len(urls)} URLs")
    
    # Step 1: Scrape websites using crawler service
    scraped_results = await call_crawler_service(urls)
    
    if not scraped_results:
        print("[PIPELINE] Crawler returned no results, returning empty")
        return {}
    
    print(f"[PIPELINE] Crawler returned {len(scraped_results)} results, sending to LLM")
    
    # Step 2: Analyze with LLM
    llm_analysis = await call_llm_analysis(scraped_results)
    
    return {
        "scraped": scraped_results,
        "analysis": llm_analysis.get("companies", [])
    }

def merge_serp_and_scraped_data(serp_results: List[Dict], scraped_results: Any, search_filters: SearchFilters = None) -> List[CompanyResult]:
    """Merge SERP discovery data with scraped + LLM analyzed data"""
    merged_companies = []
    
    # Create lookup dict from SERP results by domain
    serp_lookup = {}
    for company in serp_results:
        domain = company.get("domain", "").replace("www.", "").lower()
        if domain:
            serp_lookup[domain] = company
    
    # Get industry from filters
    filter_industry = None
    if search_filters and search_filters.incIndustries:
        filter_industry = search_filters.incIndustries.split(",")[0].strip()
    
    # Process LLM analyzed results if available
    if isinstance(scraped_results, dict) and "analysis" in scraped_results:
        analysis_data = scraped_results["analysis"]
        print(f"[MERGE] Processing {len(analysis_data) if isinstance(analysis_data, list) else 0} LLM-analyzed companies")
        
        if isinstance(analysis_data, list):
            for company_data in analysis_data:
                domain = company_data.get("domain", "").replace("www.", "").lower()
                
                # Get SERP data for this domain
                serp_data = serp_lookup.get(domain, {})
                
                # Handle products_services which might be a list or string
                products = company_data.get("products_services", [])
                if isinstance(products, str):
                    products = [products] if products else []
                
                # Enhanced contact email/phone extraction from multiple sources
                emails = []
                phones = []
                
                # Priority 1: From LLM analysis (most reliable)
                print(f"[CONTACT] Processing domain: {domain}")
                if company_data.get("contact_email") and "@" in company_data.get("contact_email", ""):
                    emails.append(company_data["contact_email"])
                    print(f"[CONTACT] Found LLM email: {company_data['contact_email']}")
                if company_data.get("emails"):
                    if isinstance(company_data["emails"], list):
                        valid_emails = [e for e in company_data["emails"] if "@" in str(e)]
                        emails.extend(valid_emails)
                        print(f"[CONTACT] Found {len(valid_emails)} emails from LLM list")
                    elif "@" in str(company_data["emails"]):
                        emails.append(company_data["emails"])
                        print(f"[CONTACT] Found LLM email string: {company_data['emails']}")
                
                # Priority 2: From SERP data  
                serp_emails = serp_data.get("emails_found", [])
                valid_serp_emails = [e for e in serp_emails if "@" in str(e)]
                emails.extend(valid_serp_emails)
                if valid_serp_emails:
                    print(f"[CONTACT] Found {len(valid_serp_emails)} emails from SERP: {valid_serp_emails}")
                
                # Priority 3: From scraper results
                if isinstance(scraped_results, dict) and "scraped" in scraped_results:
                    scraped_data = scraped_results["scraped"]
                    for scraped_company in scraped_data:
                        if scraped_company.get("domain") == domain:
                            scraped_emails = scraped_company.get("emails", [])
                            valid_scraped_emails = [e for e in scraped_emails if "@" in str(e)]
                            emails.extend(valid_scraped_emails)
                            if valid_scraped_emails:
                                print(f"[CONTACT] Found {len(valid_scraped_emails)} emails from scraper: {valid_scraped_emails}")
                            scraped_phones = scraped_company.get("phones", [])
                            valid_phones = [p for p in scraped_phones if p and len(str(p)) >= 10]
                            phones.extend(valid_phones)
                            if valid_phones:
                                print(f"[CONTACT] Found {len(valid_phones)} phones from scraper: {valid_phones}")
                
                print(f"[CONTACT] Before website scraping - emails: {len(emails)}, phones: {len(phones)}")
                
                # Priority 4: Real-time website scraping for actual contact info
                website_url = serp_data.get("link") or f"https://{domain}"
                if website_url and len(emails) < 2:  # Only if we have few real emails
                    try:
                        import re
                        import requests
                        response = requests.get(website_url, timeout=8, headers={
                            'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36'
                        })
                        if response.status_code == 200:
                            content = response.text
                            
                            # Extract real emails with better patterns
                            email_pattern = r'\b[A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+\.[A-Za-z]{2,}\b'
                            found_emails = re.findall(email_pattern, content, re.IGNORECASE)
                            
                            # Filter out unwanted emails
                            skip_patterns = ['noreply', 'no-reply', 'unsubscribe', 'privacy', 'admin', 'root']
                            for email in found_emails:
                                email = email.lower().strip()
                                if (not any(skip in email for skip in skip_patterns) and 
                                    len(email) > 5 and email not in [e.lower() for e in emails]):
                                    emails.append(email)
                                    if len(emails) >= 3:  # Limit to 3 real emails
                                        break
                    except Exception as e:
                        print(f"[CONTACT] Error extracting from {website_url}: {e}")
                
                # Last Resort: Only add ONE corporate email if no real emails found
                if not emails and domain:
                    emails.append(f"contact@{domain}")
                
                # Phone extraction
                if company_data.get("contact_phone"):
                    phones.append(company_data["contact_phone"])
                if company_data.get("phones"):
                    if isinstance(company_data["phones"], list):
                        phones.extend(company_data["phones"])
                    else:
                        phones.append(company_data["phones"])
                        
                phones.extend(serp_data.get("phones_found", []))
                
                # Handle certifications
                certs = company_data.get("certifications", [])
                if isinstance(certs, str):
                    certs = [certs] if certs else []
                
                # Create merged result
                company_result = CompanyResult(
                    id=str(uuid.uuid4()),
                    company_name=company_data.get("company_name") or serp_data.get("company_name", "Unknown"),
                    domain=domain or serp_data.get("domain", ""),
                    website_url=serp_data.get("link", f"https://{domain}" if domain else ""),
                    
                    # From LLM analysis
                    industry=company_data.get("industry") or filter_industry,
                    employee_count=company_data.get("employee_count"),
                    location=company_data.get("location") or serp_data.get("detected_location"),
                    description=company_data.get("description") or serp_data.get("snippet"),
                    
                    # Contact info
                    emails=list(set(emails)),  # Remove duplicates
                    phones=list(set(phones)),
                    social_media={"linkedin": serp_data.get("linkedin_profile", "")},
                    
                    # Business insights from LLM
                    business_model=company_data.get("business_model"),
                    key_products=products[:5] if products else [],  # Limit to 5
                    target_market=company_data.get("target_market"),
                    competitive_advantages=[],
                    certifications=certs[:5] if certs else [],
                    
                    # Metadata
                    confidence_score=0.85 if company_data.get("description") else 0.5,  # Higher if LLM analyzed
                    last_updated=datetime.now().isoformat(),
                    data_completeness="high" if company_data.get("description") else "medium"
                )
                merged_companies.append(company_result)
                
                # Remove from serp_lookup so we don't duplicate
                if domain in serp_lookup:
                    del serp_lookup[domain]
    
    # Add remaining SERP results that weren't LLM-analyzed (or if no LLM results at all)
    remaining_serp = list(serp_lookup.values()) if merged_companies else serp_results
    
    if remaining_serp:
        print(f"[MERGE] Adding {len(remaining_serp)} remaining SERP-only results")
        
        # Get industry from search filters if available
        filter_industry = None
        if search_filters and search_filters.incIndustries:
            # Use the first included industry as default
            filter_industry = search_filters.incIndustries.split(",")[0].strip()
        
        # Also try to infer industry from search context
        search_industries = []
        for company in serp_results:
            if company.get("query_used"):
                # Extract industry hints from the query that was used
                query_lower = company.get("query_used", "").lower()
                if "ai" in query_lower or "artificial intelligence" in query_lower:
                    search_industries.append("AI/Machine Learning")
                elif "software" in query_lower:
                    search_industries.append("Software Development")
                elif "consulting" in query_lower:
                    search_industries.append("Consulting")
                elif "fintech" in query_lower or "finance" in query_lower:
                    search_industries.append("FinTech")
                elif "healthcare" in query_lower or "health" in query_lower:
                    search_industries.append("Healthcare")
        
        # Prefer filter industry, then inferred, then None
        default_industry = filter_industry or (search_industries[0] if search_industries else None)
        
        for company in remaining_serp:
            domain = company.get("domain", "").replace("www.", "").lower()
            company_result = CompanyResult(
                id=str(uuid.uuid4()),
                company_name=company.get("company_name", "Unknown Company"),
                domain=domain,
                website_url=company.get("link", ""),
                
                # From SERP data
                industry=company.get("industry") or default_industry,
                employee_count=None,
                location=company.get("detected_location"),
                description=company.get("snippet"),
                
                # Contact info from SERP
                emails=company.get("emails_found", []),
                phones=company.get("phones_found", []),
                social_media={"linkedin": company.get("linkedin_profile", "")},
                
                # Placeholders for LLM data
                business_model=None,
                key_products=[],
                target_market=None,
                competitive_advantages=[],
                certifications=[],
                
                # Metadata
                confidence_score=company.get("quality_score", 0.5),
                last_updated=datetime.now().isoformat(),
                data_completeness="medium"
            )
            merged_companies.append(company_result)
    
    return merged_companies

@app.post("/search-linkedin", response_model=SearchResponse)
async def search_companies_linkedin(filters: SearchFilters, background_tasks: BackgroundTasks):
    """
    Direct LinkedIn-based search endpoint (alternative to main /search)
    Note: The main /search endpoint now uses LinkedIn pipeline by default
    This endpoint is kept for backward compatibility and testing
    """
    # Redirect to main search endpoint which now uses LinkedIn pipeline
    return await search_companies(filters, background_tasks)

def merge_linkedin_and_scraped_data(linkedin_companies: List[Dict], analyzed_companies: List[Dict]) -> List[Dict]:
    """
    Merge LinkedIn discovery data with scraped website analysis
    """
    # Create lookup by domain for scraped data
    scraped_lookup = {}
    for company in analyzed_companies:
        domain = company.get("domain", "")
        if domain:
            scraped_lookup[domain] = company
    
    merged_companies = []
    for linkedin_comp in linkedin_companies:
        domain = linkedin_comp.get("domain", "")
        
        # Start with LinkedIn data
        merged_comp = linkedin_comp.copy()
        
        # Enhance with scraped analysis if available
        if domain in scraped_lookup:
            scraped_data = scraped_lookup[domain]
            
            # Merge fields, preferring more detailed scraped data
            merged_comp.update({
                "description": scraped_data.get("description") or linkedin_comp.get("description"),
                "products_services": scraped_data.get("products_services", []),
                "technologies": scraped_data.get("technologies", []),
                "certifications": scraped_data.get("certifications", []),
                "business_model": scraped_data.get("business_model"),
                "target_market": scraped_data.get("target_market"),
                "competitive_advantages": scraped_data.get("competitive_advantages", []),
                "contact_email": scraped_data.get("contact_email") or linkedin_comp.get("emails_found", [None])[0],
                "contact_phone": scraped_data.get("contact_phone") or linkedin_comp.get("phones_found", [None])[0],
                
                # Indicate data sources
                "data_sources": ["linkedin_discovery", "linkedin_apify", "website_scraping", "llm_analysis"],
                "enhanced_with_scraping": True
            })
        else:
            # Only LinkedIn data available
            merged_comp.update({
                "data_sources": ["linkedin_discovery", "linkedin_apify"],
                "enhanced_with_scraping": False
            })
        
        merged_companies.append(merged_comp)
    
    return merged_companies

@app.post("/search", response_model=SearchResponse)
async def search_companies(filters: SearchFilters, background_tasks: BackgroundTasks):
    """
    Main search endpoint - orchestrates the entire pipeline
    Frontend → LLM → LinkedIn URLs → Apify → Website URLs → Scraper → LLM → Structured Results
    """
    request_id = str(uuid.uuid4())
    start_time = datetime.now()
    
    try:
        print(f"[{request_id}] Starting unified pipeline with LinkedIn discovery")
        
        # Step 1: Use LinkedIn pipeline for company discovery (replaces SERP API)
        linkedin_companies = []
        if LINKEDIN_PIPELINE_AVAILABLE:
            print(f"[{request_id}] Using LinkedIn pipeline for company discovery")
            frontend_dict = filters.model_dump()  # Updated from .dict()
            orchestrator = LinkedInPipelineOrchestrator()
            result = await orchestrator.discover_companies(frontend_dict)
            
            if result.get('success') and result.get('companies'):
                linkedin_companies = result['companies']
                print(f"[{request_id}] LinkedIn pipeline found {len(linkedin_companies)} companies")
                
                # Step 2: Extract website URLs from LinkedIn data (prefer website over LinkedIn URL)
                company_urls = []
                for company in linkedin_companies:
                    # Prefer website URL for scraping, fallback to LinkedIn
                    url = company.get("link") or company.get("website_url")
                    if url and not url.startswith("https://linkedin.com"):
                        company_urls.append(url)
                    elif company.get("linkedin_profile"):
                        # Use LinkedIn URL as last resort
                        company_urls.append(company.get("linkedin_profile"))
                
                print(f"[{request_id}] Extracted {len(company_urls)} URLs for scraping")
                
                # Use LinkedIn companies as base data
                serp_results = linkedin_companies
                
            else:
                print(f"[{request_id}] LinkedIn pipeline found no companies")
                serp_results = []
                company_urls = []
        else:
            # Fallback to SERP API if LinkedIn pipeline not available
            print(f"[{request_id}] LinkedIn pipeline not available, falling back to SERP API")
            serp_filters = convert_frontend_filters_to_serp(filters)
            serp_results = await call_serp_api(serp_filters)
            company_urls = await extract_company_urls(serp_results) if serp_results else []
        
        if not serp_results:
            return SearchResponse(
                request_id=request_id,
                search_filters=filters,
                companies_found=0,
                processing_time_seconds=(datetime.now() - start_time).total_seconds(),
                results=[],
                status="completed",
                error_message="No companies found by discovery pipeline"
            )
        
        # Step 3: Send URLs to scraper + LLM pipeline (existing flow continues)
        print(f"[{request_id}] Sending {len(company_urls)} URLs to scraper + LLM pipeline")
        scraped_results = await call_scraper_and_llm(company_urls)
        
        # Step 4: Merge discovery data and scraped data into structured format
        if LINKEDIN_PIPELINE_AVAILABLE and linkedin_companies:
            # Extract analysis data from scraped_results dictionary
            analyzed_companies = scraped_results.get("analysis", []) if isinstance(scraped_results, dict) else scraped_results
            # Use enhanced LinkedIn merger for better data integration
            merged_companies = merge_linkedin_and_scraped_data(linkedin_companies, analyzed_companies)
        else:
            # Use original SERP merger as fallback
            merged_companies = merge_serp_and_scraped_data(serp_results, scraped_results, filters)
        
        # Convert to CompanyResult objects with enhanced data mapping
        structured_results = []
        for company in merged_companies:
            # Enhanced data mapping from LinkedIn pipeline
            industry = (company.get("industry") or 
                       company.get("llm_industry") or 
                       company.get("detected_industry") or "Unknown")
            
            employee_count = (company.get("employee_count") or 
                            company.get("llm_employee_range") or 
                            company.get("company_size") or "Unknown")
            
            location = (company.get("location") or 
                       company.get("detected_location") or 
                       company.get("llm_headquarters") or 
                       company.get("headquarters") or "Unknown")
            
            description = (company.get("description") or 
                          company.get("llm_description") or 
                          company.get("brief_description") or 
                          "No description available")
            
            # Enhanced business details
            key_products = (company.get("key_products") or 
                           company.get("products_services") or 
                           company.get("specialties") or [])
            
            if isinstance(key_products, str):
                key_products = [p.strip() for p in key_products.split(",") if p.strip()]
            
            # Enhanced contact information with prioritized real email extraction
            emails = []
            phones = []
            
            # Priority 1: Real emails from multiple sources
            email_sources = [
                company.get("emails", []),
                company.get("emails_found", []), 
                company.get("contact_emails", []),
                company.get("email_addresses", [])
            ]
            
            for source in email_sources:
                if isinstance(source, list):
                    emails.extend([e for e in source if "@" in str(e) and len(str(e)) > 5])
                elif isinstance(source, str) and "@" in source and len(source) > 5:
                    emails.append(source)
            
            # Priority 2: Real phones from multiple sources
            phone_sources = [
                company.get("phones", []),
                company.get("phones_found", []),
                company.get("contact_phones", []),
                company.get("phone_numbers", [])
            ]
            
            for source in phone_sources:
                if isinstance(source, list):
                    phones.extend([p for p in source if p and len(str(p).strip()) >= 10])
                elif isinstance(source, str) and len(source.strip()) >= 10:
                    phones.append(source)
            
            # Priority 3: Extract from website if we have few real contacts
            website_url = company.get("website_url") or company.get("link")
            if website_url and len(emails) < 2:
                try:
                    import re
                    import requests
                    response = requests.get(website_url, timeout=6, headers={
                        'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36'
                    })
                    if response.status_code == 200:
                        content = response.text
                        
                        # Extract real emails only
                        email_pattern = r'\b[A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+\.[A-Za-z]{2,}\b'
                        found_emails = re.findall(email_pattern, content, re.IGNORECASE)
                        
                        # Process and filter emails
                        skip_patterns = ['noreply', 'no-reply', 'unsubscribe', 'privacy', 'admin']
                        for email in found_emails:
                            email = email.lower().strip()
                            if (not any(skip in email for skip in skip_patterns) and 
                                len(email) > 5 and email not in [e.lower() for e in emails]):
                                emails.append(email)
                                if len(emails) >= 3:
                                    break
                except Exception:
                    pass  # Silent fail
            
            # Last resort: Only if absolutely no real emails found
            if not emails and company.get("domain"):
                domain = company.get("domain").replace("www.", "")
                emails.append(f"contact@{domain}")
            
            # Calculate confidence score based on data completeness
            confidence_score = _calculate_confidence_score({
                "industry": industry,
                "employee_count": employee_count, 
                "location": location,
                "description": description,
                "emails": emails,
                "phones": phones,
                "key_products": key_products,
                "business_model": company.get("business_model")
            })
            
            # Determine data completeness level
            data_completeness = _determine_data_completeness({
                "industry": industry,
                "employee_count": employee_count,
                "location": location, 
                "description": description,
                "emails": emails,
                "phones": phones,
                "key_products": key_products
            })
            
            company_result = CompanyResult(
                id=str(uuid.uuid4()),
                company_name=company.get("company_name") or company.get("name", "Unknown Company"),
                domain=company.get("domain", ""),
                website_url=company.get("link") or company.get("website_url", ""),
                industry=industry,
                employee_count=employee_count,
                location=location,
                description=description,
                emails=emails[:3] if emails else [],  # Limit to 3 emails
                phones=phones[:2] if phones else [],  # Limit to 2 phones 
                social_media={"linkedin": company.get("linkedin_profile") or company.get("linkedin_url", "")},
                business_model=company.get("business_model") or "Not specified",
                key_products=key_products[:5] if key_products else [],  # Limit to 5 products
                target_market=company.get("target_market") or "Not specified",
                competitive_advantages=company.get("competitive_advantages", [])[:3],  # Limit to 3
                certifications=company.get("certifications", [])[:3],  # Limit to 3
                confidence_score=confidence_score,
                last_updated=datetime.now().isoformat(),
                data_completeness=data_completeness
            )
            structured_results.append(company_result)
        
        # Calculate processing time
        processing_time = (datetime.now() - start_time).total_seconds()
        
        return SearchResponse(
            request_id=request_id,
            search_filters=filters,
            companies_found=len(structured_results),
            processing_time_seconds=processing_time,
            results=structured_results,
            status="completed"
        )
        
    except Exception as e:
        processing_time = (datetime.now() - start_time).total_seconds()
        return SearchResponse(
            request_id=request_id,
            search_filters=filters,
            companies_found=0,
            processing_time_seconds=processing_time,
            results=[],
            status="error",
            error_message=str(e)
        )

@app.get("/health")
async def health_check():
    """Health check endpoint"""
    return {
        "status": "healthy",
        "timestamp": datetime.now().isoformat(),
        "services": {
            "serp_api": SERP_API_URL,
            "scraper_api": SCRAPER_API_URL,
            "orchestrator_api": ORCHESTRATOR_API_URL
        }
    }

@app.get("/status/{request_id}")
async def get_search_status(request_id: str):
    """Get status of a search request (for async processing)"""
    if request_id in processing_jobs:
        return processing_jobs[request_id]
    else:
        raise HTTPException(status_code=404, detail="Request ID not found")

def _calculate_confidence_score(company_data: Dict) -> float:
    """Calculate confidence score based on data completeness"""
    score = 0.0
    max_score = 1.0
    
    # Industry (20%)
    if company_data.get("industry") and company_data["industry"] != "Unknown":
        score += 0.2
        
    # Location (20%) 
    if company_data.get("location") and company_data["location"] != "Unknown":
        score += 0.2
        
    # Employee count (15%)
    if company_data.get("employee_count") and company_data["employee_count"] != "Unknown":
        score += 0.15
        
    # Description (15%)
    if (company_data.get("description") and 
        company_data["description"] not in ["Unknown", "No description available", ""]):
        score += 0.15
        
# Contact info (20% - increased from 15%)
        emails = company_data.get("emails", [])
        phones = company_data.get("phones", [])
        contact_score = 0
        if emails and len(emails) > 0:
            contact_score += 0.12  # 12% for emails
        if phones and len(phones) > 0:
            contact_score += 0.08  # 8% for phones
        score += contact_score
        
    # Products/Services (10%)
    key_products = company_data.get("key_products", [])
    if key_products:
        score += 0.1
        
    # Business model (5%)
    business_model = company_data.get("business_model")
    if business_model and business_model != "Not specified":
        score += 0.05
        
    return min(score, max_score)

def _determine_data_completeness(company_data: Dict) -> str:
    """Determine data completeness level"""
    total_fields = 7
    complete_fields = 0
    
    # Check each major field
    if company_data.get("industry") and company_data["industry"] != "Unknown":
        complete_fields += 1
    if company_data.get("location") and company_data["location"] != "Unknown":
        complete_fields += 1 
    if company_data.get("employee_count") and company_data["employee_count"] != "Unknown":
        complete_fields += 1
    if (company_data.get("description") and 
        company_data["description"] not in ["Unknown", "No description available", ""]):
        complete_fields += 1
    if company_data.get("emails") and len(company_data["emails"]) > 0:
        complete_fields += 1
    if company_data.get("phones") and len(company_data["phones"]) > 0:
        complete_fields += 0.5  # Phone is less critical
    if company_data.get("key_products") and len(company_data["key_products"]) > 0:
        complete_fields += 1
    if len(company_data.get("key_products", [])) >= 3:  # Rich product data
        complete_fields += 0.5
        
    completion_ratio = complete_fields / total_fields
    
    if completion_ratio >= 0.8:
        return "high"
    elif completion_ratio >= 0.5:
        return "medium"
    else:
        return "low"

if __name__ == "__main__":
    print("Starting Prospector.ai Unified API...")
    print("Frontend filters → SERP API → Scraper → LLM → Structured Results")
    print("Access API docs at: http://127.0.0.1:8003/docs")
    
    uvicorn.run(app, host="0.0.0.0", port=8003)