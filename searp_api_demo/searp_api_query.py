"""
SERP API Module V2 - Smart Company Discovery with Advanced Querying

Features:
- Advanced query operators to avoid listicles
- Multi-stage search strategy
- Result filtering to get actual company websites
- LinkedIn/Crunchbase integration
- Google Maps API for local businesses

Installation:
pip install fastapi uvicorn serpapi google-search-results pydantic
"""

from fastapi import FastAPI, HTTPException
from pydantic import BaseModel
from typing import List, Dict, Optional, Any
import os
import json
from datetime import datetime
import re
from serpapi.google_search import GoogleSearch
import time
from urllib.parse import urlparse
from dotenv import load_dotenv

# Load environment variables from .env file
load_dotenv(dotenv_path=os.path.join(os.path.dirname(__file__), "..", ".env"))

app = FastAPI(title="SERP API V2 - Smart Company Discovery")


class SearchFilters(BaseModel):
    """User configuration for company search"""
    included_industries: Optional[List[str]] = None
    excluded_industries: Optional[List[str]] = None
    required_keywords: Optional[List[str]] = None
    excluded_keywords: Optional[List[str]] = None
    min_employee_size: Optional[str] = None
    max_employee_size: Optional[str] = None
    target_countries: Optional[List[str]] = None
    excluded_countries: Optional[List[str]] = None
    required_certifications: Optional[List[str]] = None
    required_product_categories: Optional[List[str]] = None
    target_market: Optional[str] = None
    
    # Search settings
    max_results: Optional[int] = 50
    language: Optional[str] = "en"
    region: Optional[str] = None
    use_linkedin: Optional[bool] = True
    use_google_maps: Optional[bool] = True


