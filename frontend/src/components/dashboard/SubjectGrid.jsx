import { useState } from 'react'
import { Link } from 'react-router-dom'
import { ArrowRight, Filter } from 'lucide-react'
import { gateSubjects } from '../../data/mockData'
import { SubjectCard } from './SubjectCard'

export function SubjectGrid({ limit = 6, showViewAll = true }) {
  const [filter, setFilter] = useState('all') // 'all' | 'high-weightage' | 'in-progress'

  let filteredSubjects = gateSubjects

  if (filter === 'high-weightage') {
    filteredSubjects = gateSubjects.filter((s) => s.weightage.includes('14') || s.weightage.includes('11') || s.weightage.includes('10'))
  } else if (filter === 'in-progress') {
    filteredSubjects = gateSubjects.filter((s) => s.attempted > 0 && s.attempted < s.totalTests)
  }

  const displayedSubjects = limit ? filteredSubjects.slice(0, limit) : filteredSubjects

  return (
    <div className="space-y-4">
      <div className="flex flex-col sm:flex-row sm:items-center justify-between gap-3">
        <div>
          <h2 className="text-lg font-bold text-slate-900 tracking-tight">
            GATE CSE Subjects Overview
          </h2>
          <p className="text-xs text-slate-500">
            Syllabus mapped mock tests for comprehensive conceptual coverage
          </p>
        </div>

        {/* Filter Pills */}
        <div className="flex items-center gap-2">
          <div className="flex bg-slate-100 p-0.5 rounded-lg text-xs font-medium text-slate-600">
            <button
              onClick={() => setFilter('all')}
              className={`px-3 py-1 rounded-md transition-all cursor-pointer ${
                filter === 'all'
                  ? 'bg-white text-slate-900 shadow-xs font-semibold'
                  : 'hover:text-slate-900'
              }`}
            >
              All (10)
            </button>
            <button
              onClick={() => setFilter('high-weightage')}
              className={`px-3 py-1 rounded-md transition-all cursor-pointer ${
                filter === 'high-weightage'
                  ? 'bg-white text-slate-900 shadow-xs font-semibold'
                  : 'hover:text-slate-900'
              }`}
            >
              High Weightage
            </button>
            <button
              onClick={() => setFilter('in-progress')}
              className={`px-3 py-1 rounded-md transition-all cursor-pointer ${
                filter === 'in-progress'
                  ? 'bg-white text-slate-900 shadow-xs font-semibold'
                  : 'hover:text-slate-900'
              }`}
            >
              In Progress
            </button>
          </div>

          {showViewAll && (
            <Link
              to="/subjects"
              className="hidden sm:inline-flex items-center gap-1 text-xs font-semibold text-indigo-600 hover:text-indigo-800 ml-2"
            >
              <span>View All 10</span>
              <ArrowRight className="w-3.5 h-3.5" />
            </Link>
          )}
        </div>
      </div>

      <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-3 gap-4 sm:gap-5">
        {displayedSubjects.map((subject) => (
          <SubjectCard key={subject.id} subject={subject} />
        ))}
      </div>

      {showViewAll && displayedSubjects.length < gateSubjects.length && (
        <div className="text-center pt-2 sm:hidden">
          <Link
            to="/subjects"
            className="inline-flex items-center gap-1.5 text-xs font-semibold text-indigo-600 hover:underline"
          >
            <span>View all 10 GATE CSE Subjects</span>
            <ArrowRight className="w-3.5 h-3.5" />
          </Link>
        </div>
      )}
    </div>
  )
}
