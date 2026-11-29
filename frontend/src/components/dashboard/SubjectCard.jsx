import { Link } from 'react-router-dom'
import {
  Binary,
  Cpu,
  Database,
  Network,
  Code2,
  FileCode2,
  HardDrive,
  CircuitBoard,
  Sigma,
  Calculator,
  ChevronRight,
} from 'lucide-react'
import { ProgressBar } from '../common/ProgressBar'
import { Badge } from '../common/Badge'

const iconMap = {
  Binary,
  Cpu,
  Database,
  Network,
  Code2,
  FileCode2,
  HardDrive,
  CircuitBoard,
  Sigma,
  Calculator,
}

export function SubjectCard({ subject }) {
  const Icon = iconMap[subject.icon] || Binary
  const progressPercent = Math.round((subject.attempted / subject.totalTests) * 100)

  return (
    <div className="bg-white rounded-xl border border-slate-200/80 p-5 shadow-xs hover:shadow-md hover:border-slate-300 transition-all duration-200 flex flex-col justify-between">
      <div>
        {/* Header */}
        <div className="flex items-start justify-between gap-3">
          <div className="flex items-center gap-3">
            <div className="w-10 h-10 rounded-xl bg-slate-100 text-slate-800 flex items-center justify-center shrink-0 border border-slate-200">
              <Icon className="w-5 h-5 text-indigo-600" />
            </div>
            <div>
              <div className="text-[11px] font-semibold text-slate-400 uppercase tracking-wider">
                {subject.code}
              </div>
              <h3 className="text-sm font-bold text-slate-900 leading-snug">
                {subject.name}
              </h3>
            </div>
          </div>
          <Badge variant="primary" size="sm" className="shrink-0">
            {subject.weightage}
          </Badge>
        </div>

        {/* Key topics chips */}
        <div className="mt-3.5 flex flex-wrap gap-1.5">
          {subject.topics.slice(0, 3).map((topic, i) => (
            <span
              key={i}
              className="text-[10px] bg-slate-50 text-slate-600 px-2 py-0.5 rounded-md border border-slate-200/60"
            >
              {topic}
            </span>
          ))}
          {subject.topics.length > 3 && (
            <span className="text-[10px] text-slate-400 px-1 py-0.5">
              +{subject.topics.length - 3} more
            </span>
          )}
        </div>
      </div>

      <div className="mt-4 pt-3.5 border-t border-slate-100 space-y-3">
        {/* Progress & metrics */}
        <div>
          <div className="flex justify-between items-center text-xs mb-1">
            <span className="text-slate-500">
              {subject.attempted} of {subject.totalTests} Tests Done
            </span>
            <span className="font-bold text-slate-900">{subject.averageScore}% Avg</span>
          </div>
          <ProgressBar progress={progressPercent} size="sm" color="indigo" />
        </div>

        {/* Footer Action */}
        <div className="flex items-center justify-between pt-1">
          <span className="text-[11px] font-medium text-slate-400">
            {subject.totalTests - subject.attempted} tests left
          </span>
          <Link
            to={`/mock-tests?subject=${subject.id}`}
            className="inline-flex items-center gap-1 text-xs font-semibold text-indigo-600 hover:text-indigo-800 hover:underline"
          >
            <span>Practice</span>
            <ChevronRight className="w-3.5 h-3.5" />
          </Link>
        </div>
      </div>
    </div>
  )
}
