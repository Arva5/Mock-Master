import { Link } from 'react-router-dom'
import {
  FileText,
  Calendar,
  Clock,
  ArrowRight,
  ExternalLink,
  Award,
} from 'lucide-react'
import { recentMockActivity } from '../../data/mockData'
import { Badge } from '../common/Badge'

export function RecentActivityTable() {
  return (
    <div className="bg-white rounded-xl border border-slate-200/80 shadow-xs overflow-hidden">
      {/* Header */}
      <div className="p-5 sm:p-6 border-b border-slate-100 flex flex-col sm:flex-row sm:items-center justify-between gap-2">
        <div>
          <h2 className="text-base font-bold text-slate-900 tracking-tight">
            Recent Mock Test Activity
          </h2>
          <p className="text-xs text-slate-500">
            Past attempts, performance breakdown, and answer key reviews
          </p>
        </div>
        <Link
          to="/performance"
          className="inline-flex items-center gap-1 text-xs font-semibold text-indigo-600 hover:text-indigo-800"
        >
          <span>Detailed Analysis</span>
          <ArrowRight className="w-3.5 h-3.5" />
        </Link>
      </div>

      {/* Table view for desktop / responsive list for mobile */}
      <div className="overflow-x-auto">
        <table className="w-full text-left text-xs">
          <thead className="bg-slate-50/80 text-slate-500 font-semibold border-b border-slate-200/60 uppercase tracking-wider text-[10px]">
            <tr>
              <th className="py-3 px-5">Mock Test Title</th>
              <th className="py-3 px-4">Type</th>
              <th className="py-3 px-4">Attempted Date</th>
              <th className="py-3 px-4">Score</th>
              <th className="py-3 px-4">Accuracy</th>
              <th className="py-3 px-4">Rank</th>
              <th className="py-3 px-5 text-right">Action</th>
            </tr>
          </thead>
          <tbody className="divide-y divide-slate-100 text-slate-700 font-medium">
            {recentMockActivity.map((activity) => (
              <tr
                key={activity.id}
                className="hover:bg-slate-50/70 transition-colors group"
              >
                {/* Title */}
                <td className="py-3.5 px-5">
                  <div className="flex items-center gap-2.5">
                    <div className="w-8 h-8 rounded-lg bg-indigo-50 text-indigo-600 flex items-center justify-center shrink-0">
                      <FileText className="w-4 h-4" />
                    </div>
                    <div>
                      <div className="font-bold text-slate-900 text-xs group-hover:text-indigo-600 transition-colors">
                        {activity.testTitle}
                      </div>
                      <div className="text-[10px] text-slate-400">
                        Status: <span className="text-emerald-600 font-medium">{activity.status}</span>
                      </div>
                    </div>
                  </div>
                </td>

                {/* Type Badge */}
                <td className="py-3.5 px-4">
                  <Badge
                    variant={
                      activity.testType === 'Full-Length'
                        ? 'primary'
                        : activity.testType === 'Subject-wise'
                        ? 'secondary'
                        : 'accent'
                    }
                    size="sm"
                  >
                    {activity.testType}
                  </Badge>
                </td>

                {/* Date */}
                <td className="py-3.5 px-4 text-slate-500">
                  <div className="flex items-center gap-1.5">
                    <Calendar className="w-3.5 h-3.5 text-slate-400" />
                    <span>{activity.date}</span>
                  </div>
                  <div className="text-[10px] text-slate-400 ml-5">{activity.time}</div>
                </td>

                {/* Score */}
                <td className="py-3.5 px-4 font-bold text-slate-900">
                  <span>{activity.score}</span>
                  <span className="text-slate-400 font-normal text-[11px]">
                    {' '}/ {activity.maxScore}
                  </span>
                </td>

                {/* Accuracy */}
                <td className="py-3.5 px-4">
                  <span className="font-semibold text-emerald-600">
                    {activity.accuracy}
                  </span>
                </td>

                {/* Rank */}
                <td className="py-3.5 px-4">
                  <span className="inline-flex items-center gap-1 text-[11px] font-semibold text-slate-700 bg-slate-100 px-2 py-0.5 rounded">
                    <Award className="w-3 h-3 text-amber-500" />
                    {activity.rank}
                  </span>
                </td>

                {/* Action */}
                <td className="py-3.5 px-5 text-right">
                  <button
                    onClick={() =>
                      alert(`Solutions and detailed question analysis for "${activity.testTitle}" will open in Phase 3.`)
                    }
                    className="inline-flex items-center gap-1 text-xs font-semibold text-indigo-600 hover:text-indigo-800 bg-indigo-50 hover:bg-indigo-100/80 px-2.5 py-1.5 rounded-lg transition-colors cursor-pointer"
                  >
                    <span>Review</span>
                    <ExternalLink className="w-3 h-3" />
                  </button>
                </td>
              </tr>
            ))}
          </tbody>
        </table>
      </div>
    </div>
  )
}
