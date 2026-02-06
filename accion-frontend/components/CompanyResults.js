"use client";

import { useState } from "react";

export default function CompanyResults({ searchResults, loading }) {
  const [sortField, setSortField] = useState("company_name");
  const [sortDirection, setSortDirection] = useState("asc");
  const [selectedCompany, setSelectedCompany] = useState(null);

  if (loading) {
    return (
      <div className="w-full max-w-7xl bg-white rounded-xl shadow-lg p-8">
        <div className="flex items-center justify-center">
          <div className="animate-spin rounded-full h-12 w-12 border-b-2 border-blue-600"></div>
          <span className="ml-4 text-lg text-gray-600">
            Discovering companies... This may take a few minutes.
          </span>
        </div>
        <div className="mt-4 text-sm text-gray-500 text-center">
          Pipeline: SERP API → Web Scraping → AI Analysis → Structured Results
        </div>
      </div>
    );
  }

  if (!searchResults || !searchResults.results || searchResults.results.length === 0) {
    return (
      <div className="w-full max-w-7xl bg-white rounded-xl shadow-lg p-8 text-center">
        <div className="text-gray-500">
          <svg className="mx-auto h-12 w-12 text-gray-400" fill="none" viewBox="0 0 24 24" stroke="currentColor">
            <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M9 12h6m-6 4h6m2 5H7a2 2 0 01-2-2V5a2 2 0 012-2h5.586a1 1 0 01.707.293l5.414 5.414a1 1 0 01.293.707V19a2 2 0 01-2 2z" />
          </svg>
          <h3 className="mt-2 text-sm font-medium text-gray-900">No companies found</h3>
          <p className="mt-1 text-sm text-gray-500">Try adjusting your search filters.</p>
        </div>
      </div>
    );
  }

  const sortedResults = [...searchResults.results].sort((a, b) => {
    const aVal = a[sortField] || "";
    const bVal = b[sortField] || "";
    
    if (sortDirection === "asc") {
      return aVal.toString().localeCompare(bVal.toString());
    } else {
      return bVal.toString().localeCompare(aVal.toString());
    }
  });

  const handleSort = (field) => {
    if (sortField === field) {
      setSortDirection(sortDirection === "asc" ? "desc" : "asc");
    } else {
      setSortField(field);
      setSortDirection("asc");
    }
  };

  const getSortIcon = (field) => {
    if (sortField !== field) return "↕️";
    return sortDirection === "asc" ? "↑" : "↓";
  };

  return (
    <div className="w-full max-w-7xl bg-white rounded-xl shadow-lg">
      {/* Results Header */}
      <div className="p-6 border-b border-gray-200">
        <div className="flex justify-between items-center">
          <div>
            <h2 className="text-2xl font-bold text-gray-900">
              {searchResults.companies_found} Companies Found
            </h2>
            <p className="text-sm text-gray-500 mt-1">
              Processed in {searchResults.processing_time_seconds.toFixed(1)}s • 
              Request ID: {searchResults.request_id.slice(0, 8)}...
            </p>
          </div>
          <div className="flex items-center space-x-4">
            <select className="border border-gray-300 rounded px-3 py-1 text-sm">
              <option>Export CSV</option>
              <option>Export JSON</option>
              <option>Export Excel</option>
            </select>
            <button className="bg-blue-600 text-white px-4 py-2 rounded text-sm hover:bg-blue-700">
              Export Results
            </button>
          </div>
        </div>
      </div>

      {/* Results Table */}
      <div className="overflow-x-auto">
        <table className="min-w-full divide-y divide-gray-200">
          <thead className="bg-gray-50">
            <tr>
              <th 
                className="px-6 py-3 text-left text-xs font-medium text-gray-500 uppercase tracking-wider cursor-pointer hover:bg-gray-100"
                onClick={() => handleSort("company_name")}
              >
                Company {getSortIcon("company_name")}
              </th>
              <th 
                className="px-6 py-3 text-left text-xs font-medium text-gray-500 uppercase tracking-wider cursor-pointer hover:bg-gray-100"
                onClick={() => handleSort("industry")}
              >
                Industry {getSortIcon("industry")}
              </th>
              <th 
                className="px-6 py-3 text-left text-xs font-medium text-gray-500 uppercase tracking-wider cursor-pointer hover:bg-gray-100"
                onClick={() => handleSort("location")}
              >
                Location {getSortIcon("location")}
              </th>
              <th 
                className="px-6 py-3 text-left text-xs font-medium text-gray-500 uppercase tracking-wider cursor-pointer hover:bg-gray-100"
                onClick={() => handleSort("employee_count")}
              >
                Size {getSortIcon("employee_count")}
              </th>
              <th className="px-6 py-3 text-left text-xs font-medium text-gray-500 uppercase tracking-wider">
                Contact Info
              </th>
              <th className="px-6 py-3 text-left text-xs font-medium text-gray-500 uppercase tracking-wider">
                Key Products
              </th>
              <th 
                className="px-6 py-3 text-left text-xs font-medium text-gray-500 uppercase tracking-wider cursor-pointer hover:bg-gray-100"
                onClick={() => handleSort("confidence_score")}
              >
                Quality {getSortIcon("confidence_score")}
              </th>
              <th className="px-6 py-3 text-left text-xs font-medium text-gray-500 uppercase tracking-wider">
                Actions
              </th>
            </tr>
          </thead>
          <tbody className="bg-white divide-y divide-gray-200">
            {sortedResults.map((company, index) => (
              <tr 
                key={company.id} 
                className={`hover:bg-gray-50 ${index % 2 === 0 ? 'bg-white' : 'bg-gray-50'}`}
              >
                <td className="px-6 py-4 whitespace-nowrap">
                  <div className="flex items-center">
                    <div className="flex-shrink-0 h-10 w-10">
                      <div className="h-10 w-10 rounded-full bg-blue-100 flex items-center justify-center">
                        <span className="text-blue-600 font-medium text-sm">
                          {company.company_name.charAt(0).toUpperCase()}
                        </span>
                      </div>
                    </div>
                    <div className="ml-4">
                      <div className="text-sm font-medium text-gray-900">
                        {company.company_name}
                      </div>
                      <div className="text-sm text-gray-500">
                        <a 
                          href={company.website_url} 
                          target="_blank" 
                          rel="noopener noreferrer"
                          className="text-blue-600 hover:text-blue-800"
                        >
                          {company.domain}
                        </a>
                      </div>
                    </div>
                  </div>
                </td>
                
                <td className="px-6 py-4 whitespace-nowrap">
                  <span className="px-2 inline-flex text-xs leading-5 font-semibold rounded-full bg-blue-100 text-blue-800">
                    {company.industry || "Unknown"}
                  </span>
                </td>
                
                <td className="px-6 py-4 whitespace-nowrap text-sm text-gray-500">
                  {company.location || "Not specified"}
                </td>
                
                <td className="px-6 py-4 whitespace-nowrap text-sm text-gray-500">
                  {company.employee_count || "Unknown"}
                </td>
                
                <td className="px-6 py-4 whitespace-nowrap text-sm text-gray-500">
                  <div className="space-y-1">
                    {company.emails && company.emails.length > 0 && (
                      <div className="flex items-center">
                        <span className="text-xs">📧</span>
                        <span className="ml-1 text-xs">{company.emails[0]}</span>
                      </div>
                    )}
                    {company.phones && company.phones.length > 0 && (
                      <div className="flex items-center">
                        <span className="text-xs">📞</span>
                        <span className="ml-1 text-xs">{company.phones[0]}</span>
                      </div>
                    )}
                    {company.social_media && company.social_media.linkedin && (
                      <div className="flex items-center">
                        <span className="text-xs">💼</span>
                        <a 
                          href={company.social_media.linkedin} 
                          target="_blank" 
                          className="ml-1 text-xs text-blue-600 hover:text-blue-800"
                        >
                          LinkedIn
                        </a>
                      </div>
                    )}
                    {(!company.emails || company.emails.length === 0) && 
                     (!company.phones || company.phones.length === 0) && 
                     (!company.social_media || !company.social_media.linkedin) && (
                      <span className="text-gray-400 text-xs">No contact info</span>
                    )}
                  </div>
                </td>
                
                <td className="px-6 py-4 whitespace-nowrap text-sm text-gray-500">
                  <div className="max-w-xs">
                    {company.key_products && company.key_products.length > 0 ? (
                      <div className="space-y-1">
                        {company.key_products.slice(0, 2).map((product, i) => (
                          <span key={i} className="inline-block bg-gray-100 text-xs px-2 py-1 rounded mr-1">
                            {product}
                          </span>
                        ))}
                        {company.key_products.length > 2 && (
                          <span className="text-xs text-gray-400">
                            +{company.key_products.length - 2} more
                          </span>
                        )}
                      </div>
                    ) : (
                      <span className="text-gray-400 text-xs">No data</span>
                    )}
                  </div>
                </td>
                
                <td className="px-6 py-4 whitespace-nowrap">
                  <div className="flex items-center">
                    <div className="flex-1">
                      <div className="w-full bg-gray-200 rounded-full h-2">
                        <div 
                          className={`h-2 rounded-full ${
                            company.confidence_score > 0.8 ? 'bg-green-500' :
                            company.confidence_score > 0.6 ? 'bg-yellow-500' : 'bg-red-500'
                          }`}
                          style={{ width: `${(company.confidence_score * 100)}%` }}
                        ></div>
                      </div>
                    </div>
                    <span className="ml-2 text-xs text-gray-500">
                      {(company.confidence_score * 100).toFixed(0)}%
                    </span>
                  </div>
                  <div className="text-xs text-gray-400 mt-1">
                    {company.data_completeness}
                  </div>
                </td>
                
                <td className="px-6 py-4 whitespace-nowrap text-right text-sm font-medium space-x-2">
                  <button
                    onClick={() => setSelectedCompany(company)}
                    className="text-blue-600 hover:text-blue-900"
                  >
                    Details
                  </button>
                  <button className="text-green-600 hover:text-green-900">
                    Export
                  </button>
                </td>
              </tr>
            ))}
          </tbody>
        </table>
      </div>

      {/* Company Detail Modal */}
      {selectedCompany && (
        <div className="fixed inset-0 bg-gray-600 bg-opacity-50 overflow-y-auto h-full w-full z-50">
          <div className="relative top-20 mx-auto p-5 border w-11/12 md:w-3/4 lg:w-1/2 shadow-lg rounded-md bg-white">
            <div className="mt-3">
              <div className="flex justify-between items-center mb-4">
                <h3 className="text-lg font-medium text-gray-900">
                  {selectedCompany.company_name} - Detailed View
                </h3>
                <button
                  onClick={() => setSelectedCompany(null)}
                  className="text-gray-400 hover:text-gray-600"
                >
                  ✕
                </button>
              </div>
              
              <div className="space-y-4 max-h-96 overflow-y-auto">
                <div>
                  <h4 className="font-medium text-gray-700">Business Model</h4>
                  <p className="text-sm text-gray-600">{selectedCompany.business_model || "Not available"}</p>
                </div>
                
                <div>
                  <h4 className="font-medium text-gray-700">Description</h4>
                  <p className="text-sm text-gray-600">{selectedCompany.description || "Not available"}</p>
                </div>
                
                <div>
                  <h4 className="font-medium text-gray-700">Target Market</h4>
                  <p className="text-sm text-gray-600">{selectedCompany.target_market || "Not specified"}</p>
                </div>
                
                <div>
                  <h4 className="font-medium text-gray-700">Competitive Advantages</h4>
                  <ul className="text-sm text-gray-600 list-disc list-inside">
                    {selectedCompany.competitive_advantages.length > 0 ? (
                      selectedCompany.competitive_advantages.map((advantage, i) => (
                        <li key={i}>{advantage}</li>
                      ))
                    ) : (
                      <li>No data available</li>
                    )}
                  </ul>
                </div>
                
                <div>
                  <h4 className="font-medium text-gray-700">Certifications</h4>
                  <div className="flex flex-wrap gap-2 mt-1">
                    {selectedCompany.certifications.length > 0 ? (
                      selectedCompany.certifications.map((cert, i) => (
                        <span key={i} className="bg-green-100 text-green-800 text-xs px-2 py-1 rounded">
                          {cert}
                        </span>
                      ))
                    ) : (
                      <span className="text-gray-400 text-sm">None listed</span>
                    )}
                  </div>
                </div>
                
                <div>
                  <h4 className="font-medium text-gray-700">All Contact Information</h4>
                  <div className="space-y-2 mt-1">
                    <div>
                      <span className="text-xs font-medium text-gray-500">Emails:</span>
                      <div className="text-sm text-gray-600">
                        {selectedCompany.emails.length > 0 ? selectedCompany.emails.join(", ") : "None found"}
                      </div>
                    </div>
                    <div>
                      <span className="text-xs font-medium text-gray-500">Phones:</span>
                      <div className="text-sm text-gray-600">
                        {selectedCompany.phones.length > 0 ? selectedCompany.phones.join(", ") : "None found"}
                      </div>
                    </div>
                  </div>
                </div>
              </div>
              
              <div className="flex justify-end mt-6 space-x-3">
                <button
                  onClick={() => setSelectedCompany(null)}
                  className="px-4 py-2 text-sm font-medium text-gray-700 bg-gray-100 rounded-md hover:bg-gray-200"
                >
                  Close
                </button>
                <button className="px-4 py-2 text-sm font-medium text-white bg-blue-600 rounded-md hover:bg-blue-700">
                  Export Details
                </button>
              </div>
            </div>
          </div>
        </div>
      )}
    </div>
  );
}