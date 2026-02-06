"use client";

import { useState } from "react";
import { useRouter, useSearchParams } from "next/navigation";

export default function AdvancedSearch() {
  const router = useRouter();
  const searchParams = useSearchParams();

  const [showFilters, setShowFilters] = useState(false);
  const [loading, setLoading] = useState(false);

  const [formData, setFormData] = useState({
    company: searchParams.get("company") || "",
    incIndustries: searchParams.get("incIndustries") || "",
    excIndustries: searchParams.get("excIndustries") || "",
    reqKeywords: searchParams.get("reqKeywords") || "",
    excKeywords: searchParams.get("excKeywords") || "",
    minEmployees: searchParams.get("minEmployees") || "",
    maxEmployees: searchParams.get("maxEmployees") || "",
    targetCountries: searchParams.get("targetCountries") || "",
    excCountries: searchParams.get("excCountries") || "",
    certifications: searchParams.get("certifications") || "",
    productCategories: searchParams.get("productCategories") || "",
  });

  const handleChange = (e) => {
    const { name, value } = e.target;
    setFormData((prev) => ({ ...prev, [name]: value }));
  };

  const handleSearch = (e) => {
    e.preventDefault();
    setLoading(true);

    const params = new URLSearchParams();
    Object.entries(formData).forEach(([key, value]) => {
      if (value.trim()) {
        params.set(key, value.trim());
      }
    });

    router.push(`/?${params.toString()}`);
    setLoading(false);
  };

  return (
    <form onSubmit={handleSearch} className="w-full max-w-4xl mx-auto">
      {}
      <div className="relative flex items-center mb-4">
        <input
          type="text"
          name="company"
          value={formData.company}
          onChange={handleChange}
          className="w-full px-6 py-4 text-lg text-black border border-gray-300 rounded-full shadow-lg focus:ring-4 focus:ring-blue-500/30 focus:outline-none placeholder:text-gray-400"
        />
        <button
          type="button"
          onClick={() => setShowFilters(!showFilters)}
          className="absolute right-20 text-sm text-gray-500 hover:text-slate-600 font-medium px-4"
        >
          {showFilters ? "Hide Filters" : "Advanced Filters"}
        </button>
        <button
          type="submit"
          disabled={loading}
          className="absolute right-2 p-3 bg-slate-600 rounded-full text-white hover:bg-slate-700 transition-colors"
        >
          <svg
            className="w-6 h-6"
            fill="none"
            stroke="currentColor"
            viewBox="0 0 24 24"
          >
            <path
              strokeLinecap="round"
              strokeLinejoin="round"
              strokeWidth={2}
              d="M21 21l-6-6m2-5a7 7 0 11-14 0 7 7 0 0114 0z"
            />
          </svg>
        </button>
      </div>

      {}
      {showFilters && (
        <div className="bg-white p-6 rounded-2xl shadow-xl border border-gray-200 animate-fade-in-down">
          <div className="grid grid-cols-1 md:grid-cols-2 gap-6">
            {}
            <div className="space-y-4">
              <h3 className="font-semibold text-gray-400 border-b pb-2">
                Industry & Keywords
              </h3>
              <input
                name="incIndustries"
                value={formData.incIndustries}
                onChange={handleChange}
                className="w-full p-2 border rounded text-black placeholder:text-gray-400"
                placeholder="Included Industries (comma sep)"
              />
              <input
                name="excIndustries"
                value={formData.excIndustries}
                onChange={handleChange}
                placeholder="Excluded Industries"
                className="w-full p-2 border rounded text-black placeholder:text-gray-400"
              />
              <input
                name="reqKeywords"
                value={formData.reqKeywords}
                onChange={handleChange}
                placeholder="Required Keywords"
                className="w-full p-2 border rounded text-black placeholder:text-gray-400"
              />
              <input
                name="excKeywords"
                value={formData.excKeywords}
                onChange={handleChange}
                placeholder="Excluded Keywords"
                className="w-full p-2 border rounded text-black placeholder:text-gray-400"
              />
            </div>

            {}
            <div className="space-y-4">
              <h3 className="font-semibold text-gray-700 border-b pb-2">
                Demographics
              </h3>
              <div className="flex gap-2">
                <input
                  type="number"
                  name="minEmployees"
                  value={formData.minEmployees}
                  onChange={handleChange}
                  placeholder="Min Employees"
                  className="w-1/2 p-2 border rounded text-black placeholder:text-gray-400"
                />
                <input
                  type="number"
                  name="maxEmployees"
                  value={formData.maxEmployees}
                  onChange={handleChange}
                  placeholder="Max Employees"
                  className="w-1/2 p-2 border rounded text-black placeholder:text-gray-400"
                />
              </div>
              <input
                name="targetCountries"
                value={formData.targetCountries}
                onChange={handleChange}
                placeholder="Target Countries (e.g. US, UK)"
                className="w-full p-2 border rounded text-black placeholder:text-gray-400"
              />
              <input
                name="excCountries"
                value={formData.excCountries}
                onChange={handleChange}
                placeholder="Excluded Countries"
                className="w-full p-2 border rounded text-black placeholder:text-gray-400"
              />
            </div>

            {}
            <div className="md:col-span-2 space-y-4">
              <h3 className="font-semibold text-gray-700 border-b pb-2">
                Compliance & Product
              </h3>
              <div className="grid grid-cols-1 md:grid-cols-2 gap-6">
                <input
                  name="certifications"
                  value={formData.certifications}
                  onChange={handleChange}
                  placeholder="Required Certifications (e.g. ISO 9001)"
                  className="w-full p-2 border rounded text-black placeholder:text-gray-400"
                />
                <input
                  name="productCategories"
                  value={formData.productCategories}
                  onChange={handleChange}
                  placeholder="Product Categories (e.g. SaaS, Hardware)"
                  className="w-full p-2 border rounded text-black placeholder:text-gray-400"
                />
              </div>
            </div>
          </div>

          <div className="mt-6 flex justify-end">
            <button
              type="submit"
              className="bg-gray-900 text-white px-6 py-2 rounded-lg hover:bg-gray-800 transition-all"
            >
              Apply Filters
            </button>
          </div>
        </div>
      )}
    </form>
  );
}
