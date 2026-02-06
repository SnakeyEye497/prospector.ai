"use client";

import { Suspense, useState, useEffect } from "react";
import { useSearchParams } from "next/navigation";
import AdvancedSearch from "../components/AdvancedSearch";
import CompanyResults from "../components/CompanyResults";

const UNIFIED_API_URL = "http://127.0.0.1:8003";

export default function Home() {
  const searchParams = useSearchParams();
  const [searchResults, setSearchResults] = useState(null);
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState(null);

  // Extract search parameters
  const params = {
    company: searchParams.get("company") || "",
    incIndustries: searchParams.get("incIndustries") || "",
    excIndustries: searchParams.get("excIndustries") || "",
    reqKeywords: searchParams.get("reqKeywords") || "",
    excKeywords: searchParams.get("excKeywords") || "",
    minEmployees: searchParams.get("minEmployees") ? parseInt(searchParams.get("minEmployees")) : null,
    maxEmployees: searchParams.get("maxEmployees") ? parseInt(searchParams.get("maxEmployees")) : null,
    targetCountries: searchParams.get("targetCountries") || "",
    excCountries: searchParams.get("excCountries") || "",
    certifications: searchParams.get("certifications") || "",
    productCategories: searchParams.get("productCategories") || "",
  };

  const hasActiveFilters = Object.values(params).some(val => val && val !== "");

  // Function to call the unified API
  const searchCompanies = async (searchFilters) => {
    setLoading(true);
    setError(null);
    
    try {
      console.log("Calling unified API with filters:", searchFilters);
      
      const response = await fetch(`${UNIFIED_API_URL}/search`, {
        method: "POST",
        headers: {
          "Content-Type": "application/json",
        },
        body: JSON.stringify({
          ...searchFilters,
          maxResults: 20, // Limit to 20 companies for demo
        }),
      });

      if (!response.ok) {
        const errorData = await response.json();
        throw new Error(errorData.error_message || `HTTP error! status: ${response.status}`);
      }

      const data = await response.json();
      console.log("API Response:", data);
      
      if (data.status === "error") {
        throw new Error(data.error_message);
      }
      
      setSearchResults(data);
    } catch (err) {
      console.error("Search error:", err);
      setError(err.message);
    } finally {
      setLoading(false);
    }
  };

  // Trigger search when URL parameters change
  useEffect(() => {
    if (hasActiveFilters) {
      searchCompanies(params);
    }
  }, [searchParams]);

  return (
    <main className="min-h-screen bg-gray-50 flex flex-col items-center py-12 px-4">
      {/* Header */}
      <div className="text-center mb-10 max-w-2xl">
        <h1 className="text-4xl font-extrabold text-gray-900 mb-2">
          Prospector.ai
        </h1>
        <p className="text-gray-500">AI-Powered Company Discovery & Intelligence Platform</p>
      </div>

      {/* Search Interface */}
      <div className="w-full mb-12">
        <Suspense
          fallback={<div className="text-center p-4">Loading Search...</div>}
        >
          <AdvancedSearch />
        </Suspense>
      </div>

      {/* Error Display */}
      {error && (
        <div className="w-full max-w-7xl bg-red-50 border border-red-200 rounded-xl p-6 mb-6">
          <div className="flex items-center">
            <div className="flex-shrink-0">
              <svg className="h-5 w-5 text-red-400" viewBox="0 0 20 20" fill="currentColor">
                <path fillRule="evenodd" d="M10 18a8 8 0 100-16 8 8 0 000 16zM8.707 7.293a1 1 0 00-1.414 1.414L8.586 10l-1.293 1.293a1 1 0 101.414 1.414L10 11.414l1.293 1.293a1 1 0 001.414-1.414L11.414 10l1.293-1.293a1 1 0 00-1.414-1.414L10 8.586 8.707 7.293z" clipRule="evenodd" />
              </svg>
            </div>
            <div className="ml-3">
              <h3 className="text-sm font-medium text-red-800">Search Error</h3>
              <p className="text-sm text-red-700">{error}</p>
            </div>
          </div>
        </div>
      )}

      {/* Active Filters Display */}
      {hasActiveFilters && !loading && !error && (
        <div className="w-full text-black max-w-7xl animate-fade-in-up">
          <div className="bg-white text-black p-4 rounded-xl border border-gray-200 shadow-sm mb-6 flex flex-wrap gap-3 items-center">
            <span className="text-xs font-bold text-black uppercase tracking-wider mr-2">
              Active Filters:
            </span>
            <FilterBadge label="Company" value={params.company} />
            <FilterBadge label="Industries" value={params.incIndustries} />
            <FilterBadge label="Keywords" value={params.reqKeywords} />
            <FilterBadge label="Countries" value={params.targetCountries} />
            <FilterBadge label="Certifications" value={params.certifications} />
            <FilterBadge label="Products" value={params.productCategories} />
            {params.minEmployees && (
              <FilterBadge label="Min Employees" value={params.minEmployees.toString()} />
            )}
            {params.maxEmployees && (
              <FilterBadge label="Max Employees" value={params.maxEmployees.toString()} />
            )}
          </div>
        </div>
      )}

      {/* Results Display */}
      {(loading || searchResults || error) && (
        <CompanyResults 
          searchResults={searchResults} 
          loading={loading} 
        />
      )}

      {/* Pipeline Status */}
      {hasActiveFilters && (
        <div className="mt-8 text-center">
          <div className="inline-flex items-center px-4 py-2 bg-blue-50 border border-blue-200 rounded-full text-sm text-blue-700">
            <span className="mr-2">🔄</span>
            Pipeline: Frontend Filters → SERP API → Web Scraper → LLM Analysis → Structured Results
          </div>
        </div>
      )}
    </main>
  );
}

function FilterBadge({ label, value }) {
  if (!value) return null;
  
  return (
    <span className="inline-flex items-center px-3 py-1 rounded-full text-xs font-medium bg-blue-100 text-blue-800">
      <span className="mr-1 font-semibold">{label}:</span>
      <span className="truncate max-w-32">{value}</span>
    </span>
  );
}


