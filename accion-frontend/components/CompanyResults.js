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
                  <span className={`px-3 py-1 inline-flex text-xs leading-5 font-semibold rounded-full ${
                    company.industry === 'Unknown' ? 'bg-gray-100 text-gray-600' :
                    company.industry.toLowerCase().includes('ai') ? 'bg-blue-100 text-blue-800' :
                    company.industry.toLowerCase().includes('software') ? 'bg-purple-100 text-purple-800' :
                    company.industry.toLowerCase().includes('healthcare') ? 'bg-green-100 text-green-800' :
                    company.industry.toLowerCase().includes('finance') ? 'bg-yellow-100 text-yellow-800' :
                    'bg-indigo-100 text-indigo-800'
                  }`}>
                    {company.industry === 'Unknown' ? '❓ Unknown' : company.industry}
                  </span>
                </td>
                
                <td className="px-6 py-4 whitespace-nowrap text-sm">
                  <div className="flex items-center space-x-1">
                    <span className="text-gray-400">📍</span>
                    <span className={company.location === 'Unknown' ? 'text-gray-400 italic' : 'text-gray-700'}>
                      {company.location === 'Unknown' ? 'Location not specified' : company.location}
                    </span>
                  </div>
                </td>
                
                <td className="px-6 py-4 whitespace-nowrap text-sm">
                  <div className="flex items-center space-x-1">
                    <span className="text-gray-400">👥</span>
                    <span className={company.employee_count === 'Unknown' ? 'text-gray-400 italic' : 'text-gray-700 font-medium'}>
                      {company.employee_count === 'Unknown' ? 'Size unknown' : company.employee_count}
                    </span>
                  </div>
                </td>
                
                <td className="px-6 py-4 whitespace-nowrap text-sm">
                  <div className="space-y-1.5">
                    {company.emails && company.emails.length > 0 && (
                      <div className="flex items-center space-x-1">
                        <span className="text-blue-500">📧</span>
                        <span className="text-xs text-blue-600 hover:text-blue-800 cursor-pointer truncate max-w-[120px]" title={company.emails[0]}>
                          {company.emails[0]}
                        </span>
                        {company.emails.length > 1 && (
                          <span className="text-xs text-gray-400">+{company.emails.length - 1}</span>
                        )}
                      </div>
                    )}
                    {company.phones && company.phones.length > 0 && (
                      <div className="flex items-center space-x-1">
                        <span className="text-green-500">📞</span>
                        <span className="text-xs text-green-600 font-mono">{company.phones[0]}</span>
                        {company.phones.length > 1 && (
                          <span className="text-xs text-gray-400">+{company.phones.length - 1}</span>
                        )}
                      </div>
                    )}
                    {company.social_media && company.social_media.linkedin && (
                      <div className="flex items-center space-x-1">
                        <span className="text-blue-600">💼</span>
                        <a 
                          href={company.social_media.linkedin} 
                          target="_blank" 
                          className="text-xs text-blue-600 hover:text-blue-800 hover:underline"
                        >
                          LinkedIn
                        </a>
                      </div>
                    )}
                    {(!company.emails || company.emails.length === 0) && 
                     (!company.phones || company.phones.length === 0) && 
                     (!company.social_media || !company.social_media.linkedin) && (
                      <div className="flex items-center space-x-1">
                        <span className="text-gray-300">📝</span>
                        <span className="text-gray-400 text-xs italic">No contact info</span>
                      </div>
                    )}
                  </div>
                </td>
                
                <td className="px-6 py-4 whitespace-nowrap text-sm">
                  <div className="max-w-xs">
                    {company.key_products && company.key_products.length > 0 ? (
                      <div className="space-y-1.5">
                        {company.key_products.slice(0, 2).map((product, i) => (
                          <span key={i} className="inline-block bg-gradient-to-r from-blue-50 to-indigo-50 text-blue-700 text-xs px-2.5 py-1 rounded-full mr-1 mb-1 border border-blue-100">
                            {product}
                          </span>
                        ))}
                        {company.key_products.length > 2 && (
                          <div className="text-xs text-blue-500 font-medium mt-1">
                            +{company.key_products.length - 2} more products
                          </div>
                        )}
                      </div>
                    ) : (
                      <div className="flex items-center space-x-1">
                        <span className="text-gray-300">📦</span>
                        <span className="text-gray-400 text-xs italic">No products listed</span>
                      </div>
                    )}
                  </div>
                </td>
                
                <td className="px-6 py-4 whitespace-nowrap">
                  <div className="flex items-center space-x-3">
                    <div className="flex-1">
                      <div className="w-full bg-gray-200 rounded-full h-2.5">
                        <div 
                          className={`h-2.5 rounded-full transition-all duration-500 ${
                            company.confidence_score > 0.8 ? 'bg-emerald-500 shadow-sm shadow-emerald-200' :
                            company.confidence_score > 0.6 ? 'bg-amber-500 shadow-sm shadow-amber-200' : 'bg-red-500 shadow-sm shadow-red-200'
                          }`}
                          style={{ width: `${(company.confidence_score * 100)}%` }}
                        ></div>
                      </div>
                    </div>
                    <div className="text-right min-w-[60px]">
                      <span className={`text-sm font-semibold ${
                        company.confidence_score > 0.8 ? 'text-emerald-600' :
                        company.confidence_score > 0.6 ? 'text-amber-600' : 'text-red-600'
                      }`}>
                        {(company.confidence_score * 100).toFixed(0)}%
                      </span>
                      <div className={`text-xs mt-1 px-2 py-0.5 rounded-full inline-block ${
                        company.data_completeness === 'high' ? 'bg-emerald-100 text-emerald-700' :
                        company.data_completeness === 'medium' ? 'bg-amber-100 text-amber-700' : 'bg-red-100 text-red-700'
                      }`}>
                        {company.data_completeness}
                      </div>
                    </div>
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
              
              <div className="space-y-6 max-h-96 overflow-y-auto">
                {/* Company Overview */}
                <div className="bg-gradient-to-r from-blue-50 to-indigo-50 p-4 rounded-lg border border-blue-100">
                  <div className="flex items-start space-x-3">
                    <div className="flex-shrink-0 h-12 w-12">
                      <div className="h-12 w-12 rounded-full bg-blue-500 flex items-center justify-center">
                        <span className="text-white font-bold text-lg">
                          {selectedCompany.company_name.charAt(0).toUpperCase()}
                        </span>
                      </div>
                    </div>
                    <div className="flex-1 min-w-0">
                      <h4 className="text-lg font-semibold text-gray-900">{selectedCompany.company_name}</h4>
                      <div className="flex items-center space-x-4 mt-1">
                        <span className="text-sm text-blue-600">{selectedCompany.domain}</span>
                        <span className={`px-2 py-1 text-xs rounded-full ${
                          selectedCompany.data_completeness === 'high' ? 'bg-emerald-100 text-emerald-700' :
                          selectedCompany.data_completeness === 'medium' ? 'bg-amber-100 text-amber-700' : 'bg-red-100 text-red-700'
                        }`}>
                          {selectedCompany.data_completeness} quality
                        </span>
                      </div>
                    </div>
                  </div>
                </div>

                {/* Key Information Grid */}
                <div className="grid grid-cols-2 gap-4">
                  <div className="bg-gray-50 p-3 rounded-lg">
                    <h5 className="text-xs font-medium text-gray-500 uppercase tracking-wider mb-1">Industry</h5>
                    <p className="text-sm font-medium text-gray-900">
                      {selectedCompany.industry === 'Unknown' ? '🔍 Not specified' : selectedCompany.industry}
                    </p>
                  </div>
                  <div className="bg-gray-50 p-3 rounded-lg">
                    <h5 className="text-xs font-medium text-gray-500 uppercase tracking-wider mb-1">Location</h5>
                    <p className="text-sm font-medium text-gray-900">
                      {selectedCompany.location === 'Unknown' ? '🌍 Not specified' : selectedCompany.location}
                    </p>
                  </div>
                  <div className="bg-gray-50 p-3 rounded-lg">
                    <h5 className="text-xs font-medium text-gray-500 uppercase tracking-wider mb-1">Company Size</h5>
                    <p className="text-sm font-medium text-gray-900">
                      {selectedCompany.employee_count === 'Unknown' ? '👥 Not specified' : `👥 ${selectedCompany.employee_count}`}
                    </p>
                  </div>
                  <div className="bg-gray-50 p-3 rounded-lg">
                    <h5 className="text-xs font-medium text-gray-500 uppercase tracking-wider mb-1">Business Model</h5>
                    <p className="text-sm font-medium text-gray-900">
                      {selectedCompany.business_model === 'Not specified' ? '💼 Not specified' : selectedCompany.business_model}
                    </p>
                  </div>
                </div>
                
                <div>
                  <h4 className="font-medium text-gray-700 mb-2">📝 Company Description</h4>
                  <div className="bg-gray-50 p-3 rounded-lg">
                    <p className="text-sm text-gray-600 leading-relaxed">
                      {selectedCompany.description === 'No description available' ? 
                        '📄 No description available for this company.' : 
                        selectedCompany.description
                      }
                    </p>
                  </div>
                </div>
                
                <div>
                  <h4 className="font-medium text-gray-700 mb-2">🎯 Target Market</h4>
                  <div className="bg-gray-50 p-3 rounded-lg">
                    <p className="text-sm text-gray-600">
                      {selectedCompany.target_market === 'Not specified' ? 
                        '🔍 Target market information not available.' : 
                        selectedCompany.target_market
                      }
                    </p>
                  </div>
                </div>

                {/* Products & Services */}
                <div>
                  <h4 className="font-medium text-gray-700 mb-2">📦 Key Products & Services</h4>
                  <div className="bg-gray-50 p-3 rounded-lg">
                    {selectedCompany.key_products && selectedCompany.key_products.length > 0 ? (
                      <div className="flex flex-wrap gap-2">
                        {selectedCompany.key_products.map((product, i) => (
                          <span key={i} className="bg-blue-100 text-blue-800 text-sm px-3 py-1 rounded-full border border-blue-200">
                            {product}
                          </span>
                        ))}
                      </div>
                    ) : (
                      <p className="text-sm text-gray-500 italic">📦 No products or services listed.</p>
                    )}
                  </div>
                </div>
                
                <div>
                  <h4 className="font-medium text-gray-700 mb-2">📞 Complete Contact Information</h4>
                  <div className="bg-gray-50 p-3 rounded-lg space-y-3">
                    <div>
                      <h6 className="text-xs font-medium text-gray-500 uppercase tracking-wider mb-1">Email Addresses</h6>
                      <div className="text-sm text-gray-600">
                        {selectedCompany.emails && selectedCompany.emails.length > 0 ? (
                          <div className="space-y-1">
                            {selectedCompany.emails.map((email, i) => (
                              <div key={i} className="flex items-center space-x-2">
                                <span className="text-blue-500">📧</span>
                                <a href={`mailto:${email}`} className="text-blue-600 hover:text-blue-800 hover:underline">
                                  {email}
                                </a>
                              </div>
                            ))}
                          </div>
                        ) : (
                          <span className="text-gray-500 italic">📧 No email addresses found</span>
                        )}
                      </div>
                    </div>
                    <div>
                      <h6 className="text-xs font-medium text-gray-500 uppercase tracking-wider mb-1">Phone Numbers</h6>
                      <div className="text-sm text-gray-600">
                        {selectedCompany.phones && selectedCompany.phones.length > 0 ? (
                          <div className="space-y-1">
                            {selectedCompany.phones.map((phone, i) => (
                              <div key={i} className="flex items-center space-x-2">
                                <span className="text-green-500">📞</span>
                                <a href={`tel:${phone}`} className="text-green-600 hover:text-green-800 font-mono">
                                  {phone}
                                </a>
                              </div>
                            ))}
                          </div>
                        ) : (
                          <span className="text-gray-500 italic">📞 No phone numbers found</span>
                        )}
                      </div>
                    </div>
                    {selectedCompany.social_media?.linkedin && (
                      <div>
                        <h6 className="text-xs font-medium text-gray-500 uppercase tracking-wider mb-1">Social Media</h6>
                        <div className="text-sm">
                          <a 
                            href={selectedCompany.social_media.linkedin} 
                            target="_blank"
                            className="flex items-center space-x-2 text-blue-600 hover:text-blue-800 hover:underline"
                          >
                            <span>💼</span>
                            <span>LinkedIn Profile</span>
                          </a>
                        </div>
                      </div>
                    )}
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