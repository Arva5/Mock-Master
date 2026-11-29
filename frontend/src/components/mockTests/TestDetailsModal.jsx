import { X, Clock, HelpCircle, Award, AlertCircle, Play, CheckCircle2 } from 'lucide-react'

export function TestDetailsModal({ test, onClose, onStartTest }) {
  if (!test) return null

  const testId = test.id || test.test_id
  const testType = test.type || test.test_type
  const testQuestions = test.total_questions ?? test.questions
  const testDuration = test.durationMins || test.duration_mins
  const testMarks = test.totalMarks || test.total_marks

  return (
    <div className="fixed inset-0 z-50 flex items-center justify-center p-4 bg-black/40 backdrop-blur-xs overflow-y-auto">
      <div className="bg-white border border-[#E7E7E3] rounded-3xl max-w-2xl w-full p-6 sm:p-9 shadow-2xl relative animate-in fade-in zoom-in-95 duration-200 my-8 max-h-[90vh] flex flex-col justify-between">
        <div>
          {/* Header */}
          <div className="flex items-start justify-between pb-5 border-b border-[#EAEAE5] gap-4">
            <div>
              <div className="flex items-center gap-2 mb-1.5">
                <span className="font-mono text-xs font-bold text-[#141413] bg-[#F4F3EE] px-2.5 py-0.5 rounded-full border border-[#E5E4DE]">
                  {test.id}
                </span>
                <span className="text-[11px] font-mono px-2 py-0.5 rounded-full border border-[#E5E4DE] text-[#61615B] bg-[#FAF9F6]">
                  {test.type}
                </span>
                {test.isAttempted && (
                  <span className="text-[11px] font-mono text-emerald-700 bg-emerald-50 px-2 py-0.5 rounded-full border border-emerald-200">
                    Attempted • Score: {test.score}
                  </span>
                )}
              </div>
              <h2 className="font-['Space_Grotesk'] text-2xl font-bold text-[#141413]">
                {test.title}
              </h2>
            </div>

            <button
              type="button"
              onClick={onClose}
              className="p-1.5 rounded-full text-[#8C8C85] hover:text-[#141413] hover:bg-[#F2F2ED] transition-colors cursor-pointer shrink-0"
              aria-label="Close modal"
            >
              <X className="w-5 h-5" />
            </button>
          </div>

          {/* Quick Metrics Bar */}
          <div className="grid grid-cols-4 gap-3 py-4 border-b border-[#EAEAE5] bg-[#FAF9F6] px-4 rounded-2xl my-5 text-center font-mono">
            <div>
              <span className="text-[10px] text-[#8C8C85] uppercase block">Questions</span>
              <span className="font-['Space_Grotesk'] text-lg font-bold text-[#141413]">
                {testQuestions} Qs
              </span>
              {testType === 'Full-Length' && testQuestions < 65 && (
                <span className="text-[10px] text-[#FF4F17] font-mono block">
                  (Bank: {testQuestions}/65)
                </span>
              )}
            </div>
            <div>
              <span className="text-[10px] text-[#8C8C85] uppercase block">Duration</span>
              <span className="font-['Space_Grotesk'] text-lg font-bold text-[#141413]">
                {testDuration} Mins
              </span>
            </div>
            <div>
              <span className="text-[10px] text-[#8C8C85] uppercase block">Max Marks</span>
              <span className="font-['Space_Grotesk'] text-lg font-bold text-[#141413]">
                {testMarks}
              </span>
            </div>
            <div>
              <span className="text-[10px] text-[#8C8C85] uppercase block">Difficulty</span>
              <span className="font-['Space_Grotesk'] text-xs font-bold text-[#FF4F17] mt-1 block truncate">
                {test.difficulty}
              </span>
            </div>
          </div>

          <div className="space-y-5 overflow-y-auto max-h-[48vh] pr-1">
            {/* 1. Test Overview */}
            <div>
              <h4 className="font-['Space_Grotesk'] text-xs font-bold uppercase tracking-wider text-[#8C8C85] mb-1.5">
                Test Overview
              </h4>
              <p className="text-xs sm:text-sm text-[#474742] leading-relaxed">
                {test.overview}
              </p>
            </div>

            {/* 2. Marking Scheme */}
            <div className="p-4 rounded-2xl bg-[#F5F4F0] border border-[#E5E4DE] space-y-1">
              <h4 className="font-['Space_Grotesk'] text-xs font-bold uppercase tracking-wider text-[#141413] flex items-center gap-1.5">
                <AlertCircle className="w-4 h-4 text-[#FF4F17]" />
                Marking Scheme &amp; Negative Penalties
              </h4>
              <p className="text-xs text-[#5C5C56] leading-relaxed">
                {test.markingScheme}
              </p>
            </div>

            {/* 3. Instructions */}
            <div>
              <h4 className="font-['Space_Grotesk'] text-xs font-bold uppercase tracking-wider text-[#8C8C85] mb-2">
                Official Examination Instructions
              </h4>
              <ul className="space-y-2 text-xs text-[#54544E]">
                {test.instructions?.map((instruction, index) => (
                  <li key={index} className="flex items-start gap-2">
                    <span className="w-1.5 h-1.5 rounded-full bg-[#FF4F17] mt-1.5 shrink-0" />
                    <span>{instruction}</span>
                  </li>
                ))}
              </ul>
            </div>
          </div>
        </div>

        {/* Footer Actions */}
        <div className="pt-5 mt-6 border-t border-[#EAEAE5] flex items-center justify-between gap-4">
          <button
            type="button"
            onClick={onClose}
            className="px-5 py-2.5 rounded-full border border-[#D5D5CE] hover:border-[#141413] text-[#141413] text-xs font-bold transition-all cursor-pointer"
          >
            Cancel
          </button>

          <button
            type="button"
            onClick={() => {
              onClose()
              onStartTest(test)
            }}
            className="inline-flex items-center gap-2 px-6 py-2.5 rounded-full bg-[#141413] hover:bg-[#FF4F17] text-white text-xs font-bold transition-all cursor-pointer shadow-md"
          >
            <Play className="w-3.5 h-3.5 fill-current" />
            <span>{test.isAttempted ? 'Retake Examination' : 'Start Test Now'}</span>
          </button>
        </div>
      </div>
    </div>
  )
}
