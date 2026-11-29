import { Check } from 'lucide-react'

export function QuestionPalette({
  questions = [],
  responses = {},
  currentIndex = 0,
  onSelectQuestion,
}) {
  // Count current statuses
  const counts = {
    ANSWERED: 0,
    NOT_ANSWERED: 0,
    NOT_VISITED: 0,
    MARKED_FOR_REVIEW: 0,
    ANSWERED_AND_MARKED_FOR_REVIEW: 0,
  }

  questions.forEach((q) => {
    const status = responses[q.id]?.status || 'NOT_VISITED'
    if (counts[status] !== undefined) {
      counts[status] += 1
    } else {
      counts.NOT_VISITED += 1
    }
  })

  const getStatusClasses = (status, isCurrent) => {
    const currentRing = isCurrent ? 'ring-2 ring-[#141413] ring-offset-2' : ''

    switch (status) {
      case 'ANSWERED':
        return `bg-[#16A34A] text-white border-transparent ${currentRing}`
      case 'NOT_ANSWERED':
        return `bg-[#FF4F17] text-white border-transparent ${currentRing}`
      case 'MARKED_FOR_REVIEW':
        return `bg-[#7C3AED] text-white border-transparent ${currentRing}`
      case 'ANSWERED_AND_MARKED_FOR_REVIEW':
        return `bg-[#7C3AED] text-white border-transparent relative ${currentRing}`
      case 'NOT_VISITED':
      default:
        return `bg-[#F0EFEB] text-[#54544E] hover:bg-[#E5E4DE] border-transparent ${currentRing}`
    }
  }

  return (
    <div className="bg-white border border-[#E7E7E3] rounded-3xl p-5 sm:p-6 flex flex-col justify-between shadow-xs space-y-6">
      <div>
        {/* Header */}
        <div className="flex items-center justify-between pb-4 border-b border-[#F0EFEB]">
          <h3 className="font-['Space_Grotesk'] text-sm font-bold text-[#141413] tracking-wide uppercase">
            Question Palette
          </h3>
          <span className="font-mono text-xs text-[#8C8C85]">
            {questions.length} Questions
          </span>
        </div>

        {/* Legend */}
        <div className="grid grid-cols-2 gap-2.5 py-4 border-b border-[#F0EFEB] text-xs font-mono">
          <div className="flex items-center gap-2">
            <span className="w-5 h-5 rounded-md bg-[#16A34A] text-white text-[10px] font-bold flex items-center justify-center shrink-0">
              {counts.ANSWERED}
            </span>
            <span className="text-[11px] text-[#54544E] truncate">Answered</span>
          </div>

          <div className="flex items-center gap-2">
            <span className="w-5 h-5 rounded-md bg-[#FF4F17] text-white text-[10px] font-bold flex items-center justify-center shrink-0">
              {counts.NOT_ANSWERED}
            </span>
            <span className="text-[11px] text-[#54544E] truncate">Not Answered</span>
          </div>

          <div className="flex items-center gap-2">
            <span className="w-5 h-5 rounded-md bg-[#7C3AED] text-white text-[10px] font-bold flex items-center justify-center shrink-0">
              {counts.MARKED_FOR_REVIEW}
            </span>
            <span className="text-[11px] text-[#54544E] truncate">Marked Review</span>
          </div>

          <div className="flex items-center gap-2">
            <span className="w-5 h-5 rounded-md bg-[#7C3AED] text-white text-[10px] font-bold flex items-center justify-center relative shrink-0">
              {counts.ANSWERED_AND_MARKED_FOR_REVIEW}
              <span className="absolute -top-0.5 -right-0.5 w-2 h-2 rounded-full bg-emerald-400 border border-white" />
            </span>
            <span className="text-[11px] text-[#54544E] truncate">Ans &amp; Marked</span>
          </div>

          <div className="flex items-center gap-2 col-span-2 pt-1">
            <span className="w-5 h-5 rounded-md bg-[#F0EFEB] text-[#54544E] text-[10px] font-bold flex items-center justify-center shrink-0">
              {counts.NOT_VISITED}
            </span>
            <span className="text-[11px] text-[#54544E]">Not Visited</span>
          </div>
        </div>

        {/* Question Grid */}
        <div className="pt-4 max-h-[46vh] sm:max-h-[52vh] overflow-y-auto pr-1">
          <div className="grid grid-cols-5 sm:grid-cols-5 gap-2">
            {questions.map((q, idx) => {
              const status = responses[q.id]?.status || 'NOT_VISITED'
              const isCurrent = idx === currentIndex
              const isAnsweredAndMarked = status === 'ANSWERED_AND_MARKED_FOR_REVIEW'

              return (
                <button
                  key={q.id}
                  type="button"
                  onClick={() => onSelectQuestion(idx)}
                  className={`w-full aspect-square rounded-xl text-xs font-mono font-bold flex items-center justify-center transition-all cursor-pointer relative shadow-2xs ${getStatusClasses(
                    status,
                    isCurrent
                  )}`}
                  title={`Question ${idx + 1} (${status.replace(/_/g, ' ')})`}
                >
                  <span>{String(idx + 1).padStart(2, '0')}</span>
                  {isAnsweredAndMarked && (
                    <span className="absolute top-1 right-1 w-2 h-2 rounded-full bg-emerald-400 border border-white" />
                  )}
                </button>
              )
            })}
          </div>
        </div>
      </div>

      <div className="pt-3 border-t border-[#F0EFEB] text-[11px] text-[#8C8C85] text-center font-mono">
        Active Question: {currentIndex + 1} / {questions.length}
      </div>
    </div>
  )
}

