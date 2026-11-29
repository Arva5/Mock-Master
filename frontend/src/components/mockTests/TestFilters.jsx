import { Search } from 'lucide-react'

export function TestFilters({
  activeFilter,
  setActiveFilter,
  searchQuery,
  setSearchQuery,
  testCounts = {},
}) {
  const filterOptions = [
    { id: 'all', label: 'All Tests', count: testCounts.all || 0 },
    { id: 'Full-Length', label: 'Full-Length', count: testCounts.fullLength || 0 },
    { id: 'Custom', label: 'Custom', count: testCounts.custom || 0 },
    { id: 'Not Attempted', label: 'Not Attempted', count: testCounts.notAttempted || 0 },
    { id: 'Attempted', label: 'Attempted', count: testCounts.attempted || 0 },
  ]

  return (
    <div className="flex flex-col md:flex-row md:items-center justify-between gap-4 py-2">
      {/* Filter Buttons */}
      <div className="flex flex-wrap items-center gap-2">
        {filterOptions.map((opt) => (
          <button
            key={opt.id}
            type="button"
            onClick={() => setActiveFilter(opt.id)}
            className={`px-4 py-2 rounded-full text-xs font-semibold tracking-tight transition-all cursor-pointer flex items-center gap-2 ${
              activeFilter === opt.id
                ? 'bg-[#141413] text-white shadow-xs'
                : 'bg-[#F2F2ED] text-[#61615B] hover:bg-[#E5E5DE] hover:text-[#141413]'
            }`}
          >
            <span>{opt.label}</span>
            <span
              className={`text-[10px] font-mono px-1.5 py-0.2 rounded-full ${
                activeFilter === opt.id
                  ? 'bg-white/20 text-white'
                  : 'bg-[#E5E4DE] text-[#6E6E67]'
              }`}
            >
              {opt.count}
            </span>
          </button>
        ))}
      </div>

      {/* Quick Search */}
      <div className="relative max-w-xs w-full">
        <Search className="w-3.5 h-3.5 absolute left-3.5 top-1/2 -translate-y-1/2 text-[#8C8C85]" />
        <input
          type="text"
          value={searchQuery}
          onChange={(e) => setSearchQuery(e.target.value)}
          placeholder="Filter by ID or keyword..."
          className="w-full pl-9 pr-4 py-2 text-xs bg-white text-[#141413] rounded-full border border-[#E5E4DE] focus:border-[#141413] outline-none transition-colors placeholder:text-[#A1A19A]"
        />
      </div>
    </div>
  )
}
