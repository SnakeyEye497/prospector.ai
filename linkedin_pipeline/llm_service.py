"""
LLM Service for Company Discovery
Supports OpenAI, Gemini, and Groq (fallback).
Provider order: OpenAI → Gemini → Groq
Groq is used automatically when OpenAI and Gemini keys are absent.
"""

import os
import json
import asyncio
from typing import Dict, List, Optional, Any
import openai
from groq import Groq
import google.generativeai as genai
from dotenv import load_dotenv

load_dotenv()

class LLMService:
    """
    Unified LLM service supporting multiple providers
    """
    
    def __init__(self):
        # API keys from environment
        self.openai_api_key = os.getenv("OPENAI_API_KEY")
        self.groq_api_key = os.getenv("GROQ_API_KEY")
        self.gemini_api_key = os.getenv("GEMINI_API_KEY")
        self.preferred_model = os.getenv("LLM_MODEL", "gpt-4o")
        
        # Initialize clients
        self._init_clients()
    
    def _init_clients(self):
        """Initialize LLM clients"""
        # OpenAI
        if self.openai_api_key:
            openai.api_key = self.openai_api_key

        # Groq
        self.groq_client = Groq(api_key=self.groq_api_key) if self.groq_api_key else None

        # Gemini
        if self.gemini_api_key:
            genai.configure(api_key=self.gemini_api_key)
        
    async def generate_companies(self, prompt: str, max_retries: int = 3) -> List[Dict]:
        """
        Generate company list using the best available LLM
        Returns list of companies with LinkedIn URLs
        """
        
        # Try providers in order: OpenAI first, then Gemini, then Groq as fallback
        providers = [
            ("openai", self._call_openai),
            ("gemini", self._call_gemini),
            ("groq", self._call_groq),   # Groq is the last-resort fallback
        ]
        
        for provider_name, provider_func in providers:
            if not self._is_provider_available(provider_name):
                print(f"[LLM] {provider_name} not available, skipping...")
                continue
                
            for attempt in range(max_retries):
                try:
                    print(f"[LLM] Attempting {provider_name} (attempt {attempt + 1}/{max_retries})")
                    response = await provider_func(prompt)
                    
                    if response:
                        companies = self._parse_json_response(response)
                        if companies:
                            print(f"[LLM] Successfully generated {len(companies)} companies using {provider_name}")
                            return companies
                        else:
                            print(f"[LLM] {provider_name} returned invalid JSON format")
                    
                except Exception as e:
                    print(f"[LLM] {provider_name} attempt {attempt + 1} failed: {e}")
                    if attempt == max_retries - 1:
                        print(f"[LLM] {provider_name} exhausted all retries")
        
        # If all providers fail, return mock data
        print("[LLM] All providers failed, returning mock data")
        return self._get_mock_companies()
    
    def _is_provider_available(self, provider: str) -> bool:
        """Check if provider is configured"""
        if provider == "openai":
            return bool(self.openai_api_key)
        elif provider == "groq":
            return bool(self.groq_api_key)
        elif provider == "gemini":
            return bool(self.gemini_api_key)
        return False
    
    async def _call_openai(self, prompt: str) -> Optional[str]:
        """Call OpenAI API"""
        if not self.openai_api_key:
            return None
            
        try:
            from openai import OpenAI
            client = OpenAI(api_key=self.openai_api_key)
            
            response = client.chat.completions.create(
                model=self.preferred_model,
                messages=[
                    {"role": "system", "content": "You are a business intelligence assistant. Return only valid JSON arrays. Never truncate your response."},
                    {"role": "user", "content": prompt}
                ],
                temperature=0.3,
                max_tokens=8192
            )
            return response.choices[0].message.content.strip()
        except Exception as e:
            print(f"[LLM] OpenAI error: {e}")
            return None
    
    async def _call_groq(self, prompt: str) -> Optional[str]:
        """Call Groq API"""
        if not self.groq_client:
            return None
            
        try:
            response = self.groq_client.chat.completions.create(
                model="llama-3.3-70b-versatile",
                messages=[
                    {"role": "system", "content": "You are a business intelligence assistant. Return only valid JSON arrays. Never truncate your response."},
                    {"role": "user", "content": prompt}
                ],
                temperature=0.3,
                max_tokens=8192
            )
            return response.choices[0].message.content.strip()
        except Exception as e:
            print(f"[LLM] Groq error: {e}")
            return None
    
    async def _call_gemini(self, prompt: str) -> Optional[str]:
        """Call Google Gemini API"""
        if not self.gemini_api_key:
            return None
            
        try:
            gemini_model = os.getenv("DEFAULT_LLM_MODEL", "gemini-2.0-flash")
            model = genai.GenerativeModel(gemini_model)
            response = model.generate_content(
                f"You are a business intelligence assistant. Return only a valid JSON array, nothing else. Do not truncate.\n\n{prompt}",
                generation_config=genai.types.GenerationConfig(
                    temperature=0.3,
                    max_output_tokens=8192
                )
            )
            return response.text.strip()
        except Exception as e:
            print(f"[LLM] Gemini error: {e}")
            return None
    
    def _repair_truncated_json(self, text: str) -> str:
        """
        Attempt to repair a JSON array that was cut off mid-stream.
        Keeps only the complete objects (those that end with '}') and closes the array.
        """
        text = text.strip()
        # Find the last complete object boundary
        last_complete = text.rfind("},")
        if last_complete == -1:
            last_complete = text.rfind("}")
        if last_complete != -1:
            repaired = text[:last_complete + 1].rstrip(",").rstrip()
            # Ensure it starts with '['
            if not repaired.startswith("["):
                repaired = "[" + repaired
            repaired += "]"
            return repaired
        return text

    def _parse_json_response(self, response: str) -> Optional[List[Dict]]:
        """Parse JSON response from LLM, with recovery for truncated arrays"""
        try:
            # Clean the response - remove markdown code blocks if present
            response = response.strip()
            if response.startswith("```json"):
                response = response[7:]
            if response.startswith("```"):
                response = response[3:]
            if response.endswith("```"):
                response = response[:-3]
            response = response.strip()

            # Try to parse as-is first; if it fails, attempt truncation repair
            try:
                data = json.loads(response)
            except json.JSONDecodeError:
                print("[LLM] JSON parse failed, attempting truncation repair...")
                response = self._repair_truncated_json(response)
                data = json.loads(response)
            
            # Validate structure
            if isinstance(data, list):
                valid_companies = []
                seen_linkedin_urls = set()  # Track duplicates
                
                for i, company in enumerate(data):
                    if not isinstance(company, dict):
                        print(f"[LLM] Skipping non-dict company {i+1}: {company}")
                        continue
                        
                    # Check required fields
                    if not company.get("company_name") or not company.get("linkedin_url"):
                        print(f"[LLM] Skipping incomplete company {i+1}: missing name or LinkedIn URL")
                        continue
                    
                    # Validate LinkedIn URL format and check for duplicates
                    linkedin_url = company.get("linkedin_url", "")
                    if not linkedin_url.startswith("https://www.linkedin.com/company/"):
                        print(f"[LLM] Warning: Invalid LinkedIn URL format for {company.get('company_name')}: {linkedin_url}")
                        # Still include it, might work
                    
                    # Skip duplicate LinkedIn URLs
                    if linkedin_url in seen_linkedin_urls:
                        print(f"[LLM] Skipping duplicate LinkedIn URL: {linkedin_url}")
                        continue
                    seen_linkedin_urls.add(linkedin_url)
                    
                    valid_companies.append(company)
                
                print(f"[LLM] Validated {len(valid_companies)} out of {len(data)} companies")
                return valid_companies if valid_companies else None
            else:
                print("[LLM] Response is not a JSON array")
                return None
                
        except json.JSONDecodeError as e:
            print(f"[LLM] JSON parsing error: {e}")
            print(f"[LLM] Raw response: {response[:500]}...")
            return None
        except Exception as e:
            print(f"[LLM] Response parsing error: {e}")
            return None
    
    def _get_mock_companies(self) -> List[Dict]:
        """Return mock companies as fallback"""
        return [
            {
                "company_name": "TechVision AI Solutions",
                "linkedin_url": "https://www.linkedin.com/company/techvision-ai/",
                "industry": "Artificial Intelligence",
                "headquarters": "Bangalore, India",
                "employee_range": "51-200",
                "brief_description": "AI-powered business automation and machine learning solutions"
            },
            {
                "company_name": "DataFlow Dynamics",
                "linkedin_url": "https://www.linkedin.com/company/dataflow-dynamics/",
                "industry": "Data Analytics",
                "headquarters": "Mumbai, India", 
                "employee_range": "101-500",
                "brief_description": "Real-time data processing and analytics platform provider"
            },
            {
                "company_name": "CloudScale Technologies",
                "linkedin_url": "https://www.linkedin.com/company/cloudscale-tech/",
                "industry": "Cloud Computing",
                "headquarters": "Hyderabad, India",
                "employee_range": "201-500", 
                "brief_description": "Enterprise cloud infrastructure and migration services"
            },
            {
                "company_name": "SecureNet Systems",
                "linkedin_url": "https://www.linkedin.com/company/securenet-systems/",
                "industry": "Cybersecurity",
                "headquarters": "Pune, India",
                "employee_range": "51-200",
                "brief_description": "Advanced cybersecurity solutions for enterprise networks"
            },
            {
                "company_name": "IoT Innovations Hub",
                "linkedin_url": "https://www.linkedin.com/company/iot-innovations/",
                "industry": "Internet of Things",
                "headquarters": "Chennai, India",
                "employee_range": "101-500",
                "brief_description": "Industrial IoT platforms and smart device connectivity"
            }
        ]

# Example usage
if __name__ == "__main__":
    async def test_llm():
        llm = LLMService()
        
        test_prompt = """
Find 3 AI companies based in India with 50-200 employees. Return JSON array with:
{
  "company_name": "Company Name",
  "linkedin_url": "https://www.linkedin.com/company/handle/",
  "industry": "Primary industry",
  "headquarters": "City, Country", 
  "employee_range": "51-200",
  "brief_description": "One-line description"
}
"""
        
        companies = await llm.generate_companies(test_prompt)
        print(json.dumps(companies, indent=2))
    
    asyncio.run(test_llm())