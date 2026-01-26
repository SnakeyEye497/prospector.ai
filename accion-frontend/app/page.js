import { Suspense } from "react";
import AdvancedSearch from "../components/AdvancedSearch";

const MOCK_RESULTS = [
  {
    company_name: "Tata Consultancy Services",
    domain: "tcs.com",
    link: "https://www.tcs.com",
    title: "TCS - IT Services, Consulting & Business Solutions",
    snippet:
      "A global leader in IT services, consulting, and business solutions, partnering with the world's leading businesses.",
    linkedin_profile: "https://linkedin.com/company/tata-consultancy-services",
    emails_found: ["corporate.communications@tcs.com", "careers@tcs.com"],
    phones_found: ["+91-22-6778-9999"],
    detected_location: "Mumbai, Maharashtra",
    quality_score: 0.98,
    source_type: "stock_exchange",
  },
  {
    company_name: "Razorpay",
    domain: "razorpay.com",
    link: "https://www.razorpay.com",
    title: "Razorpay - Payment Gateway for India",
    snippet:
      "Full-stack financial solutions platform for Indian businesses to accept payments and automate payouts.",
    linkedin_profile: "https://linkedin.com/company/razorpay",
    emails_found: ["support@razorpay.com", "sales@razorpay.com"],
    phones_found: ["+91-80-4667-1234"],
    detected_location: "Bengaluru, Karnataka",
    quality_score: 0.94,
    source_type: "linkedin",
  },
  {
    company_name: "Zomato",
    domain: "zomato.com",
    link: "https://www.zomato.com",
    title: "Zomato - Never have a bad meal",
    snippet:
      "Indian restaurant aggregator and food delivery startup. Provides information, menus and user-reviews.",
    linkedin_profile: "https://linkedin.com/company/zomato",
    emails_found: ["info@zomato.com", "press@zomato.com"],
    phones_found: ["+91-124-405-1234"],
    detected_location: "Gurugram, Haryana",
    quality_score: 0.91,
    source_type: "directory",
  },
];