class SmartQueryEngine:
    """
    Advanced query formulation with SERP operators
    
    Key strategies:
    1. Use negative operators to exclude listicles (-list -top -forbes -ranking)
    2. Use site-specific searches (LinkedIn, Crunchbase)
    3. Use location-based operators
    4. Use inurl: and intitle: operators
    5. Multi-stage refinement
    """
    
    # Blacklist patterns to avoid
    LISTICLE_BLACKLIST = [
        '-"top 10"', '-"top 5"', '-"best companies"', 
        '-list', '-ranking', '-forbes', '-inc.com',
        '-"companies to watch"', '-directory', '-reviews'
    ]
    
    # Domains that are just directories/listicles
    DIRECTORY_DOMAINS = [
        'forbes.com', 'inc.com', 'entrepreneur.com', 
        'businessinsider.com', 'techcrunch.com',
        'clutch.co', 'g2.com', 'capterra.com',
        'indeed.com', 'glassdoor.com'
    ]
    
    @staticmethod
    def generate_smart_queries(filters: SearchFilters) -> List[Dict[str, str]]:
        """
        Generate intelligent, targeted search queries
        """
        
        queries = []
        
        industries = filters.included_industries or []
        countries = filters.target_countries or []
        keywords = filters.required_keywords or []
        certifications = filters.required_certifications or []
        
        # STRATEGY 1: LinkedIn Company Search (Most reliable)
        # This gives us actual company profiles, not listicles
        if filters.use_linkedin and industries:
            for industry in industries[:3]:
                # Basic LinkedIn search
                query = f'site:linkedin.com/company "{industry}"'
                
                if countries:
                    for country in countries[:2]:
                        queries.append({
                            'query': f'{query} "{country}"',
                            'type': 'linkedin_company',
                            'priority': 'critical',
                            'expected_result': 'company_profile'
                        })
                else:
                    queries.append({
                        'query': query,
                        'type': 'linkedin_company',
                        'priority': 'critical',
                        'expected_result': 'company_profile'
                    })
        
        # STRATEGY 2: Reverse lookup - Search for job postings
        # Companies with careers pages are actively hiring
        if industries and countries:
            for industry in industries[:2]:
                for country in countries[:2]:
                    query = f'"{industry}" jobs in "{country}" site:*.com/careers -indeed -linkedin -glassdoor'
                    queries.append({
                        'query': query,
                        'type': 'careers_page',
                        'priority': 'high',
                        'expected_result': 'company_website'
                    })
        
        # STRATEGY 3: Google Maps / Local Business Search
        if filters.use_google_maps and industries and countries:
            for industry in industries[:2]:
                for country in countries[:1]:
                    queries.append({
                        'query': f'{industry} companies near {country}',
                        'type': 'google_maps',
                        'priority': 'high',
                        'expected_result': 'local_business',
                        'search_type': 'maps'  # Special flag for Maps API
                    })
        
        # STRATEGY 4: Certification-based search (very specific)
        if certifications and industries:
            for cert in certifications[:2]:
                for industry in industries[:2]:
                    # Search for certification pages on company websites
                    query = f'"{cert}" certified "{industry}" inurl:about OR inurl:certifications'
                    
                    # Add negative operators
                    blacklist = ' '.join(SmartQueryEngine.LISTICLE_BLACKLIST)
                    query += f' {blacklist}'
                    
                    if countries:
                        query += f' "{countries[0]}"'
                    
                    queries.append({
                        'query': query,
                        'type': 'certification_verified',
                        'priority': 'high',
                        'expected_result': 'company_website'
                    })
        
        # STRATEGY 5: Product/Service specific search
        # Search for companies selling specific products
        if keywords and industries:
            for keyword in keywords[:2]:
                for industry in industries[:2]:
                    query = f'"{keyword}" "{industry}" (inurl:products OR inurl:solutions OR inurl:services)'
                    
                    # Exclude listicles
                    blacklist = ' '.join(SmartQueryEngine.LISTICLE_BLACKLIST)
                    query += f' {blacklist}'
                    
                    if countries:
                        query += f' "{countries[0]}"'
                    
                    queries.append({
                        'query': query,
                        'type': 'product_search',
                        'priority': 'medium',
                        'expected_result': 'company_website'
                    })
        
        # STRATEGY 6: Press releases / News mentions
        # Companies mentioned in recent news
        if industries and countries:
            for industry in industries[:1]:
                for country in countries[:1]:
                    query = f'"{industry}" company "{country}" (inurl:press OR inurl:news OR inurl:blog) -forbes -techcrunch'
                    queries.append({
                        'query': query,
                        'type': 'news_mention',
                        'priority': 'medium',
                        'expected_result': 'company_website'
                    })
        
        # STRATEGY 7: Crunchbase search (for startups)
        if industries:
            for industry in industries[:2]:
                query = f'site:crunchbase.com/organization "{industry}"'
                
                if countries:
                    query += f' "{countries[0]}"'
                
                queries.append({
                    'query': query,
                    'type': 'crunchbase',
                    'priority': 'high',
                    'expected_result': 'startup_profile'
                })
        
        # STRATEGY 8: Domain-specific search
        # Search for "About Us" pages (every company has one)
        if industries and countries:
            for industry in industries[:2]:
                for country in countries[:1]:
                    query = f'"{industry}" "{country}" (intitle:"about us" OR inurl:about)'
                    
                    # Exclude known directories
                    for domain in SmartQueryEngine.DIRECTORY_DOMAINS[:5]:
                        query += f' -site:{domain}'
                    
                    queries.append({
                        'query': query,
                        'type': 'about_page',
                        'priority': 'medium',
                        'expected_result': 'company_website'
                    })
        
        # STRATEGY 9: Contact page search
        # Companies with public contact pages
        if industries and countries:
            for industry in industries[:1]:
                for country in countries[:1]:
                    query = f'"{industry}" "{country}" (inurl:contact OR intitle:contact)'
                    
                    # Exclude directories
                    query += ' -directory -listing -reviews'
                    
                    queries.append({
                        'query': query,
                        'type': 'contact_page',
                        'priority': 'low',
                        'expected_result': 'company_website'
                    })
        
        # Remove duplicates
        seen = set()
        unique_queries = []
        for q in queries:
            query_text = q['query'].lower()
            if query_text not in seen:
                seen.add(query_text)
                unique_queries.append(q)
        
        # Sort by priority
        priority_order = {'critical': 0, 'high': 1, 'medium': 2, 'low': 3}
        unique_queries.sort(key=lambda x: priority_order[x['priority']])
        
        return unique_queries


