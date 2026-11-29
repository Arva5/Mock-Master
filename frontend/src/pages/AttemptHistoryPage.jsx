import { useState, useEffect } from 'react'
import { Link, useNavigate } from 'react-router-dom'
import { FormattedQuestionText } from '../components/common/FormattedQuestionText'
import {
  History,
  Award,
  Target,
  ArrowRight,
  Clock,
  Calendar,
  AlertCircle,
  FileText,
  RotateCcw,
  Filter,
  CheckCircle2,
  XCircle,
  X,
  BookOpen,
  Check,
} from 'lucide-react'
import { useExam } from '../context/ExamContext'
import { fetchAttemptHistory, fetchPracticeSessionResult } from '../services/api'

export function AttemptHistoryPage() {
  const navigate = useNavigate()
  const { currentExam } = useExam()

  const [historyList, setHistoryList] = useState([])
  const [isLoading, setIsLoading] = useState(true)
  const [errorMsg, setErrorMsg] = useState(null)

  // Filters
  const [selectedType, setSelectedType] = useState('ALL') // 'ALL' | 'Full-Length' | 'Custom' | 'Practice'
  const [selectedDate, setSelectedDate] = useState('')

  // Practice Review Modal State
  const [activePracticeModal, setActivePracticeModal] = useState(null)
  const [loadingPracticeModal, setLoadingPracticeModal] = useState(false)

  const loadHistory = () => {
    setIsLoading(true)
    setErrorMsg(null)

    fetchAttemptHistory({
      exam: currentExam?.code || 'GATE-CSE',
      testType: selectedType,
      date: selectedDate || null,
      includePractice: true,
    })
      .then((data) => {
        setHistoryList(Array.isArray(data) ? data : [])
      })
      .catch((err) => {
        console.error('Failed to load attempt history:', err)
        setErrorMsg('Could not fetch historical examination attempts.')
      })
      .finally(() => {
        setIsLoading(false)
      })
  }

  useEffect(() => {
    loadHistory()
  }, [currentExam?.code, selectedType, selectedDate])

  // Open solution review for a practice session
  const handleOpenPracticeReview = async (sessionId) => {
    try {
      setLoadingPracticeModal(true)
      const res = await fetchPracticeSessionResult(sessionId)
      setActivePracticeModal(res)
    } catch (err) {
      console.error('Failed to load practice result:', err)
      alert('Could not load solutions for this practice session.')
    } finally {
      setLoadingPracticeModal(false)
    }
  }

  return (
    <div className="space-y-8 sm:space-y-12">
      {/* 1. Header Banner */}
      <div className="bg-white border border-[#E7E7E3] rounded-[2rem] p-6 sm:p-12 relative overflow-hidden shadow-sm">
        <div className="flex flex-col md:flex-row md:items-end justify-between gap-6">
          <div>
            <span className="font-mono text-xs text-[#FF4F17] tracking-widest uppercase font-semibold">
              EXAMINATION RECORD // {currentExam?.code || 'GATE-CSE'}
            </span>
            <h1 className="font-['Space_Grotesk'] text-4xl sm:text-6xl font-bold tracking-tight text-[#141413] mt-2">
              Attempt History
            </h1>
            <p className="text-sm sm:text-base text-[#6E6E67] mt-2 max-w-xl">
              Historical log of all completed Full-Length Mock Tests, Custom Mock Tests, and Practice Drills with scores, accuracy, and detailed question-by-question solution reviews.
            </p>
          </div>

          <div className="flex items-center gap-3">
            <Link
              to="/mock-tests"
              className="inline-flex items-center gap-2 px-5 py-3 rounded-full bg-[#141413] hover:bg-[#FF4F17] text-white text-xs font-bold transition-all shadow-sm cursor-pointer"
            >
              <span>Explore Mock Tests</span>
              <ArrowRight className="w-3.5 h-3.5" />
            </Link>
          </div>
        </div>

        {/* 2. Filter Toolbar */}
        <div className="mt-8 pt-6 border-t border-[#E7E7E3] flex flex-wrap items-center justify-between gap-4">
          {/* Test Type Pills */}
          <div className="flex flex-wrap items-center gap-2">
            {[
              { label: 'All Records', val: 'ALL' },
              { label: 'Full-Length Tests', val: 'Full-Length' },
              { label: 'Custom Tests', val: 'Custom' },
              { label: 'Practice Sessions', val: 'Practice' },
            ].map((tab) => (
              <button
                key={tab.val}
                type="button"
                onClick={() => setSelectedType(tab.val)}
                className={`px-3.5 py-1.5 rounded-full text-xs font-semibold transition-all cursor-pointer ${
                  selectedType === tab.val
                    ? 'bg-[#141413] text-white shadow-xs'
                    : 'bg-[#FAF9F6] border border-[#E7E7E3] text-[#6E6E67] hover:text-[#141413]'
                }`}
              >
                {tab.label}
              </button>
            ))}
          </div>

          {/* Date Filter */}
          <div className="flex items-center gap-2">
            <label className="text-[11px] font-mono uppercase text-[#6E6E67] font-semibold">
              Date:
            </label>
            <input
              type="date"
              value={selectedDate}
              onChange={(e) => setSelectedDate(e.target.value)}
              className="px-3 py-1.5 bg-[#FAF9F6] border border-[#E7E7E3] rounded-xl text-xs text-[#141413] focus:border-[#141413] focus:outline-none"
            />
            {selectedDate && (
              <button
                type="button"
                onClick={() => setSelectedDate('')}
                className="text-xs font-semibold text-[#FF4F17] hover:underline cursor-pointer"
              >
                Clear
              </button>
            )}
          </div>
        </div>
      </div>

      {/* 3. Loading State */}
      {isLoading && (
        <div className="min-h-[30vh] flex flex-col items-center justify-center p-8 space-y-3 text-center">
          <div className="w-8 h-8 border-3 border-[#141413] border-t-transparent rounded-full animate-spin" />
          <span className="font-mono text-xs text-[#8C8C85] uppercase tracking-wider">
            Loading previous attempts...
          </span>
        </div>
      )}

      {/* 4. Error State */}
      {!isLoading && errorMsg && (
        <div className="bg-rose-50 border border-rose-200 rounded-3xl p-6 text-center text-xs font-semibold text-rose-700 flex items-center justify-center gap-2">
          <AlertCircle className="w-4 h-4 shrink-0" />
          <span>{errorMsg}</span>
        </div>
      )}

      {/* 5. Empty State */}
      {!isLoading && !errorMsg && historyList.length === 0 && (
        <div className="bg-white border border-[#E7E7E3] rounded-3xl p-12 text-center space-y-4 max-w-md mx-auto shadow-sm">
          <div className="w-12 h-12 rounded-full bg-[#FAF9F6] border border-[#EAEAE5] flex items-center justify-center mx-auto text-[#8C8C85]">
            <History className="w-6 h-6" />
          </div>
          <div>
            <h3 className="font-['Space_Grotesk'] text-lg font-bold text-[#141413]">
              No Historical Attempts Recorded
            </h3>
            <p className="text-xs text-[#6E6E67] mt-1">
              {selectedType !== 'ALL' || selectedDate
                ? 'No attempts match the current filter selection.'
                : 'Complete a full-length mock test, custom test, or practice session to view your history and solution reviews.'}
            </p>
          </div>
          {selectedType !== 'ALL' || selectedDate ? (
            <button
              type="button"
              onClick={() => {
                setSelectedType('ALL')
                setSelectedDate('')
              }}
              className="inline-flex items-center gap-1.5 px-4 py-2 rounded-full bg-[#141413] text-white text-xs font-semibold cursor-pointer"
            >
              Reset Filters
            </button>
          ) : (
            <button
              type="button"
              onClick={() => navigate('/mock-tests')}
              className="inline-flex items-center gap-1.5 px-5 py-2.5 rounded-full bg-[#141413] hover:bg-[#FF4F17] text-white text-xs font-bold transition-all shadow-xs cursor-pointer"
            >
              <span>Browse Mock Test Catalog</span>
              <ArrowRight className="w-3.5 h-3.5" />
            </button>
          )}
        </div>
      )}

      {/* 6. Historical Attempts Grid */}
      {!isLoading && !errorMsg && historyList.length > 0 && (
        <div className="space-y-4">
          <div className="flex items-center justify-between text-xs font-mono text-[#8C8C85] px-2">
            <span>
              {historyList.length} ATTEMPT{historyList.length > 1 ? 'S' : ''} RECORDED
            </span>
            <span>PERSISTED IN DATABASE // ORDERED BY DATE</span>
          </div>

          <div className="grid grid-cols-1 gap-4">
            {historyList.map((attempt) => {
              const formattedDate = attempt.completed_at
                ? new Date(attempt.completed_at).toLocaleString('en-US', {
                    dateStyle: 'medium',
                    timeStyle: 'short',
                  })
                : 'N/A'

              const isPractice = attempt.record_type === 'practice'

              return (
                <div
                  key={`${attempt.record_type || 'test'}-${attempt.id}`}
                  className="bg-white border border-[#E7E7E3] hover:border-[#141413] rounded-3xl p-6 sm:p-7 flex flex-col md:flex-row md:items-center justify-between gap-6 transition-all shadow-2xs hover:shadow-sm"
                >
                  {/* Left: Test Details */}
                  <div className="space-y-1.5 max-w-lg">
                    <div className="flex flex-wrap items-center gap-2">
                      <span className="font-mono text-xs font-bold text-[#FF4F17]">
                        {attempt.test_id}
                      </span>
                      <span className="px-2 py-0.5 rounded-full text-[10px] font-mono font-bold bg-[#141413] text-white">
                        {attempt.test_type || 'Mock Test'}
                      </span>
                      <span className="px-2 py-0.5 rounded-full text-[10px] font-mono font-bold bg-emerald-50 text-emerald-700 border border-emerald-200">
                        {attempt.status || 'SUBMITTED'}
                      </span>
                      <span className="text-xs text-[#8C8C85] font-mono">
                        {isPractice ? `Drill #${attempt.id}` : `Attempt #${attempt.id}`}
                      </span>
                    </div>

                    <h3 className="font-['Space_Grotesk'] text-lg sm:text-xl font-bold text-[#141413]">
                      {attempt.test_title || `${attempt.exam_code} Test`}
                    </h3>

                    <div className="flex items-center gap-4 text-xs font-mono text-[#6E6E67]">
                      <span className="flex items-center gap-1.5">
                        <Calendar className="w-3.5 h-3.5 text-[#8C8C85]" />
                        {formattedDate}
                      </span>
                      <span>•</span>
                      <span>{attempt.total_questions} Questions</span>
                      {attempt.duration_mins > 0 && (
                        <>
                          <span>•</span>
                          <span>{attempt.duration_mins} mins</span>
                        </>
                      )}
                    </div>
                  </div>

                  {/* Right: Metrics & Action Button */}
                  <div className="flex flex-wrap sm:flex-nowrap items-center gap-6">
                    {/* Score */}
                    <div className="text-left md:text-right">
                      <span className="text-[10px] font-mono uppercase text-[#8C8C85] block">
                        Marks Scored
                      </span>
                      <span className="font-['Space_Grotesk'] text-2xl font-bold text-[#141413]">
                        {attempt.marks_obtained}
                        <span className="text-xs font-normal text-[#8C8C85]">
                          {' '}
                          / {attempt.total_marks_available}
                        </span>
                      </span>
                    </div>

                    {/* Accuracy */}
                    <div className="text-left md:text-right">
                      <span className="text-[10px] font-mono uppercase text-[#8C8C85] block">
                        Accuracy
                      </span>
                      <span className="font-['Space_Grotesk'] text-2xl font-bold text-emerald-700">
                        {attempt.accuracy_percentage}%
                      </span>
                    </div>

                    {/* View Button */}
                    {isPractice ? (
                      <button
                        type="button"
                        onClick={() => handleOpenPracticeReview(attempt.id)}
                        className="inline-flex items-center justify-center gap-1.5 px-5 py-2.5 rounded-full bg-[#141413] hover:bg-[#FF4F17] text-white text-xs font-bold transition-all shadow-xs cursor-pointer shrink-0"
                      >
                        <span>View Review</span>
                        <ArrowRight className="w-3.5 h-3.5" />
                      </button>
                    ) : (
                      <Link
                        to={`/mock-tests/results/${attempt.id}`}
                        className="inline-flex items-center justify-center gap-1.5 px-5 py-2.5 rounded-full bg-[#141413] hover:bg-[#FF4F17] text-white text-xs font-bold transition-all shadow-xs cursor-pointer shrink-0"
                      >
                        <span>View Solutions</span>
                        <ArrowRight className="w-3.5 h-3.5" />
                      </Link>
                    )}
                  </div>
                </div>
              )
            })}
          </div>
        </div>
      )}

      {/* 7. Practice Solution Review Modal */}
      {activePracticeModal && (
        <div className="fixed inset-0 z-50 bg-[#141413]/60 backdrop-blur-xs flex items-center justify-center p-4 overflow-y-auto">
          <div className="bg-white border border-[#E7E7E3] rounded-3xl max-w-3xl w-full max-h-[90vh] overflow-y-auto p-6 sm:p-8 space-y-6 shadow-2xl relative">
            <div className="flex items-center justify-between pb-4 border-b border-[#E7E7E3]">
              <div>
                <span className="font-mono text-[10px] text-[#FF4F17] uppercase tracking-wider font-semibold">
                  PRACTICE SOLUTION REVIEW
                </span>
                <h2 className="font-['Space_Grotesk'] text-xl sm:text-2xl font-bold text-[#141413]">
                  {activePracticeModal.title}
                </h2>
              </div>
              <button
                type="button"
                onClick={() => setActivePracticeModal(null)}
                className="p-2 rounded-xl text-[#6E6E67] hover:text-[#141413] hover:bg-[#FAF9F6] transition-colors cursor-pointer"
              >
                <X className="w-5 h-5" />
              </button>
            </div>

            {/* Modal Metrics Bar */}
            <div className="grid grid-cols-2 sm:grid-cols-4 gap-3">
              <div className="p-3 rounded-xl bg-[#FAF9F6] border border-[#ECECE6]">
                <div className="text-[10px] font-mono uppercase text-[#6E6E67]">Marks Scored</div>
                <div className="font-mono text-lg font-bold text-[#FF4F17]">
                  {activePracticeModal.summary?.marks_obtained} / {activePracticeModal.summary?.total_marks_available}
                </div>
              </div>
              <div className="p-3 rounded-xl bg-emerald-50 border border-emerald-200">
                <div className="text-[10px] font-mono uppercase text-emerald-700">Accuracy</div>
                <div className="font-mono text-lg font-bold text-emerald-800">
                  {activePracticeModal.summary?.accuracy_percentage}%
                </div>
              </div>
              <div className="p-3 rounded-xl bg-[#FAF9F6] border border-[#ECECE6]">
                <div className="text-[10px] font-mono uppercase text-[#6E6E67]">Correct</div>
                <div className="font-mono text-lg font-bold text-[#141413]">
                  {activePracticeModal.summary?.correct_count} of {activePracticeModal.summary?.total_questions}
                </div>
              </div>
              <div className="p-3 rounded-xl bg-rose-50 border border-rose-200">
                <div className="text-[10px] font-mono uppercase text-rose-700">Incorrect</div>
                <div className="font-mono text-lg font-bold text-rose-800">
                  {activePracticeModal.summary?.incorrect_count}
                </div>
              </div>
            </div>

            {/* Questions List */}
            <div className="space-y-6 divide-y divide-[#E7E7E3]">
              {activePracticeModal.questions?.map((q, idx) => (
                <div key={idx} className="pt-6 first:pt-0 space-y-3">
                  <div className="flex items-center justify-between">
                    <span className="font-['Space_Grotesk'] font-bold text-sm text-[#141413]">
                      Question {idx + 1} ({q.question_type})
                    </span>
                    {q.is_correct ? (
                      <span className="px-2.5 py-0.5 rounded-full text-xs font-semibold bg-emerald-50 text-emerald-700 border border-emerald-200">
                        Correct (+{q.marks_obtained})
                      </span>
                    ) : q.user_response === null ? (
                      <span className="px-2.5 py-0.5 rounded-full text-xs font-semibold bg-zinc-100 text-zinc-600">
                        Unanswered
                      </span>
                    ) : (
                      <span className="px-2.5 py-0.5 rounded-full text-xs font-semibold bg-rose-50 text-rose-700 border border-rose-200">
                        Incorrect (-{q.negative_applied})
                      </span>
                    )}
                  </div>

                  <div className="text-sm text-[#141413] leading-relaxed font-serif whitespace-pre-line">
                    <FormattedQuestionText text={q.question_text} />
                  </div>

                  <div className="grid grid-cols-1 sm:grid-cols-2 gap-3 text-xs">
                    <div className="p-3 rounded-xl bg-[#FAF9F6] border border-[#ECECE6]">
                      <div className="text-[10px] font-mono uppercase text-[#6E6E67]">Your Answer</div>
                      <div className="font-semibold text-[#141413] mt-0.5">
                        {q.user_response !== null
                          ? Array.isArray(q.user_response)
                            ? q.user_response.join(', ')
                            : String(q.user_response)
                          : 'None'}
                      </div>
                    </div>
                    <div className="p-3 rounded-xl bg-emerald-50/60 border border-emerald-200">
                      <div className="text-[10px] font-mono uppercase text-emerald-700">Verified Correct Answer</div>
                      <div className="font-semibold text-emerald-900 mt-0.5">
                        {Array.isArray(q.correct_answer)
                          ? q.correct_answer.join(', ')
                          : String(q.correct_answer)}
                      </div>
                    </div>
                  </div>

                  {q.explanation && (
                    <div className="p-3.5 rounded-xl bg-[#F6F5F0] border border-[#E5E4DE] text-xs space-y-1">
                      <div className="font-mono text-[10px] uppercase font-bold text-[#FF4F17]">
                        EXPLANATION
                      </div>
                      <div className="text-[#3A3A35] leading-relaxed whitespace-pre-line">
                        {q.explanation}
                      </div>
                    </div>
                  )}
                </div>
              ))}
            </div>

            <div className="pt-4 border-t border-[#E7E7E3] text-right">
              <button
                type="button"
                onClick={() => setActivePracticeModal(null)}
                className="px-5 py-2 rounded-full bg-[#141413] text-white text-xs font-semibold cursor-pointer"
              >
                Close Review
              </button>
            </div>
          </div>
        </div>
      )}
    </div>
  )
}
