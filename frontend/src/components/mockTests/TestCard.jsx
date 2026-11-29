import { Clock, HelpCircle, Award, ArrowUpRight, CheckCircle2 } from 'lucide-react'

export function TestCard({ test, onSelectTest, onStartTest }) {
  const testId = test.id || test.test_id
  const testType = test.type || test.test_type
  const testQuestions = test.total_questions ?? test.questions
  const testDuration = test.durationMins || test.duration_mins
  const testMarks = test.totalMarks || test.total_marks

  return (
    <div className="group bg-white border border-[#E7E7E3] hover:border-[#141413] rounded-3xl p-6 sm:p-7 transition-all duration-200 flex flex-col justify-between hover:shadow-xs">
      <div>
        {/* Top Header: Unique ID + Type + Status */}
        <div className="flex items-center justify-between gap-2">
          <div className="flex items-center gap-2">
            <span className="font-mono text-xs font-bold text-[#141413] bg-[#F4F3EE] px-2.5 py-0.5 rounded-full border border-[#E5E4DE]">
              {testId}
            </span>
            <span className="text-[11px] font-mono px-2 py-0.5 rounded-full border border-[#E5E4DE] text-[#61615B] bg-[#FAF9F6]">
              {testType}
            </span>
          </div>

          {test.isAttempted ? (
            <span className="inline-flex items-center gap-1 text-[11px] font-mono text-emerald-700 bg-emerald-50 px-2.5 py-0.5 rounded-full border border-emerald-200">
              <CheckCircle2 className="w-3 h-3 text-emerald-600" />
              <span>Score: {test.score}</span>
            </span>
          ) : (
            <span className="text-[11px] font-mono text-[#8C8C85]">
              Not Attempted
            </span>
          )}
        </div>

        {/* Title */}
        <h3
          onClick={() => onSelectTest(test)}
          className="font-['Space_Grotesk'] text-lg font-bold text-[#141413] mt-3 group-hover:text-[#FF4F17] transition-colors cursor-pointer leading-snug"
        >
          {test.title}
        </h3>

        {/* Difficulty Label */}
        <div className="mt-2 flex items-center gap-2">
          <span className="text-[11px] font-mono uppercase tracking-wider text-[#FF4F17] font-semibold">
            Difficulty:
          </span>
          <span className="text-xs text-[#54544E] font-medium">
            {test.difficulty}
          </span>
        </div>

        {/* Specs Grid */}
        <div className="mt-5 grid grid-cols-3 gap-2 py-3 border-y border-[#F0EFEB] text-xs font-mono text-[#54544E]">
          <div className="flex items-center gap-1.5 flex-wrap">
            <HelpCircle className="w-3.5 h-3.5 text-[#A1A19A]" />
            <span>{testQuestions} Qs</span>
            {testType === 'Full-Length' && testQuestions < 65 && (
              <span
                className="text-[10px] text-[#FF4F17] font-mono font-medium"
                title={`Target: 65 questions. Currently ${testQuestions} verified questions available in question bank.`}
              >
                ({testQuestions}/65)
              </span>
            )}
          </div>
          <div className="flex items-center gap-1.5">
            <Clock className="w-3.5 h-3.5 text-[#A1A19A]" />
            <span>{testDuration} Mins</span>
          </div>
          <div className="flex items-center gap-1.5">
            <Award className="w-3.5 h-3.5 text-[#A1A19A]" />
            <span>{testMarks} Marks</span>
          </div>
        </div>
      </div>

      {/* Card Footer: Metadata & Action Buttons */}
      <div className="mt-6 pt-2 flex items-center justify-between gap-3">
        <button
          type="button"
          onClick={() => onSelectTest(test)}
          className="text-xs font-semibold text-[#6E6E67] hover:text-[#141413] underline underline-offset-4 cursor-pointer"
        >
          View Details
        </button>

        <button
          type="button"
          onClick={() => onStartTest(test)}
          className="inline-flex items-center gap-1.5 px-4 py-2 rounded-full text-xs font-bold transition-all cursor-pointer bg-[#141413] hover:bg-[#FF4F17] text-white shadow-xs"
        >
          <span>{test.isAttempted ? 'Retake Test' : 'Start Test'}</span>
          <ArrowUpRight className="w-3.5 h-3.5" />
        </button>
      </div>
    </div>
  )
}
