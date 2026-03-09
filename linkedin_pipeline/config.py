"""
Configuration for LinkedIn Pipeline
Centralized settings and constants
"""

import os
from typing import Dict, Any

# Default configuration
DEFAULT_CONFIG = {
    # LLM Settings
    "llm": {
        "preferred_model": "gpt-4o",
        "temperature": 0.3,
        "max_tokens": 4000,
        "timeout": 120,
        "max_retries": 3
    },
    
    # Apify Settings
    "apify": {
        "actor_id": "ipHw77V2NMJPy8sbS",  # Working linkedin-company-detail actor
        "max_wait_time": 300,  # 5 minutes
        "check_interval": 10,  # seconds
        "use_proxy": True,
        "proxy_groups": ["RESIDENTIAL"]
    },
    
    # Pipeline Settings
    "pipeline": {
        "max_companies": 50,
        "min_company_name_length": 3,
        "linkedin_url_validation": True,
        "enable_fallback_mock": True
    },
    
    # API Endpoints
    "endpoints": {
        "openai": "https://api.openai.com/v1/chat/completions",
        "groq": "https://api.groq.com/openai/v1/chat/completions", 
        "apify": "https://api.apify.com/v2",
        "ollama": "http://127.0.0.1:11434"
    }
}

class LinkedInPipelineConfig:
    """Configuration manager for LinkedIn Pipeline"""
    
    def __init__(self):
        self.config = DEFAULT_CONFIG.copy()
        self._load_from_env()
    
    def _load_from_env(self):
        """Load configuration from environment variables"""
        
        # LLM configuration
        if os.getenv("LLM_MODEL"):
            self.config["llm"]["preferred_model"] = os.getenv("LLM_MODEL")
        
        if os.getenv("LLM_TEMPERATURE"):
            self.config["llm"]["temperature"] = float(os.getenv("LLM_TEMPERATURE", 0.3))
        
        if os.getenv("LLM_MAX_TOKENS"):
            self.config["llm"]["max_tokens"] = int(os.getenv("LLM_MAX_TOKENS", 4000))
        
        if os.getenv("LLM_TIMEOUT"):
            self.config["llm"]["timeout"] = int(os.getenv("LLM_TIMEOUT", 120))
        
        # Apify configuration
        if os.getenv("APIFY_ACTOR_ID"):
            self.config["apify"]["actor_id"] = os.getenv("APIFY_ACTOR_ID")
        
        if os.getenv("APIFY_MAX_WAIT"):
            self.config["apify"]["max_wait_time"] = int(os.getenv("APIFY_MAX_WAIT", 300))
        
        # Pipeline configuration
        if os.getenv("MAX_COMPANIES"):
            self.config["pipeline"]["max_companies"] = int(os.getenv("MAX_COMPANIES", 50))
        
        # Endpoint overrides
        if os.getenv("OLLAMA_API_URL"):
            self.config["endpoints"]["ollama"] = os.getenv("OLLAMA_API_URL")
    
    def get(self, key_path: str, default: Any = None) -> Any:
        """Get configuration value using dot notation (e.g., 'llm.temperature')"""
        keys = key_path.split(".")
        value = self.config
        
        for key in keys:
            if isinstance(value, dict) and key in value:
                value = value[key]
            else:
                return default
        
        return value
    
    def set(self, key_path: str, value: Any):
        """Set configuration value using dot notation"""
        keys = key_path.split(".")
        config_ref = self.config
        
        # Navigate to parent dict
        for key in keys[:-1]:
            if key not in config_ref:
                config_ref[key] = {}
            config_ref = config_ref[key]
        
        # Set the value
        config_ref[keys[-1]] = value
    
    def to_dict(self) -> Dict:
        """Return configuration as dictionary"""
        return self.config.copy()
    
    def is_api_available(self, api_name: str) -> bool:
        """Check if API is properly configured"""
        
        api_key_mapping = {
            "openai": "OPENAI_API_KEY",
            "groq": "GROQ_API_KEY", 
            "gemini": "GEMINI_API_KEY",
            "apify": "APIFY_API_KEY"
        }
        
        if api_name in api_key_mapping:
            return bool(os.getenv(api_key_mapping[api_name]))
        elif api_name == "ollama":
            # Ollama doesn't need API key, just check if URL is set
            return True
        else:
            return False

# Global configuration instance
config = LinkedInPipelineConfig()

# Convenience functions
def get_config(key_path: str, default: Any = None) -> Any:
    """Get configuration value"""
    return config.get(key_path, default)

def set_config(key_path: str, value: Any):
    """Set configuration value"""
    config.set(key_path, value)

def is_api_available(api_name: str) -> bool:
    """Check if API is available"""
    return config.is_api_available(api_name)

# Export for external use
__all__ = [
    "config",
    "get_config", 
    "set_config",
    "is_api_available",
    "LinkedInPipelineConfig"
]