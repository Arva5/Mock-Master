import { Clock, AlertTriangle } from 'lucide-react'

export function formatTime(seconds) {
  if (isNaN(seconds) || seconds < 0) return '00:00:00'
  const h = Math.floor(seconds / 3600)
  const m = Math.floor((seconds % 3600) / 60)
  const s = Math.floor(seconds % 60)
  return [
    String(h).padStart(2, '0'),
    String(m).padStart(2, '0'),
    String(s).padStart(2, '0'),
  ].join(':')
}

export function ExamTimer({ secondsRemaining }) {
  const isUrgent = secondsRemaining > 0 && secondsRemaining <= 300 // Last 5 minutes
  const formatted = formatTime(secondsRemaining)

  return (
    <div
      className={`inline-flex items-center gap-2 px-3.5 py-1.5 rounded-full font-mono text-xs font-bold transition-colors ${
        isUrgent
          ? 'bg-rose-50 text-rose-600 border border-rose-200 animate-pulse'
          : 'bg-[#FAF9F6] text-[#141413] border border-[#E5E4DE]'
      }`}
      title="Remaining Examination Time"
    >
      {isUrgent ? (
        <AlertTriangle className="w-3.5 h-3.5 text-rose-600" />
      ) : (
        <Clock className="w-3.5 h-3.5 text-[#FF4F17]" />
      )}
      <span className="tracking-wider">{formatted}</span>
    </div>
  )
}

