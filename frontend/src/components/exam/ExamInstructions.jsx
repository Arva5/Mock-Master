import { useState } from 'react'
import { Clock, HelpCircle, Award, AlertCircle, CheckCircle2, ArrowRight, ArrowLeft } from 'lucide-react'

export function ExamInstructions({ test, examName = 'Graduate Aptitude Test in Engineering — CSE', onStart, onCancel }) {
  const [confirmed, setConfirmed] = useState(false)
  const qCount = test.total_questions ?? test.questions ?? 65
  const testType = test.test_type || test.type || 'Full-Length'

  return (
    <div className="max-w-4xl mx-auto space-y-8 py-6">
      {/* Header Banner */}
      <div className="bg-white border border-[#E7E7E3] rounded-3xl p-6 sm:p-10 shadow-xs relative overflow-hidden">
        <div className="flex flex-col sm:flex-row sm:items-center justify-between gap-4 border-b border-[#F0EFEB] pb-6">
          <div>
            <span className="font-mono text-xs font-semibold text-[#FF4F17] tracking-wider uppercase">
              EXAMINATION INSTRUCTIONS // {test.test_id || test.id}
            </span>
            <h1 className="font-['Space_Grotesk'] text-2xl sm:text-3xl font-bold text-[#141413] mt-1">
              {test.title}
            </h1>
            <p className="text-xs sm:text-sm text-[#6E6E67] mt-1">{examName}</p>
          </div>

          <button
            type="button"
            onClick={onCancel}
            className="self-start sm:self-auto inline-flex items-center gap-1.5 px-4 py-2 rounded-full border border-[#D5D5CE] hover:border-[#141413] text-xs font-medium text-[#141413] transition-colors"
          >
            <ArrowLeft className="w-3.5 h-3.5" />
            <span>Back to Catalog</span>
          </button>
        </div>

        {/* Vital Stats Bar */}
        <div className="grid grid-cols-2 sm:grid-cols-4 gap-4 pt-6 text-[#141413]">
          <div className="p-4 rounded-2xl bg-[#FAF9F6] border border-[#E5E4DE]">
            <span className="text-[10px] font-mono uppercase text-[#8C8C85] block">Duration</span>
            <span className="font-['Space_Grotesk'] text-xl font-bold flex items-center gap-1.5 mt-0.5">
              <Clock className="w-4 h-4 text-[#FF4F17]" />
              {test.duration_mins || test.durationMins || 180} Mins
            </span>
          </div>

          <div className="p-4 rounded-2xl bg-[#FAF9F6] border border-[#E5E4DE]">
            <span className="text-[10px] font-mono uppercase text-[#8C8C85] block">Total Questions</span>
            <span className="font-['Space_Grotesk'] text-xl font-bold flex items-center gap-1.5 mt-0.5">
              <HelpCircle className="w-4 h-4 text-[#FF4F17]" />
              {qCount} Qs
            </span>
            {testType === 'Full-Length' && qCount < 65 && (
              <span className="text-[10px] text-[#FF4F17] font-mono font-medium block mt-1">
                ({qCount} verified in Question Bank / Target: 65)
              </span>
            )}
          </div>

          <div className="p-4 rounded-2xl bg-[#FAF9F6] border border-[#E5E4DE]">
            <span className="text-[10px] font-mono uppercase text-[#8C8C85] block">Maximum Marks</span>
            <span className="font-['Space_Grotesk'] text-xl font-bold flex items-center gap-1.5 mt-0.5">
              <Award className="w-4 h-4 text-[#FF4F17]" />
              {test.total_marks || test.totalMarks || 100} Marks
            </span>
          </div>

          <div className="p-4 rounded-2xl bg-[#FAF9F6] border border-[#E5E4DE]">
            <span className="text-[10px] font-mono uppercase text-[#8C8C85] block">Difficulty Calibration</span>
            <span className="font-['Space_Grotesk'] text-sm font-bold text-[#FF4F17] mt-1 block truncate">
              {test.difficulty || 'Moderate to Hard'}
            </span>
          </div>
        </div>
      </div>

      {/* Marking Scheme & Negative Penalties */}
      <div className="bg-white border border-[#E7E7E3] rounded-3xl p-6 sm:p-8 space-y-4 shadow-xs">
        <h2 className="font-['Space_Grotesk'] text-base font-bold text-[#141413] flex items-center gap-2">
          <AlertCircle className="w-4 h-4 text-[#FF4F17]" />
          Marking Scheme &amp; Negative Penalties
        </h2>
        <div className="p-4 rounded-2xl bg-[#F7F7F4] border border-[#EAEAE5] text-xs sm:text-sm text-[#474742] leading-relaxed">
          {test.marking_scheme || test.markingScheme || (
            <>
              • <strong>1-Mark Questions</strong>: 1 mark for correct answer; -0.33 mark penalty for wrong MCQ response.<br />
              • <strong>2-Mark Questions</strong>: 2 marks for correct answer; -0.66 mark penalty for wrong MCQ response.<br />
              • <strong>Numerical Answer Type (NAT) &amp; MSQ</strong>: No negative marking for incorrect responses.
            </>
          )}
        </div>
      </div>

      {/* Question Type Specific Rules */}
      <div className="bg-white border border-[#E7E7E3] rounded-3xl p-6 sm:p-8 space-y-6 shadow-xs">
        <h2 className="font-['Space_Grotesk'] text-base font-bold text-[#141413]">
          Question Type Specific Guidelines
        </h2>

        <div className="grid grid-cols-1 md:grid-cols-3 gap-4 text-xs">
          <div className="p-4 rounded-2xl border border-[#E5E4DE] bg-[#FAF9F6] space-y-2">
            <span className="px-2 py-0.5 rounded-full text-[10px] font-mono font-bold bg-[#141413] text-white">
              MCQ
            </span>
            <h3 className="font-bold text-[#141413]">Multiple Choice Questions</h3>
            <p className="text-[#5C5C56] leading-relaxed">
              Four options (A, B, C, D) are provided. Exactly <strong>ONE</strong> option is correct. Negative marking applies for wrong selections.
            </p>
          </div>

          <div className="p-4 rounded-2xl border border-[#E5E4DE] bg-[#FAF9F6] space-y-2">
            <span className="px-2 py-0.5 rounded-full text-[10px] font-mono font-bold bg-[#7C3AED] text-white">
              MSQ
            </span>
            <h3 className="font-bold text-[#141413]">Multiple Select Questions</h3>
            <p className="text-[#5C5C56] leading-relaxed">
              One or more options (A, B, C, D) may be correct. Full marks awarded only if all correct choices are checked. <strong>No negative marking</strong>.
            </p>
          </div>

          <div className="p-4 rounded-2xl border border-[#E5E4DE] bg-[#FAF9F6] space-y-2">
            <span className="px-2 py-0.5 rounded-full text-[10px] font-mono font-bold bg-[#16A34A] text-white">
              NAT
            </span>
            <h3 className="font-bold text-[#141413]">Numerical Answer Type</h3>
            <p className="text-[#5C5C56] leading-relaxed">
              No options are given. Enter the precise numerical value using digits and optional decimal point. <strong>No negative marking</strong>.
            </p>
          </div>
        </div>
      </div>

      {/* Question Palette Status Legend */}
      <div className="bg-white border border-[#E7E7E3] rounded-3xl p-6 sm:p-8 space-y-5 shadow-xs">
        <h2 className="font-['Space_Grotesk'] text-base font-bold text-[#141413]">
          Question Palette Color Codes &amp; Symbols
        </h2>

        <div className="grid grid-cols-2 sm:grid-cols-3 md:grid-cols-5 gap-3 text-xs">
          <div className="flex items-center gap-2.5 p-3 rounded-xl bg-[#FAF9F6] border border-[#E5E4DE]">
            <div className="w-7 h-7 rounded-lg bg-[#EAEAE5] text-[#54544E] font-bold font-mono text-xs flex items-center justify-center shrink-0">
              01
            </div>
            <span className="text-[#474742] text-[11px] font-medium leading-tight">
              Not Visited
            </span>
          </div>

          <div className="flex items-center gap-2.5 p-3 rounded-xl bg-orange-50/60 border border-orange-200">
            <div className="w-7 h-7 rounded-lg bg-[#FF4F17] text-white font-bold font-mono text-xs flex items-center justify-center shrink-0">
              02
            </div>
            <span className="text-orange-950 text-[11px] font-medium leading-tight">
              Not Answered
            </span>
          </div>

          <div className="flex items-center gap-2.5 p-3 rounded-xl bg-emerald-50/60 border border-emerald-200">
            <div className="w-7 h-7 rounded-lg bg-[#16A34A] text-white font-bold font-mono text-xs flex items-center justify-center shrink-0">
              03
            </div>
            <span className="text-emerald-950 text-[11px] font-medium leading-tight">
              Answered
            </span>
          </div>

          <div className="flex items-center gap-2.5 p-3 rounded-xl bg-purple-50/60 border border-purple-200">
            <div className="w-7 h-7 rounded-lg bg-[#7C3AED] text-white font-bold font-mono text-xs flex items-center justify-center shrink-0">
              04
            </div>
            <span className="text-purple-950 text-[11px] font-medium leading-tight">
              Marked for Review
            </span>
          </div>

          <div className="flex items-center gap-2.5 p-3 rounded-xl bg-purple-50/60 border border-purple-200">
            <div className="w-7 h-7 rounded-lg bg-[#7C3AED] text-white font-bold font-mono text-xs flex items-center justify-center relative shrink-0">
              05
              <span className="absolute -top-1 -right-1 w-2.5 h-2.5 rounded-full bg-emerald-500 border border-white" />
            </div>
            <span className="text-purple-950 text-[11px] font-medium leading-tight">
              Answered &amp; Marked
            </span>
          </div>
        </div>

        <p className="text-xs text-[#6E6E67]">
          Questions marked for review that also have a saved answer will be evaluated according to standard examination rules.
        </p>
      </div>

      {/* Confirmation & Launch Bar */}
      <div className="bg-white border-2 border-[#141413] rounded-3xl p-6 sm:p-8 space-y-6 shadow-sm">
        <label className="flex items-start gap-3.5 cursor-pointer select-none">
          <input
            type="checkbox"
            checked={confirmed}
            onChange={(e) => setConfirmed(e.target.checked)}
            className="w-5 h-5 mt-0.5 rounded border-[#C4C4BC] text-[#141413] focus:ring-0 focus:ring-offset-0 cursor-pointer shrink-0 accent-[#141413]"
          />
          <span className="text-xs sm:text-sm text-[#141413] font-medium leading-relaxed">
            I have read, understood, and agreed to follow all examination instructions, navigation protocols, and marking schemes. I understand that the timer will count down continuously and auto-submit upon reaching zero.
          </span>
        </label>

        <div className="pt-4 border-t border-[#EAEAE5] flex flex-col sm:flex-row items-center justify-between gap-4">
          <span className="text-xs text-[#8C8C85]">
            Confirmation required before starting examination.
          </span>

          <button
            type="button"
            disabled={!confirmed}
            onClick={onStart}
            className={`w-full sm:w-auto inline-flex items-center justify-center gap-2 px-8 py-3.5 rounded-full font-bold text-sm transition-all shadow-md ${
              confirmed
                ? 'bg-[#141413] hover:bg-[#FF4F17] text-white cursor-pointer'
                : 'bg-[#E5E4DE] text-[#A1A19A] cursor-not-allowed'
            }`}
          >
            <span>Start Test Now</span>
            <ArrowRight className="w-4 h-4" />
          </button>
        </div>
      </div>
    </div>
  )
}