export default async function Home({ searchParams }) {
  const params = await searchParams;

  const {
    company,
    incIndustries,
    excIndustries,
    reqKeywords,
    excKeywords,
    minEmployees,
    maxEmployees,
    targetCountries,
    excCountries,
    certifications,
    productCategories,
  } = params;

  const hasActiveFilters = Object.keys(params).length > 0;

  return (
    <main className="min-h-screen bg-gray-50 flex flex-col items-center py-12 px-4">
      {}
      <div className="text-center mb-10 max-w-2xl">
        <h1 className="text-4xl font-extrabold text-gray-900 mb-2">
          Sample Company Name
        </h1>
        <p className="text-gray-500">Lorem ipsum dolor sit amet consectetur.</p>
      </div>

      {}
      <div className="w-full mb-12">
        <Suspense
          fallback={<div className="text-center p-4">Loading Search...</div>}
        >
          <AdvancedSearch />
        </Suspense>
      </div>

      {}
      {hasActiveFilters ? (
        <div className="w-full max-w-7xl animate-fade-in-up">
          {}
          <div className="bg-white p-4 rounded-xl border border-gray-200 shadow-sm mb-6 flex flex-wrap gap-3 items-center">
            <span className="text-xs font-bold text-gray-400 uppercase tracking-wider mr-2">
              Parameters:
            </span>
            <FilterBadge label="Company" value={company} />
            <FilterBadge label="Industries" value={incIndustries} />
            <FilterBadge label="Keywords" value={reqKeywords} />
            <FilterBadge label="Target Region" value={targetCountries} />
            {}
            {!company && !incIndustries && !reqKeywords && !targetCountries && (
              <span className="text-sm text-gray-400 italic">
                No specific filters applied
              </span>
            )}
          </div>

          {}
          <div className="bg-white rounded-xl shadow-lg border border-gray-200 overflow-hidden">
            <div className="overflow-x-auto">
              <table className="w-full text-left border-collapse">
                <thead>
                  <tr className="bg-gray-100 border-b border-gray-200 text-xs font-bold text-gray-500 uppercase tracking-wider">
                    <th className="px-6 py-4">Company</th>
                    <th className="px-6 py-4">Contact Info</th>
                    <th className="px-6 py-4">Location</th>
                    <th className="px-6 py-4">Source</th>
                    <th className="px-6 py-4 text-center">Score</th>
                    <th className="px-6 py-4 text-right">Actions</th>
                  </tr>
                </thead>
                <tbody className="divide-y divide-gray-100">
                  {MOCK_RESULTS.map((item, index) => (
                    <tr
                      key={index}
                      className="hover:bg-blue-50/50 transition-colors group"
                    >
                      {}
                      <td className="px-6 py-4 max-w-xs">
                        <div className="flex items-center">
                          <div className="ml-0">
                            <div className="text-sm font-bold text-gray-900 group-hover:text-blue-700">
                              {item.company_name}
                            </div>
                            <a
                              href={item.link}
                              target="_blank"
                              className="text-xs text-blue-500 hover:underline truncate block"
                            >
                              {item.domain}
                            </a>
                            <p className="text-xs text-gray-500 mt-1 line-clamp-2">
                              {item.snippet}
                            </p>
                          </div>
                        </div>
                      </td>

                      {}
                      <td className="px-6 py-4">
                        <div className="flex flex-col space-y-1">
                          {item.emails_found.length > 0 ? (
                            item.emails_found.map((email) => (
                              <div
                                key={email}
                                className="flex items-center text-xs text-gray-600"
                              >
                                <svg
                                  className="w-3 h-3 mr-1.5 text-gray-400"
                                  fill="none"
                                  stroke="currentColor"
                                  viewBox="0 0 24 24"
                                >
                                  <path
                                    strokeLinecap="round"
                                    strokeLinejoin="round"
                                    strokeWidth={2}
                                    d="M3 8l7.89 5.26a2 2 0 002.22 0L21 8M5 19h14a2 2 0 002-2V7a2 2 0 00-2-2H5a2 2 0 00-2 2v10a2 2 0 002 2z"
                                  />
                                </svg>
                                {email}
                              </div>
                            ))
                          ) : (
                            <span className="text-xs text-gray-400">-</span>
                          )}

                          {item.phones_found.length > 0 && (
                            <div className="flex items-center text-xs text-gray-600">
                              <svg
                                className="w-3 h-3 mr-1.5 text-gray-400"
                                fill="none"
                                stroke="currentColor"
                                viewBox="0 0 24 24"
                              >
                                <path
                                  strokeLinecap="round"
                                  strokeLinejoin="round"
                                  strokeWidth={2}
                                  d="M3 5a2 2 0 012-2h3.28a1 1 0 01.948.684l1.498 4.493a1 1 0 01-.502 1.21l-2.257 1.13a11.042 11.042 0 005.516 5.516l1.13-2.257a1 1 0 011.21-.502l4.493 1.498a1 1 0 01.684.949V19a2 2 0 01-2 2h-1C9.716 21 3 14.284 3 6V5z"
                                />
                              </svg>
                              {item.phones_found[0]}
                            </div>
                          )}
                        </div>
                      </td>

                      {}
                      <td className="px-6 py-4">
                        <span className="inline-flex items-center px-2.5 py-0.5 rounded-full text-xs font-medium bg-gray-100 text-gray-800">
                          {item.detected_location}
                        </span>
                      </td>

                      {}
                      <td className="px-6 py-4">
                        <span
                          className={`text-xs font-semibold px-2 py-1 rounded ${
                            item.source_type === "linkedin"
                              ? "bg-blue-100 text-blue-700"
                              : "bg-green-100 text-green-700"
                          }`}
                        >
                          {item.source_type}
                        </span>
                      </td>

                      {}
                      <td className="px-6 py-4 text-center">
                        <div className="flex flex-col items-center">
                          <span
                            className={`text-sm font-bold ${
                              item.quality_score > 0.9
                                ? "text-green-600"
                                : "text-yellow-600"
                            }`}
                          >
                            {(item.quality_score * 100).toFixed(0)}%
                          </span>
                          <span className="text-[10px] text-gray-400">
                            Confidence
                          </span>
                        </div>
                      </td>

                      {}
                      <td className="px-6 py-4 text-right">
                        {item.linkedin_profile && (
                          <a
                            href={item.linkedin_profile}
                            target="_blank"
                            className="text-blue-600 hover:text-blue-900 text-sm font-medium hover:underline"
                          >
                            View Profile
                          </a>
                        )}
                      </td>
                    </tr>
                  ))}
                </tbody>
              </table>
            </div>

            {}
            <div className="bg-gray-50 px-6 py-3 border-t border-gray-200 flex justify-between items-center">
              <span className="text-xs text-gray-500">
                Showing {MOCK_RESULTS.length} results found in 0.4s
              </span>
              <button className="text-xs font-medium text-gray-600 hover:text-gray-900">
                Export CSV
              </button>
            </div>
          </div>
        </div>
      ) : (
        <div className="text-center text-gray-400 mt-10">
          <p>Configure filters above and click search to begin.</p>
        </div>
      )}
    </main>
  );
}

function FilterBadge({ label, value }) {
  if (!value) return null;
  return (
    <div className="bg-blue-50 px-3 py-1 rounded-full border border-blue-100 flex items-center gap-2">
      <span className="text-[10px] font-bold text-blue-400 uppercase">
        {label}
      </span>
      <span
        className="text-xs font-medium text-blue-900 truncate max-w-[100px]"
        title={value}
      >
        {value}
      </span>
    </div>
  );
}
