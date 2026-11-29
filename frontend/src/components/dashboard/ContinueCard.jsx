import { Play, Clock, CheckCircle2, RotateCcw } from 'lucide-react'
import { continuePreparation } from '../../data/mockData'
import { ProgressBar } from '../common/ProgressBar'
import { Button } from '../common/Button'
import { Badge } from '../common/Badge'

export function ContinueCard() {
  const {
    title,
    category,
    answeredQuestions,
    totalQuestions,
    progressPercentage,
    timeLeftMinutes,
    lastActive,
  } = continuePreparation

  return (
    <div className="bg-gradient-to-r from-indigo-900 to-slate-900 text-white rounded-2xl p-6 sm:p-7 shadow-md relative overflow-hidden">
      {/* Background soft glow elements */}
      <div className="absolute right-0 bottom-0 w-80 h-80 bg-indigo-500/10 rounded-full blur-3xl pointer-events-none" />

      <div className="relative z-10 flex flex-col md:flex-row md:items-center justify-between gap-6">
        <div className="space-y-3 max-w-xl">
          <div className="flex items-center gap-2">
            <span className="w-2 h-2 rounded-full bg-emerald-400 animate-pulse" />
            <span className="text-xs font-semibold text-indigo-300 uppercase tracking-wider">
              Continue Preparation
            </span>
            <Badge variant="primary" size="sm" className="bg-indigo-800/80 text-indigo-200 border-indigo-700">
              {category}
            </Badge>
          </div>

          <div>
            <h3 className="text-xl sm:text-2xl font-bold tracking-tight text-white">
              {title}
            </h3>
            <p className="text-xs sm:text-sm text-slate-300 mt-1 flex items-center gap-4">
              <span className="flex items-center gap-1.5">
                <Clock className="w-4 h-4 text-indigo-300" />
                {timeLeftMinutes} mins remaining
              </span>
              <span>•</span>
              <span className="flex items-center gap-1.5">
                <CheckCircle2 className="w-4 h-4 text-emerald-400" />
                {answeredQuestions} of {totalQuestions} Questions Answered
              </span>
            </p>
          </div>

          {/* Progress bar */}
          <div className="pt-2">
            <div className="flex justify-between text-xs mb-1.5 text-slate-300 font-medium">
              <span>Overall Completion</span>
              <span className="text-indigo-200 font-semibold">{progressPercentage}%</span>
            </div>
            <div className="w-full bg-slate-800/80 rounded-full h-2.5 overflow-hidden border border-slate-700/50">
              <div
                className="bg-gradient-to-r from-indigo-500 to-emerald-400 h-2.5 rounded-full transition-all duration-500"
                style={{ width: `${progressPercentage}%` }}
              />
            </div>
            <p className="text-[11px] text-slate-400 mt-1.5">{lastActive}</p>
          </div>
        </div>

        {/* CTA Buttons */}
        <div className="flex sm:flex-col gap-3 shrink-0">
          <Button
            variant="primary"
            size="lg"
            icon={Play}
            className="bg-white hover:bg-slate-100 text-indigo-950 font-bold border-none shadow-lg shadow-black/20"
            onClick={() => alert(`Resuming ${title}. Full exam simulation interface will be available in Phase 3!`)}
          >
            Resume Test
          </Button>
          <Button
            variant="ghost"
            size="md"
            icon={RotateCcw}
            className="text-slate-300 hover:text-white hover:bg-slate-800/60"
            onClick={() => alert('Restart functionality will reset your mock test attempt.')}
          >
            Restart Test
          </Button>
        </div>
      </div>
    </div>
  )
}