class AdvancedSERPSearcher:
    """Enhanced SERP searcher with filtering"""
    
    def __init__(self, api_key: str):
        self.api_key = api_key
    
    def search(self, query: str, num_results: int = 10, region: str = None, 
               search_type: str = 'web') -> Dict:
        """
        Execute search with smart filtering
        """
        
        params = {
            "api_key": self.api_key,
            "num": num_results,
            "hl": "en",
        }
        
        if region:
            params["gl"] = region
        
        # Different search types
        if search_type == 'maps':
            params["engine"] = "google_maps"
            params["q"] = query
            params["type"] = "search"
        else:
            params["engine"] = "google"
            params["q"] = query
        
        try:
            search = GoogleSearch(params)
            results = search.get_dict()
            
            # Debug: Print what SERP API returned
            if 'error' in results:
                print(f"   SERP API ERROR: {results.get('error')}")
            organic_count = len(results.get('organic_results', []))
            print(f"   Raw results: {organic_count} organic, keys: {list(results.keys())[:5]}")
            
            return results
        except Exception as e:
            print(f"Search failed: {e}")
            import traceback
            traceback.print_exc()
            return {}
    
    def extract_and_filter_companies(self, search_results: Dict, 
                                     query_info: Dict) -> List[Dict]:
        """
        Extract companies and filter out listicles/directories
        """
        
        companies = []
        
        # Handle Google Maps results
        if query_info.get('search_type') == 'maps':
            return self._extract_maps_results(search_results, query_info)
        
        # Regular search results
        organic_results = search_results.get('organic_results', [])
        
        for result in organic_results:
            # Filter out known directories and listicles
            if self._is_listicle_or_directory(result):
                print(f" Skipping listicle: {result.get('title', '')[:50]}")
                continue
            
            company = self._extract_company_info(result, query_info)
            
            if company:
                companies.append(company)
        
        # Extract knowledge graph
        kg_company = self._extract_knowledge_graph(search_results, query_info)
        if kg_company:
            companies.append(kg_company)
        
        return companies
    
    def _is_listicle_or_directory(self, result: Dict) -> bool:
        """
        Detect if result is a listicle or directory (not actual company)
        """
        
        title = result.get('title', '').lower()
        link = result.get('link', '').lower()
        snippet = result.get('snippet', '').lower()
        
        # Check domain blacklist
        domain = urlparse(link).netloc.replace('www.', '')
        if domain in SmartQueryEngine.DIRECTORY_DOMAINS:
            return True
        
        # Check for listicle patterns in title
        listicle_patterns = [
            r'top \d+', r'best \d+', r'\d+ best', r'\d+ companies',
            r'companies to watch', r'leading companies', r'ranking',
            r'list of', r'directory', r'marketplace', r'comparison',
            r'reviews of', r'guide to'
        ]
        
        for pattern in listicle_patterns:
            if re.search(pattern, title):
                return True
        
        # Check snippet for multiple company mentions (sign of a list)
        # If snippet mentions many companies, it's likely a listicle
        company_mentions = len(re.findall(r'\b[A-Z][a-z]+(?:\s[A-Z][a-z]+)*\b', snippet))
        if company_mentions > 5:
            return True
        
        return False
    
    def _extract_company_info(self, result: Dict, query_info: Dict) -> Optional[Dict]:
        """Extract company information from a single search result"""
        
        link = result.get('link', '')
        if not link:
            return None
        
        domain = urlparse(link).netloc.replace('www.', '')
        
        company = {
            'query_used': query_info['query'],
            'query_type': query_info['type'],
            'expected_result': query_info['expected_result'],
            'found_at': datetime.now().isoformat(),
            'source_type': self._determine_source_type(link),
        }
        
        # Basic info
        company['title'] = result.get('title', '')
        company['link'] = link
        company['domain'] = domain
        company['snippet'] = result.get('snippet', '')
        
        # Extract company name
        if 'linkedin.com/company' in link:
            # LinkedIn: extract from URL
            match = re.search(r'linkedin\.com/company/([^/?]+)', link)
            if match:
                company['company_name'] = match.group(1).replace('-', ' ').title()
                company['linkedin_profile'] = link
        elif 'crunchbase.com/organization' in link:
            # Crunchbase: extract from URL
            match = re.search(r'crunchbase\.com/organization/([^/?]+)', link)
            if match:
                company['company_name'] = match.group(1).replace('-', ' ').title()
                company['crunchbase_profile'] = link
        else:
            # Regular website: extract from title
            company['company_name'] = self._extract_company_name(result.get('title', ''), domain)
        
        # Extract contact info from snippet
        emails = re.findall(r'[A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+\.[A-Za-z]{2,}', 
                          result.get('snippet', ''))
        if emails:
            company['emails_found'] = list(set(emails))
        
        phones = re.findall(r'\+?[\d\s\-\(\)]{10,}', result.get('snippet', ''))
        clean_phones = [p for p in phones if len(re.sub(r'\D', '', p)) >= 10]
        if clean_phones:
            company['phones_found'] = list(set(clean_phones))
        
        # Extract location
        location = self._extract_location(result.get('snippet', ''))
        if location:
            company['detected_location'] = location
        
        return company
    
    def _extract_maps_results(self, search_results: Dict, query_info: Dict) -> List[Dict]:
        """Extract results from Google Maps search"""
        
        companies = []
        local_results = search_results.get('local_results', [])
        
        for result in local_results:
            company = {
                'query_used': query_info['query'],
                'query_type': query_info['type'],
                'expected_result': 'local_business',
                'found_at': datetime.now().isoformat(),
                'source_type': 'google_maps',
            }
            
            company['company_name'] = result.get('title', '')
            company['address'] = result.get('address', '')
            company['phone'] = result.get('phone', '')
            company['website'] = result.get('website', '')
            company['rating'] = result.get('rating')
            company['reviews'] = result.get('reviews')
            company['type'] = result.get('type', '')
            
            # Extract domain from website
            if company['website']:
                domain = urlparse(company['website']).netloc.replace('www.', '')
                company['domain'] = domain
                company['link'] = company['website']
            
            # GPS coordinates
            if 'gps_coordinates' in result:
                company['coordinates'] = result['gps_coordinates']
            
            companies.append(company)
        
        return companies
    
    def _extract_knowledge_graph(self, search_results: Dict, query_info: Dict) -> Optional[Dict]:
        """Extract from knowledge graph (for major companies)"""
        
        kg = search_results.get('knowledge_graph', {})
        if not kg:
            return None
        
        company = {
            'query_used': query_info['query'],
            'query_type': 'knowledge_graph',
            'expected_result': 'major_company',
            'source_type': 'knowledge_graph',
            'found_at': datetime.now().isoformat(),
        }
        
        company['company_name'] = kg.get('title', '')
        company['description'] = kg.get('description', '')
        company['link'] = kg.get('website', '')
        company['type'] = kg.get('type', '')
        
        if company['link']:
            company['domain'] = urlparse(company['link']).netloc.replace('www.', '')
        
        # Extract additional structured data
        if 'headquarters' in kg:
            company['headquarters'] = kg['headquarters']
        if 'founded' in kg:
            company['founded_year'] = kg['founded']
        if 'ceo' in kg:
            company['ceo'] = kg['ceo']
        if 'founders' in kg:
            company['founders'] = kg['founders']
        
        return company
    
    def _determine_source_type(self, link: str) -> str:
        """Determine the type of source"""
        
        if 'linkedin.com/company' in link:
            return 'linkedin'
        elif 'crunchbase.com/organization' in link:
            return 'crunchbase'
        elif any(domain in link for domain in SmartQueryEngine.DIRECTORY_DOMAINS):
            return 'directory'
        else:
            return 'company_website'
    
    def _extract_company_name(self, title: str, domain: str) -> str:
        """Extract clean company name from title or domain"""
        
        # List of generic page titles that should be replaced with domain name
        GENERIC_TITLES = [
            'home', 'welcome', 'official', 'about', 'about us', 'contact', 'contact us',
            'careers', 'jobs', 'products', 'services', 'solutions', 'pricing',
            'login', 'sign in', 'register', 'blog', 'news', 'updates',
            'support', 'help', 'faq', 'privacy', 'terms', 'legal',
            'company', 'our company', 'who we are', 'what we do'
        ]
        
        # Clean the title first
        original_title = title
        
        # Remove common suffixes after pipe, dash, or em-dash
        title = re.sub(r'\s*[-|–—]\s*.+$', '', title)
        title = re.sub(r'\s*\|\s*.+$', '', title)
        
        # Remove page type indicators at the start or end
        title = re.sub(r'^(About|Contact|Home|Products|Services|Careers|Jobs)\s*[-|:]\s*', '', title, flags=re.I)
        title = re.sub(r'\s*[-|:]\s*(About|Contact|Home|Products|Services|Careers|Jobs).*$', '', title, flags=re.I)
        
        # Remove company type suffixes
        title = re.sub(r'\s+(Inc\.?|LLC|Ltd\.?|Corporation|Corp\.?|Company|Co\.?|LLP|Limited|Pvt\.?|Private)$', 
                      '', title, flags=re.IGNORECASE)
        
        title = title.strip()
        
        # Check if title is generic and should be replaced with domain-based name
        if len(title) < 3 or title.lower() in GENERIC_TITLES:
            # Extract company name from domain
            domain_name = domain.split('.')[0]  # Get first part before TLD
            # Clean up domain name
            domain_name = re.sub(r'[-_]', ' ', domain_name)  # Replace hyphens/underscores with spaces
            title = domain_name.title()
        
        # Additional cleanup
        title = re.sub(r'\s+', ' ', title).strip()
        
        # If still too short, use domain
        if len(title) < 2:
            domain_name = domain.split('.')[0]
            title = domain_name.replace('-', ' ').replace('_', ' ').title()
        
        return title
    
    def _extract_location(self, text: str) -> Optional[str]:
        """Extract location from text"""
        
        # Pattern: City, State/Country
        pattern = r'\b([A-Z][a-z]+(?:\s[A-Z][a-z]+)*),\s*([A-Z]{2,}|[A-Z][a-z]+(?:\s[A-Z][a-z]+)*)\b'
        matches = re.findall(pattern, text)
        
        if matches:
            return f"{matches[0][0]}, {matches[0][1]}"
        
        return None


