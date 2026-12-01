import { useState, useEffect } from 'react'
import { ArrowLeft, ArrowRight, Bookmark, RotateCcw, Check, Sparkles } from 'lucide-react'
import { FormattedQuestionText, FormattedMathText } from '../common/FormattedQuestionText'

export function QuestionCard({
  question,
  questionNumber,
  totalQuestions,
  currentResponse,
  onSaveAndNext,
  onMarkForReview,
  onClearResponse,
  onPrevious,
  onNext,
  isFirst,
  isLast,
}) {
  // Local state for the interactive response of current question
  const [selectedResponse, setSelectedResponse] = useState(
    currentResponse?.response_data ?? (question.question_type === 'MSQ' ? [] : '')
  )

  // Sync state whenever question changes
  useEffect(() => {
    setSelectedResponse(
      currentResponse?.response_data ?? (question.question_type === 'MSQ' ? [] : '')
    )
  }, [question.id, currentResponse])

  // Handle MCQ selection
  const handleSelectMCQ = (optionId) => {
    setSelectedResponse(optionId)
  }

  // Handle MSQ selection (toggle key)
  const handleToggleMSQ = (optionId) => {
    const currentList = Array.isArray(selectedResponse) ? selectedResponse : []
    if (currentList.includes(optionId)) {
      setSelectedResponse(currentList.filter((k) => k !== optionId))
    } else {
      setSelectedResponse([...currentList, optionId].sort())
    }
  }

  // Handle NAT input
  const handleChangeNAT = (e) => {
    setSelectedResponse(e.target.value)
  }

  const handleSaveAndNext = () => {
    onSaveAndNext(selectedResponse)
  }

  const handleMarkForReview = () => {
    onMarkForReview(selectedResponse)
  }

  const handleClear = () => {
    const empty = question.question_type === 'MSQ' ? [] : ''
    setSelectedResponse(empty)
    onClearResponse()
  }

  // Format options normalized
  const formattedOptions = (question.options || []).map((opt, idx) => {
    if (typeof opt === 'string') {
      const letter = String.fromCharCode(65 + idx)
      return { id: letter, text: opt }
    }
    return {
      id: opt.id || opt.key || String.fromCharCode(65 + idx),
      text: opt.text || String(opt),
    }
  })

  return (
    <div className="bg-white border border-[#E7E7E3] rounded-3xl p-6 sm:p-9 flex flex-col justify-between shadow-xs space-y-8 min-h-[620px]">
      <div>
        {/* Top Info Bar */}
        <div className="flex flex-wrap items-center justify-between gap-3 pb-5 border-b border-[#F0EFEB]">
          <div className="flex items-center gap-2.5">
            <span className="font-mono text-xs font-bold text-[#141413] bg-[#FAF9F6] border border-[#E5E4DE] px-3 py-1 rounded-full">
              Question {String(questionNumber).padStart(2, '0')} / {totalQuestions}
            </span>

            {question.subject_name && (
              <span className="text-xs font-mono text-[#6E6E67] bg-[#F7F7F4] px-2.5 py-1 rounded-full border border-[#EAEAE5] hidden sm:inline-block">
                {question.subject_name} {question.topic_name ? `• ${question.topic_name}` : ''}
              </span>
            )}
          </div>

          <div className="flex items-center gap-2">
            <span className="font-mono text-xs font-bold px-2.5 py-0.5 rounded-full bg-[#141413] text-white">
              {question.question_type}
            </span>
            <span className="font-mono text-xs px-2.5 py-0.5 rounded-full bg-emerald-50 text-emerald-700 border border-emerald-200">
              +{parseFloat(question.marks).toFixed(2)}
            </span>
            {parseFloat(question.negative_marking) > 0 ? (
              <span className="font-mono text-xs px-2.5 py-0.5 rounded-full bg-rose-50 text-rose-700 border border-rose-200">
                -{parseFloat(question.negative_marking).toFixed(2)}
              </span>
            ) : (
              <span className="font-mono text-[11px] px-2 py-0.5 rounded-full bg-slate-50 text-slate-500 border border-slate-200">
                No Negative
              </span>
            )}
          </div>
        </div>

        {/* Stimulus / Reading Comprehension Passage / DILR Caselet */}
        {question.set_content && (
          <div className="my-5 p-5 sm:p-6 bg-[#FAF9F6] border border-[#E5E4DE] rounded-2xl max-h-[380px] overflow-y-auto">
            <div className="flex items-center justify-between mb-3 pb-2 border-b border-[#EAEAE5]">
              <span className="font-mono text-xs font-bold uppercase tracking-wider text-[#FF4F17]">
                {question.set_title || (question.set_type === 'RC' ? 'Reading Comprehension Passage' : 'Data Interpretation & Logical Reasoning Caselet')}
              </span>
              {question.set_order && (
                <span className="text-xs font-mono text-[#7A7A73]">
                  Question {question.set_order} of set
                </span>
              )}
            </div>
            <FormattedQuestionText
              text={question.set_content}
              className="font-['Plus_Jakarta_Sans'] text-sm sm:text-base text-[#2E2E2A] leading-relaxed whitespace-pre-wrap select-text"
            />
          </div>
        )}

        {/* Question Statement */}
        <div className="py-5">
          <FormattedQuestionText
            text={question.question_text}
            className="font-['Plus_Jakarta_Sans'] text-base sm:text-lg text-[#141413] font-medium leading-relaxed whitespace-pre-wrap select-text"
          />
        </div>

        {/* Interactive Response Area */}
        <div className="pt-2 pb-6">
          {question.question_type === 'MCQ' && (
            <div className="space-y-3">
              <span className="text-[11px] font-mono text-[#8C8C85] uppercase block mb-1">
                Select exactly one option:
              </span>
              <div className="grid grid-cols-1 gap-3">
                {formattedOptions.map((opt) => {
                  const isSelected = selectedResponse === opt.id
                  return (
                    <button
                      key={opt.id}
                      type="button"
                      onClick={() => handleSelectMCQ(opt.id)}
                      className={`w-full text-left p-4 rounded-2xl border transition-all cursor-pointer flex items-start gap-3.5 select-none ${
                        isSelected
                          ? 'border-[#141413] bg-[#FAF9F6] ring-1 ring-[#141413]'
                          : 'border-[#E7E7E3] hover:border-[#141413]/60 bg-white'
                      }`}
                    >
                      <span
                        className={`w-6 h-6 rounded-full font-mono text-xs font-bold flex items-center justify-center shrink-0 mt-0.5 transition-colors ${
                          isSelected
                            ? 'bg-[#141413] text-white'
                            : 'bg-[#F0EFEB] text-[#54544E]'
                        }`}
                      >
                        {opt.id}
                      </span>
                      <span className="text-sm text-[#141413] font-medium leading-normal pt-0.5">
                        <FormattedMathText text={opt.text} />
                      </span>
                    </button>
                  )
                })}
              </div>
            </div>
          )}

          {question.question_type === 'MSQ' && (
            <div className="space-y-3">
              <span className="text-[11px] font-mono text-[#7C3AED] uppercase block mb-1 font-semibold">
                Multiple choices may be correct (Select all that apply):
              </span>
              <div className="grid grid-cols-1 gap-3">
                {formattedOptions.map((opt) => {
                  const isChecked = Array.isArray(selectedResponse) && selectedResponse.includes(opt.id)
                  return (
                    <button
                      key={opt.id}
                      type="button"
                      onClick={() => handleToggleMSQ(opt.id)}
                      className={`w-full text-left p-4 rounded-2xl border transition-all cursor-pointer flex items-start gap-3.5 select-none ${
                        isChecked
                          ? 'border-[#7C3AED] bg-purple-50/40 ring-1 ring-[#7C3AED]'
                          : 'border-[#E7E7E3] hover:border-[#7C3AED]/50 bg-white'
                      }`}
                    >
                      <span
                        className={`w-6 h-6 rounded-lg font-mono text-xs font-bold flex items-center justify-center shrink-0 mt-0.5 transition-colors ${
                          isChecked
                            ? 'bg-[#7C3AED] text-white'
                            : 'bg-[#F0EFEB] text-[#54544E]'
                        }`}
                      >
                        {isChecked ? <Check className="w-3.5 h-3.5 stroke-[3]" /> : opt.id}
                      </span>
                      <span className="text-sm text-[#141413] font-medium leading-normal pt-0.5">
                        <FormattedMathText text={opt.text} />
                      </span>
                    </button>
                  )
                })}
              </div>
            </div>
          )}

          {(question.question_type === 'NAT' || question.question_type === 'TITA') && (
            <div className="space-y-3 max-w-md">
              <span className="text-[11px] font-mono text-[#8C8C85] uppercase block mb-1">
                {question.question_type === 'TITA' ? 'Type in the answer (TITA / Non-MCQ):' : 'Enter numerical answer:'}
              </span>
              <div className="p-4 rounded-2xl bg-[#FAF9F6] border border-[#E5E4DE] space-y-3">
                <input
                  type={question.question_type === 'TITA' ? "text" : "number"}
                  step="any"
                  value={selectedResponse || ''}
                  onChange={handleChangeNAT}
                  placeholder={question.question_type === 'TITA' ? "e.g. 15 or 3412" : "e.g. 14 or 42.5"}
                  className="w-full px-4 py-3 bg-white border border-[#D5D5CE] focus:border-[#141413] rounded-xl font-mono text-base font-bold text-[#141413] outline-none transition-colors"
                />
                <span className="text-xs text-[#6E6E67] block">
                  {question.question_type === 'TITA'
                    ? 'Type the numeric value or sequence. No negative marking for TITA questions.'
                    : 'Use the official onscreen input. Decimal numbers and negative values are permitted.'}
                </span>
              </div>
            </div>
          )}
        </div>
      </div>

      {/* Bottom Action Controls */}
      <div className="pt-6 border-t border-[#F0EFEB] flex flex-wrap items-center justify-between gap-3">
        {/* Left: Previous Navigation & Clear */}
        <div className="flex items-center gap-2">
          <button
            type="button"
            disabled={isFirst}
            onClick={onPrevious}
            className={`inline-flex items-center gap-1.5 px-4 py-2.5 rounded-full text-xs font-bold border transition-all ${
              isFirst
                ? 'border-[#EAEAE5] text-[#A1A19A] cursor-not-allowed'
                : 'border-[#D5D5CE] hover:border-[#141413] text-[#141413] cursor-pointer'
            }`}
          >
            <ArrowLeft className="w-3.5 h-3.5" />
            <span>Previous</span>
          </button>

          <button
            type="button"
            onClick={handleClear}
            className="inline-flex items-center gap-1.5 px-4 py-2.5 rounded-full text-xs font-semibold text-[#6E6E67] hover:text-rose-600 border border-transparent hover:border-rose-200 transition-colors cursor-pointer"
          >
            <RotateCcw className="w-3.5 h-3.5" />
            <span>Clear Response</span>
          </button>
        </div>

        {/* Right: Review, Next & Save Actions */}
        <div className="flex items-center gap-2">
          <button
            type="button"
            onClick={handleMarkForReview}
            className="inline-flex items-center gap-1.5 px-4 py-2.5 rounded-full text-xs font-bold bg-purple-50 text-purple-700 hover:bg-purple-100 border border-purple-200 transition-all cursor-pointer"
          >
            <Bookmark className="w-3.5 h-3.5" />
            <span>Mark for Review &amp; Next</span>
          </button>

          <button
            type="button"
            onClick={handleSaveAndNext}
            className="inline-flex items-center gap-2 px-6 py-2.5 rounded-full bg-[#141413] hover:bg-[#FF4F17] text-white text-xs font-bold transition-all cursor-pointer shadow-xs"
          >
            <span>Save &amp; Next</span>
            <ArrowRight className="w-3.5 h-3.5" />
          </button>
        </div>
      </div>
    </div>
  )
}

