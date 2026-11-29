import { CheckCircle2, AlertTriangle, X, ArrowRight } from 'lucide-react'

export function SubmitConfirmationModal({
  isOpen,
  onClose,
  onConfirmSubmit,
  isSubmitting,
  summary = {},
  isSubmitted = false,
  submissionResult = null,
  onFinishExam,
  onViewResults,
}) {
  if (!isOpen) return null

  return (
    <div className="fixed inset-0 z-50 flex items-center justify-center p-4 bg-[#141413]/60 backdrop-blur-xs animate-in fade-in duration-200">
      <div className="bg-white border border-[#E7E7E3] rounded-3xl max-w-lg w-full p-6 sm:p-8 shadow-xl space-y-6">
        {/* Header */}
        <div className="flex items-center justify-between pb-4 border-b border-[#F0EFEB]">
          <div className="flex items-center gap-2">
            {isSubmitted ? (
              <CheckCircle2 className="w-5 h-5 text-emerald-600" />
            ) : (
              <AlertTriangle className="w-5 h-5 text-[#FF4F17]" />
            )}
            <h3 className="font-['Space_Grotesk'] text-lg font-bold text-[#141413]">
              {isSubmitted ? 'Examination Submitted' : 'Submit Examination?'}
            </h3>
          </div>

          {!isSubmitted && (
            <button
              type="button"
              onClick={onClose}
              className="w-8 h-8 rounded-full bg-[#FAF9F6] border border-[#EAEAE5] flex items-center justify-center text-[#6E6E67] hover:text-[#141413] transition-colors cursor-pointer"
            >
              <X className="w-4 h-4" />
            </button>
          )}
        </div>

        {/* Content */}
        {!isSubmitted ? (
          <div className="space-y-5">
            <p className="text-xs sm:text-sm text-[#54544E] leading-relaxed">
              Please review your question response distribution before submitting. Once submitted, you cannot resume or alter your responses.
            </p>

            {/* Summary Statistics Table */}
            <div className="rounded-2xl border border-[#E5E4DE] bg-[#FAF9F6] p-4 space-y-2 text-xs font-mono">
              <div className="flex items-center justify-between py-1 border-b border-[#EAEAE5]">
                <span className="text-[#6E6E67]">Total Questions</span>
                <span className="font-bold text-[#141413]">{summary.total_questions || 0}</span>
              </div>
              <div className="flex items-center justify-between py-1 border-b border-[#EAEAE5]">
                <span className="text-emerald-700 flex items-center gap-1.5">
                  <span className="w-2 h-2 rounded-full bg-emerald-600" /> Answered
                </span>
                <span className="font-bold text-emerald-800">{summary.answered || 0}</span>
              </div>
              <div className="flex items-center justify-between py-1 border-b border-[#EAEAE5]">
                <span className="text-orange-700 flex items-center gap-1.5">
                  <span className="w-2 h-2 rounded-full bg-[#FF4F17]" /> Not Answered
                </span>
                <span className="font-bold text-orange-800">{summary.not_answered || 0}</span>
              </div>
              <div className="flex items-center justify-between py-1 border-b border-[#EAEAE5]">
                <span className="text-purple-700 flex items-center gap-1.5">
                  <span className="w-2 h-2 rounded-full bg-purple-600" /> Marked for Review
                </span>
                <span className="font-bold text-purple-800">{summary.marked_for_review || 0}</span>
              </div>
              <div className="flex items-center justify-between py-1 border-b border-[#EAEAE5]">
                <span className="text-purple-700 flex items-center gap-1.5">
                  <span className="w-2 h-2 rounded-full bg-purple-600" /> Answered &amp; Marked
                </span>
                <span className="font-bold text-purple-800">{summary.answered_and_marked_for_review || 0}</span>
              </div>
              <div className="flex items-center justify-between py-1">
                <span className="text-[#8C8C85] flex items-center gap-1.5">
                  <span className="w-2 h-2 rounded-full bg-[#C4C4BC]" /> Not Visited
                </span>
                <span className="font-bold text-[#8C8C85]">{summary.not_visited || 0}</span>
              </div>
            </div>

            {/* Warning if unanswered */}
            {(summary.not_answered > 0 || summary.not_visited > 0) && (
              <p className="text-xs text-amber-700 bg-amber-50 p-3 rounded-xl border border-amber-200">
                You have {((summary.not_answered || 0) + (summary.not_visited || 0))} unanswered questions. Are you sure you wish to finalize now?
              </p>
            )}

            {/* Actions */}
            <div className="pt-3 flex items-center justify-end gap-3">
              <button
                type="button"
                onClick={onClose}
                className="px-5 py-2.5 rounded-full border border-[#D5D5CE] hover:border-[#141413] text-xs font-bold text-[#141413] transition-colors cursor-pointer"
              >
                Return to Test
              </button>
              <button
                type="button"
                disabled={isSubmitting}
                onClick={onConfirmSubmit}
                className="inline-flex items-center gap-2 px-6 py-2.5 rounded-full bg-[#141413] hover:bg-[#FF4F17] text-white text-xs font-bold transition-all shadow-md cursor-pointer disabled:opacity-50"
              >
                <span>{isSubmitting ? 'Submitting...' : 'Yes, Submit Test'}</span>
                <ArrowRight className="w-3.5 h-3.5" />
              </button>
            </div>
          </div>
        ) : (
          /* Submission Completed Screen */
          <div className="space-y-6 text-center py-2">
            <div className="w-14 h-14 rounded-full bg-emerald-50 border border-emerald-200 text-emerald-600 flex items-center justify-center mx-auto">
              <CheckCircle2 className="w-7 h-7" />
            </div>

            <div>
              <h4 className="font-['Space_Grotesk'] text-xl font-bold text-[#141413]">
                Test Successfully Recorded
              </h4>
              <p className="text-xs sm:text-sm text-[#6E6E67] mt-1 max-w-sm mx-auto">
                Your examination responses and attempt session have been securely saved to the database.
              </p>
            </div>

            <div className="rounded-2xl border border-[#E5E4DE] bg-[#FAF9F6] p-4 text-xs font-mono grid grid-cols-2 gap-3 text-left">
              <div>
                <span className="text-[#8C8C85] text-[10px] block uppercase">Attempt ID</span>
                <span className="font-bold text-[#141413]">#{submissionResult?.attempt_id || 'N/A'}</span>
              </div>
              <div>
                <span className="text-[#8C8C85] text-[10px] block uppercase">Submission Status</span>
                <span className="font-bold text-emerald-600">{submissionResult?.status || 'SUBMITTED'}</span>
              </div>
              <div>
                <span className="text-[#8C8C85] text-[10px] block uppercase">Marks Scored</span>
                <span className="font-bold text-[#141413]">
                  {submissionResult?.result?.marks_obtained ?? 'N/A'}
                  {submissionResult?.result?.total_marks_available
                    ? ` / ${submissionResult.result.total_marks_available}`
                    : ''}
                </span>
              </div>
              <div>
                <span className="text-[#8C8C85] text-[10px] block uppercase">Accuracy</span>
                <span className="font-bold text-emerald-700">
                  {submissionResult?.result?.accuracy_percentage
                    ? `${submissionResult.result.accuracy_percentage}%`
                    : 'Evaluated'}
                </span>
              </div>
            </div>

            <div className="space-y-2 pt-2">
              <button
                type="button"
                onClick={onViewResults || onFinishExam}
                className="w-full inline-flex items-center justify-center gap-2 px-6 py-3 rounded-full bg-[#141413] hover:bg-[#FF4F17] text-white text-xs font-bold transition-all shadow-md cursor-pointer"
              >
                <span>View Detailed Scorecard &amp; Review</span>
                <ArrowRight className="w-4 h-4" />
              </button>

              <button
                type="button"
                onClick={onFinishExam}
                className="w-full inline-flex items-center justify-center gap-1.5 px-4 py-2 rounded-full border border-[#D5D5CE] hover:border-[#141413] text-xs font-semibold text-[#54544E] transition-colors cursor-pointer"
              >
                <span>Back to Mock Test Catalog</span>
              </button>
            </div>
          </div>
        )}
      </div>
    </div>
  )
}