class SmartCompanyDiscovery:
    """Main discovery engine with advanced filtering"""
    
    def __init__(self, serp_api_key: str):
        self.query_engine = SmartQueryEngine()
        self.serp_searcher = AdvancedSERPSearcher(serp_api_key)
    
    def discover(self, filters: SearchFilters) -> Dict[str, Any]:
        """Execute smart discovery process"""
        
        start_time = time.time()
        
        print(f"\n{'='*70}")
        print(f"SMART COMPANY DISCOVERY ENGINE V2")
        print(f"{'='*70}\n")
        
        # Step 1: Generate smart queries
        print("Step 1: Generating intelligent search queries...")
        queries = self.query_engine.generate_smart_queries(filters)
        print(f" Generated {len(queries)} targeted queries")
        print(f" Strategies: {set(q['type'] for q in queries)}")
        
        # Step 2: Execute searches with filtering
        print(f"\nStep 2: Executing searches with smart filtering...")
        
        all_companies = []
        queries_to_execute = min(15, len(queries))  # Limit to avoid rate limits
        results_per_query = max(5, filters.max_results // queries_to_execute)
        
        for i, query_info in enumerate(queries[:queries_to_execute]):
            print(f"\n   [{i+1}/{queries_to_execute}] {query_info['type']}")
            print(f"   Query: {query_info['query'][:80]}...")
            
            search_type = query_info.get('search_type', 'web')
            
            search_results = self.serp_searcher.search(
                query=query_info['query'],
                num_results=results_per_query,
                region=filters.region,
                search_type=search_type
            )
            
            if search_results:
                companies = self.serp_searcher.extract_and_filter_companies(
                    search_results, query_info
                )
                all_companies.extend(companies)
                print(f"  Found {len(companies)} valid companies (filtered out listicles)")
            
            # Rate limiting
            time.sleep(1.5)
        
        # Step 3: Advanced deduplication
        print(f"\nStep 3: Deduplicating and enriching...")
        unique_companies = self._smart_deduplicate(all_companies)
        print(f"   {len(all_companies)} total → {len(unique_companies)} unique")
        
        # Step 4: Categorize results
        categorized = self._categorize_results(unique_companies)
        
        # Step 5: Quality scoring
        print(f"\nStep 4: Calculating quality scores...")
        scored_companies = self._score_companies(unique_companies, filters)
        
        processing_time = round(time.time() - start_time, 2)
        
        result = {
            'discovery_metadata': {
                'queries_generated': len(queries),
                'queries_executed': queries_to_execute,
                'total_results': len(all_companies),
                'unique_companies': len(unique_companies),
                'linkedin_profiles': categorized['linkedin'],
                'crunchbase_profiles': categorized['crunchbase'],
                'company_websites': categorized['websites'],
                'google_maps_results': categorized['maps'],
                'processing_time_seconds': processing_time,
                'timestamp': datetime.now().isoformat(),
            },
            'queries_used': [
                {'query': q['query'], 'type': q['type']} 
                for q in queries[:queries_to_execute]
            ],
            'companies': scored_companies,
            'filters_applied': filters.dict(exclude_none=True),
        }
        
        print(f"\n{'='*70}")
        print(f"DISCOVERY COMPLETE")
        print(f"{'='*70}")
        print(f"Companies found: {len(unique_companies)}")
        print(f"LinkedIn: {categorized['linkedin']}")
        print(f"Crunchbase: {categorized['crunchbase']}")
        print(f"Websites: {categorized['websites']}")
        print(f"Google Maps: {categorized['maps']}")
        print(f"Time: {processing_time}s")
        print(f"{'='*70}\n")
        
        return result
    
    def _smart_deduplicate(self, companies: List[Dict]) -> List[Dict]:
        """Advanced deduplication with data merging"""
        
        seen_domains = {}
        seen_names = {}
        unique = []
        
        for company in companies:
            domain = company.get('domain', '')
            name = company.get('company_name', '').lower()
            
            # Skip if no identifier
            if not domain and not name:
                continue
            
            # Check domain match
            if domain and domain in seen_domains:
                existing = seen_domains[domain]
                self._merge_company_data(existing, company)
                continue
            
            # Check name match (fuzzy)
            matched = False
            if name:
                for existing_name, existing_company in seen_names.items():
                    if self._names_similar(name, existing_name):
                        self._merge_company_data(existing_company, company)
                        matched = True
                        break
            
            if matched:
                continue
            
            # New company
            unique.append(company)
            if domain:
                seen_domains[domain] = company
            if name:
                seen_names[name] = company
        
        return unique
    
    def _merge_company_data(self, existing: Dict, new: Dict):
        """Merge data from duplicate company entries"""
        
        # Merge emails
        existing_emails = set(existing.get('emails_found', []))
        new_emails = set(new.get('emails_found', []))
        if new_emails:
            existing['emails_found'] = list(existing_emails | new_emails)
        
        # Merge phones
        existing_phones = set(existing.get('phones_found', []))
        new_phones = set(new.get('phones_found', []))
        if new_phones:
            existing['phones_found'] = list(existing_phones | new_phones)
        
        # Add LinkedIn if found
        if new.get('linkedin_profile') and not existing.get('linkedin_profile'):
            existing['linkedin_profile'] = new['linkedin_profile']
        
        # Add Crunchbase if found
        if new.get('crunchbase_profile') and not existing.get('crunchbase_profile'):
            existing['crunchbase_profile'] = new['crunchbase_profile']
        
        # Update location if better source
        if new.get('detected_location') and not existing.get('detected_location'):
            existing['detected_location'] = new['detected_location']
    
    def _names_similar(self, name1: str, name2: str) -> bool:
        """Check if two company names are similar"""
        
        # Simple similarity: check if one contains the other
        if name1 in name2 or name2 in name1:
            return True
        
        # Check if main words match
        words1 = set(name1.split())
        words2 = set(name2.split())
        
        overlap = len(words1 & words2)
        min_len = min(len(words1), len(words2))
        
        return overlap / min_len > 0.6 if min_len > 0 else False
    
    def _categorize_results(self, companies: List[Dict]) -> Dict[str, int]:
        """Categorize results by source type"""
        
        counts = {
            'linkedin': 0,
            'crunchbase': 0,
            'websites': 0,
            'maps': 0,
        }
        
        for company in companies:
            source = company.get('source_type', '')
            if source == 'linkedin':
                counts['linkedin'] += 1
            elif source == 'crunchbase':
                counts['crunchbase'] += 1
            elif source == 'google_maps':
                counts['maps'] += 1
            elif source == 'company_website':
                counts['websites'] += 1
        
        return counts
    
    def _score_companies(self, companies: List[Dict], filters: SearchFilters) -> List[Dict]:
        """Calculate quality score for each company"""
        
        for company in companies:
            score = 0.0
            
            # Has website/domain
            if company.get('domain'):
                score += 0.2
            
            # Has LinkedIn profile
            if company.get('linkedin_profile'):
                score += 0.2
            
            # Has contact info
            if company.get('emails_found') or company.get('phones_found'):
                score += 0.15
            
            # Has location
            if company.get('detected_location') or company.get('address'):
                score += 0.15
            
            # Source quality
            source = company.get('source_type', '')
            if source in ['linkedin', 'crunchbase', 'knowledge_graph']:
                score += 0.2
            elif source == 'company_website':
                score += 0.1
            
            # Has multiple data points
            data_points = sum([
                bool(company.get('domain')),
                bool(company.get('company_name')),
                bool(company.get('emails_found')),
                bool(company.get('phones_found')),
                bool(company.get('detected_location')),
                bool(company.get('linkedin_profile')),
            ])
            
            if data_points >= 4:
                score += 0.1
            
            company['quality_score'] = round(min(1.0, score), 2)
        
        # Sort by quality score
        companies.sort(key=lambda x: x.get('quality_score', 0), reverse=True)
        
        return companies


# API Endpoints

@app.post('/discover_companies_smart')
def discover_companies_smart(filters: SearchFilters):
    """Smart company discovery with advanced filtering"""
    
    serp_api_key = os.getenv('SERPAPI_KEY')
    
    if not serp_api_key:
        raise HTTPException(
            status_code=500,
            detail="SERPAPI_KEY environment variable not set. Get one from https://serpapi.com/"
        )
    
    try:
        engine = SmartCompanyDiscovery(serp_api_key)
        results = engine.discover(filters)
        
        # Save results
        output_dir = 'serp_results'
        os.makedirs(output_dir, exist_ok=True)
        
        timestamp = datetime.now().strftime('%Y%m%d_%H%M%S')
        output_file = f"{output_dir}/smart_discovery_{timestamp}.json"
        
        with open(output_file, 'w', encoding='utf-8') as f:
            json.dump(results, f, indent=2, ensure_ascii=False)
        
        results['saved_to'] = output_file
        
        return results
        
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Discovery failed: {str(e)}")


@app.post('/preview_queries')
def preview_queries(filters: SearchFilters):
    """Preview queries that will be generated (no API calls)"""
    
    engine = SmartQueryEngine()
    queries = engine.generate_smart_queries(filters)
    
    return {
        'total_queries': len(queries),
        'queries_by_type': {},
        'queries': queries,
        'note': 'These are the exact queries that will be used. Notice the operators to exclude listicles.'
    }


@app.get('/health')
def health():
    return {
        'status': 'healthy',
        'service': 'SERP API V2 - Smart Discovery',
        'serpapi_configured': bool(os.getenv('SERPAPI_KEY')),
        'features': [
            'Advanced query operators',
            'Listicle filtering',
            'LinkedIn/Crunchbase integration',
            'Google Maps support',
            'Quality scoring'
        ]
    }


if __name__ == '__main__':
    import uvicorn
    
    print('SERP API V2 - Smart Discovery Starting...')
    print('=' * 70)
    print('Endpoint: http://127.0.0.1:8002/discover_companies_smart')
    print('Preview: http://127.0.0.1:8002/preview_queries')
    print('=' * 70)
    print('\nKEY IMPROVEMENTS:')
    print('   Excludes listicles and directories')
    print('   Uses advanced SERP operators')
    print('   Multi-source search (LinkedIn, Maps, Crunchbase)')
    print('   Smart filtering and deduplication')
    print('   Quality scoring')
    print('\nRequired: SERPAPI_KEY environment variable')
    print('   Get yours from: https://serpapi.com/')
    print('\nExample:')
    print('''
    curl -X POST http://127.0.0.1:8002/discover_companies_smart \\
      -H "Content-Type: application/json" \\
      -d '{
        "included_industries": ["AI", "Machine Learning"],
        "target_countries": ["India", "USA"],
        "min_employee_size": "51-200",
        "use_linkedin": true,
        "use_google_maps": true,
        "max_results": 50
      }'
    ''')
    print('=' * 70)
    
    uvicorn.run(app, host='0.0.0.0', port=8002)