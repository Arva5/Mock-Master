import { useState, useEffect } from 'react'
import { Link, useNavigate } from 'react-router-dom'
import { FormattedQuestionText, FormattedMathText } from '../components/common/FormattedQuestionText'
import {
  Bookmark,
  BookmarkX,
  Play,
  Filter,
  CheckCircle2,
  AlertCircle,
  HelpCircle,
  Sparkles,
  BookOpen,
  ArrowRight,
  Trash2,
  RefreshCw,
  ChevronDown,
  Layers,
  ChevronUp,
} from 'lucide-react'
import { useExam } from '../context/ExamContext'
import {
  fetchBookmarks,
  removeBookmark,
  startBookmarkPractice,
  fetchExamSubjects,
  fetchSubjectTopics,
} from '../services/api'

export function BookmarksPage() {
  const navigate = useNavigate()
  const { currentExam } = useExam()

  const [bookmarks, setBookmarks] = useState([])
  const [loading, setLoading] = useState(true)
  const [errorMsg, setErrorMsg] = useState(null)

  // Filter options
  const [subjectsList, setSubjectsList] = useState([])
  const [topicsList, setTopicsList] = useState([])
  const [selectedSubject, setSelectedSubject] = useState('ALL')
  const [selectedTopic, setSelectedTopic] = useState('ALL')
  const [selectedDifficulty, setSelectedDifficulty] = useState('ALL')
  const [selectedType, setSelectedType] = useState('ALL')

  // Expanded explanations state: { [bookmarkId]: boolean }
  const [expandedSolutions, setExpandedSolutions] = useState({})

  // Practise launching state
  const [launchingPractice, setLaunchingPractice] = useState(false)

  // Load syllabus subjects for dropdown
  useEffect(() => {
    fetchExamSubjects(currentExam.code)
      .then((data) => {
        const list = Array.isArray(data) ? data : data.results || []
        setSubjectsList(list)
      })
      .catch((err) => console.error('Failed to load subjects:', err))
  }, [currentExam.code])

  // Load topics when subject filter changes
  useEffect(() => {
    if (selectedSubject === 'ALL') {
      setTopicsList([])
      setSelectedTopic('ALL')
      return
    }
    const subObj = subjectsList.find(
      (s) => String(s.id) === String(selectedSubject) || s.name === selectedSubject
    )
    if (subObj) {
      fetchSubjectTopics(subObj.id)
        .then((data) => {
          const list = Array.isArray(data) ? data : data.results || []
          setTopicsList(list)
        })
        .catch(() => setTopicsList([]))
    }
    setSelectedTopic('ALL')
  }, [selectedSubject, subjectsList])

  // Load Bookmarks with filters
  const loadBookmarks = () => {
    setLoading(true)
    setErrorMsg(null)

    const params = {
      exam: currentExam.code,
    }
    if (selectedSubject !== 'ALL') params.subject = selectedSubject
    if (selectedTopic !== 'ALL') params.topic = selectedTopic
    if (selectedDifficulty !== 'ALL') params.difficulty = selectedDifficulty
    if (selectedType !== 'ALL') params.questionType = selectedType

    fetchBookmarks(params)
      .then((data) => {
        setBookmarks(Array.isArray(data) ? data : data.results || [])
      })
      .catch((err) => {
        console.error('Failed to load bookmarks:', err)
        setErrorMsg('Could not fetch bookmarked questions.')
      })
      .finally(() => {
        setLoading(false)
      })
  }

  useEffect(() => {
    loadBookmarks()
  }, [currentExam.code, selectedSubject, selectedTopic, selectedDifficulty, selectedType])

  // Handle Remove Bookmark
  const handleRemoveBookmark = async (bookmarkId) => {
    try {
      await removeBookmark(bookmarkId)
      setBookmarks((prev) => prev.filter((b) => b.id !== bookmarkId))
    } catch (err) {
      console.error('Failed to remove bookmark:', err)
      alert('Could not remove bookmark. Please try again.')
    }
  }

  // Handle Solution Drawer Toggle
  const toggleSolution = (bookmarkId) => {
    setExpandedSolutions((prev) => ({
      ...prev,
      [bookmarkId]: !prev[bookmarkId],
    }))
  }

  // Handle Start Practising Bookmarked Questions
  const handleStartPractice = async () => {
    if (bookmarks.length === 0) return
    try {
      setLaunchingPractice(true)
      const res = await startBookmarkPractice({
        exam: currentExam.code,
        bookmarkIds: bookmarks.map((b) => b.id),
        difficulty: selectedDifficulty !== 'ALL' ? selectedDifficulty : null,
        count: bookmarks.length,
      })

      if (!res.questions || res.questions.length === 0) {
        alert('No questions available to practice.')
        return
      }

      navigate('/practice/session', {
        state: { sessionData: res },
      })
    } catch (err) {
      console.error('Failed to launch bookmark practice:', err)
      alert(err.message || 'Could not start practice session.')
    } finally {
      setLaunchingPractice(false)
    }
  }

  return (
    <div className="space-y-8 sm:space-y-12">
      {/* 1. Header Banner */}
      <div className="bg-white border border-[#E7E7E3] rounded-[2rem] p-6 sm:p-12 relative overflow-hidden shadow-sm">
        <div className="flex flex-col md:flex-row md:items-end justify-between gap-6">
          <div>
            <div className="flex items-center gap-2">
              <span className="font-mono text-xs text-[#FF4F17] tracking-widest uppercase font-semibold">
                REPOSITORY // {currentExam.code}
              </span>
              <span className="inline-flex items-center gap-1 px-2.5 py-0.5 rounded-full text-[10px] font-bold bg-[#FAF9F6] text-[#141413] border border-[#E7E7E3]">
                <Bookmark className="w-3 h-3 text-[#FF4F17]" />
                {bookmarks.length} Saved
              </span>
            </div>
            <h1 className="font-['Space_Grotesk'] text-4xl sm:text-6xl font-bold tracking-tight text-[#141413] mt-2">
              Bookmarks
            </h1>
            <p className="text-sm sm:text-base text-[#6E6E67] mt-2 max-w-xl">
              Questions flagged during mock test runs and practice sessions for conceptual reinforcement before the {currentExam.code} examination.
            </p>
          </div>

          <div className="flex flex-wrap items-center gap-3">
            <button
              type="button"
              disabled={bookmarks.length === 0 || launchingPractice}
              onClick={handleStartPractice}
              className="inline-flex items-center gap-2 px-5 py-3 rounded-full bg-[#141413] hover:bg-[#FF4F17] disabled:opacity-40 disabled:cursor-not-allowed text-white text-xs font-bold transition-all cursor-pointer shadow-sm"
            >
              {launchingPractice ? (
                <>
                  <RefreshCw className="w-4 h-4 animate-spin" />
                  <span>Preparing Drill...</span>
                </>
              ) : (
                <>
                  <Play className="w-4 h-4 fill-white" />
                  <span>Practise Bookmarks ({bookmarks.length})</span>
                </>
              )}
            </button>
          </div>
        </div>

        {/* Filter Toolbar */}
        <div className="mt-8 pt-6 border-t border-[#E7E7E3] grid grid-cols-1 sm:grid-cols-2 lg:grid-cols-4 gap-3">
          {/* Subject Filter */}
          <div>
            <label className="block text-[10px] font-mono uppercase tracking-wider text-[#6E6E67] mb-1 font-semibold">
              Filter by Subject
            </label>
            <select
              value={selectedSubject}
              onChange={(e) => setSelectedSubject(e.target.value)}
              className="w-full px-3 py-2 bg-[#FAF9F6] border border-[#E7E7E3] rounded-xl text-xs text-[#141413] focus:border-[#141413] focus:outline-none"
            >
              <option value="ALL">All Subjects</option>
              {subjectsList.map((sub) => (
                <option key={sub.id} value={sub.id}>
                  {sub.name}
                </option>
              ))}
            </select>
          </div>

          {/* Topic Filter */}
          <div>
            <label className="block text-[10px] font-mono uppercase tracking-wider text-[#6E6E67] mb-1 font-semibold">
              Filter by Topic
            </label>
            <select
              disabled={selectedSubject === 'ALL' || topicsList.length === 0}
              value={selectedTopic}
              onChange={(e) => setSelectedTopic(e.target.value)}
              className="w-full px-3 py-2 bg-[#FAF9F6] border border-[#E7E7E3] disabled:opacity-40 rounded-xl text-xs text-[#141413] focus:border-[#141413] focus:outline-none"
            >
              <option value="ALL">All Topics</option>
              {topicsList.map((top) => (
                <option key={top.id} value={top.id}>
                  {top.name}
                </option>
              ))}
            </select>
          </div>

          {/* Difficulty Filter */}
          <div>
            <label className="block text-[10px] font-mono uppercase tracking-wider text-[#6E6E67] mb-1 font-semibold">
              Difficulty
            </label>
            <select
              value={selectedDifficulty}
              onChange={(e) => setSelectedDifficulty(e.target.value)}
              className="w-full px-3 py-2 bg-[#FAF9F6] border border-[#E7E7E3] rounded-xl text-xs text-[#141413] focus:border-[#141413] focus:outline-none"
            >
              <option value="ALL">All Difficulties</option>
              <option value="EASY">Easy</option>
              <option value="MEDIUM">Medium</option>
              <option value="HARD">Hard</option>
            </select>
          </div>

          {/* Question Type Filter */}
          <div>
            <label className="block text-[10px] font-mono uppercase tracking-wider text-[#6E6E67] mb-1 font-semibold">
              Question Type
            </label>
            <select
              value={selectedType}
              onChange={(e) => setSelectedType(e.target.value)}
              className="w-full px-3 py-2 bg-[#FAF9F6] border border-[#E7E7E3] rounded-xl text-xs text-[#141413] focus:border-[#141413] focus:outline-none"
            >
              <option value="ALL">All Types (MCQ, MSQ, NAT)</option>
              <option value="MCQ">MCQ Only</option>
              <option value="MSQ">MSQ Only</option>
              <option value="NAT">NAT Only</option>
            </select>
          </div>
        </div>
      </div>

      {/* Error alert */}
      {errorMsg && (
        <div className="p-4 rounded-2xl bg-rose-50 border border-rose-200 text-rose-700 text-xs flex items-center gap-2.5">
          <AlertCircle className="w-4 h-4 shrink-0 text-rose-600" />
          <span>{errorMsg}</span>
        </div>
      )}

      {/* 2. Loading State */}
      {loading && (
        <div className="py-16 text-center space-y-3">
          <div className="w-8 h-8 border-3 border-[#141413] border-t-transparent rounded-full animate-spin mx-auto" />
          <span className="font-mono text-xs text-[#8C8C85] uppercase tracking-wider block">
            Loading bookmarked questions...
          </span>
        </div>
      )}

      {/* 3. Empty State */}
      {!loading && !errorMsg && bookmarks.length === 0 && (
        <div className="bg-white border border-[#E7E7E3] rounded-3xl p-12 text-center space-y-4 max-w-lg mx-auto shadow-sm">
          <div className="w-14 h-14 rounded-full bg-[#FAF9F6] border border-[#E7E7E3] flex items-center justify-center mx-auto text-[#8C8C85]">
            <BookmarkX className="w-7 h-7 text-[#C5C5BE]" />
          </div>
          <div className="space-y-1">
            <h3 className="font-['Space_Grotesk'] text-xl font-bold text-[#141413]">
              No Bookmarked Questions Found
            </h3>
            <p className="text-xs sm:text-sm text-[#6E6E67] max-w-sm mx-auto leading-relaxed">
              {selectedSubject !== 'ALL' || selectedDifficulty !== 'ALL' || selectedType !== 'ALL'
                ? 'No bookmarks match the active filter criteria. Try resetting the filters.'
                : 'Bookmark challenging questions during mock test reviews or practice drills to save them here for quick revision.'}
            </p>
          </div>

          <div className="pt-2 flex flex-wrap items-center justify-center gap-3">
            {selectedSubject !== 'ALL' || selectedDifficulty !== 'ALL' || selectedType !== 'ALL' ? (
              <button
                type="button"
                onClick={() => {
                  setSelectedSubject('ALL')
                  setSelectedTopic('ALL')
                  setSelectedDifficulty('ALL')
                  setSelectedType('ALL')
                }}
                className="px-4 py-2 rounded-full bg-[#141413] text-white text-xs font-semibold cursor-pointer"
              >
                Reset Filters
              </button>
            ) : (
              <>
                <Link
                  to="/practice"
                  className="px-5 py-2.5 rounded-full bg-[#141413] hover:bg-[#FF4F17] text-white text-xs font-bold transition-all cursor-pointer shadow-sm"
                >
                  Go to Practice System
                </Link>
                <Link
                  to="/mock-tests"
                  className="px-5 py-2.5 rounded-full bg-[#FAF9F6] hover:bg-[#EAEAE5] text-[#141413] text-xs font-semibold border border-[#E7E7E3] transition-all cursor-pointer"
                >
                  Browse Mock Tests
                </Link>
              </>
            )}
          </div>
        </div>
      )}

      {/* 4. Bookmarks List */}
      {!loading && bookmarks.length > 0 && (
        <div className="space-y-4">
          <div className="flex items-center justify-between text-xs font-mono text-[#6E6E67] px-2">
            <span>
              SHOWING {bookmarks.length} BOOKMARKED QUESTION{bookmarks.length > 1 ? 'S' : ''}
            </span>
            <span>PERSISTED IN REPOSITORY</span>
          </div>

          <div className="space-y-4">
            {bookmarks.map((bm, index) => {
              const isSolutionOpen = !!expandedSolutions[bm.id]

              return (
                <div
                  key={bm.id}
                  className="bg-white border border-[#E7E7E3] hover:border-[#141413] rounded-3xl p-6 sm:p-8 transition-all space-y-4 shadow-sm"
                >
                  {/* Top Meta Header */}
                  <div className="flex flex-wrap items-center justify-between gap-3 pb-3 border-b border-[#F0EFEB]">
                    <div className="flex flex-wrap items-center gap-2">
                      <span className="font-mono text-xs font-bold text-[#FF4F17]">
                        #{index + 1}
                      </span>
                      <span className="px-2.5 py-0.5 rounded-full text-[10px] font-mono font-bold bg-[#141413] text-white">
                        {bm.question_type}
                      </span>
                      <span className="font-mono text-xs font-semibold px-2.5 py-0.5 rounded-full bg-[#FAF9F6] border border-[#E5E4DE] text-[#141413]">
                        {bm.subject_name}
                      </span>
                      {bm.topic_name && (
                        <span className="text-xs text-[#7A7A73]">/ {bm.topic_name}</span>
                      )}
                    </div>

                    <div className="flex items-center gap-3">
                      <span className="text-xs font-mono font-semibold px-2 py-0.5 rounded bg-[#FAF9F6] text-[#6E6E67]">
                        {bm.difficulty}
                      </span>
                      <span className="text-xs font-mono text-[#8C8C85]">
                        +{bm.marks} {parseFloat(bm.negative_marking) > 0 && `/-${bm.negative_marking}`}
                      </span>

                      <button
                        type="button"
                        onClick={() => handleRemoveBookmark(bm.id)}
                        className="p-1.5 rounded-lg text-[#8C8C85] hover:text-rose-600 hover:bg-rose-50 transition-colors cursor-pointer"
                        title="Remove bookmark"
                      >
                        <Trash2 className="w-4 h-4" />
                      </button>
                    </div>
                  </div>

                  {/* Stimulus / Reading Comprehension Passage / DILR Caselet */}
                  {bm.set_content && (
                    <div className="p-4 sm:p-5 bg-[#FAF9F6] border border-[#E5E4DE] rounded-2xl max-h-[300px] overflow-y-auto">
                      <div className="flex items-center justify-between mb-2 pb-1.5 border-b border-[#EAEAE5]">
                        <span className="font-mono text-xs font-bold uppercase tracking-wider text-[#FF4F17]">
                          {bm.set_title || (bm.set_type === 'RC' ? 'Reading Comprehension Passage' : 'DILR Caselet')}
                        </span>
                        {bm.set_order && (
                          <span className="text-[11px] font-mono text-[#7A7A73]">
                            Question {bm.set_order} of set
                          </span>
                        )}
                      </div>
                      <FormattedQuestionText
                        text={bm.set_content}
                        className="font-['Plus_Jakarta_Sans'] text-xs sm:text-sm text-[#2E2E2A] leading-relaxed whitespace-pre-wrap select-text"
                      />
                    </div>
                  )}

                  {/* Question Text */}
                  <div className="text-sm sm:text-base text-[#141413] leading-relaxed whitespace-pre-line font-serif font-normal">
                    <FormattedQuestionText text={bm.question_text} />
                  </div>

                  {/* Options (for MCQ / MSQ) */}
                  {Array.isArray(bm.options) && bm.options.length > 0 && (
                    <div className="grid grid-cols-1 sm:grid-cols-2 gap-2 pt-1 text-xs">
                      {bm.options.map((opt, oIdx) => {
                        const optKey = typeof opt === 'object' ? opt.key || opt.id : String.fromCharCode(65 + oIdx)
                        const optText = typeof opt === 'object' ? opt.text || opt.value : String(opt)
                        return (
                          <div
                            key={optKey}
                            className="p-2.5 rounded-xl bg-[#FAF9F6] border border-[#ECECE6] text-[#141413] flex items-center gap-2.5"
                          >
                            <span className="w-5 h-5 rounded flex items-center justify-center font-mono text-[10px] font-bold bg-[#EAEAE5] text-[#141413]">
                              {optKey}
                            </span>
                            <span className="flex-1"><FormattedMathText text={optText} /></span>
                          </div>
                        )
                      })}
                    </div>
                  )}

                  {/* Expanded Solution Drawer */}
                  {isSolutionOpen && (
                    <div className="p-5 rounded-2xl bg-[#FAF9F6] border border-[#E7E7E3] space-y-3 pt-4">
                      <div className="flex items-center justify-between text-xs">
                        <div className="flex items-center gap-2">
                          <CheckCircle2 className="w-4 h-4 text-emerald-600" />
                          <span className="font-mono text-[11px] font-bold text-emerald-800 uppercase tracking-wider">
                            Verified Answer:
                          </span>
                          <strong className="text-emerald-950 font-mono text-sm">
                            {Array.isArray(bm.correct_answer)
                              ? bm.correct_answer.join(', ')
                              : String(bm.correct_answer)}
                          </strong>
                        </div>
                      </div>

                      {bm.explanation && (
                        <div className="space-y-1 pt-2 border-t border-[#ECECE6]">
                          <div className="font-mono text-[10px] uppercase font-bold text-[#FF4F17] flex items-center gap-1">
                            <BookOpen className="w-3.5 h-3.5" />
                            <span>Step-by-Step Explanation</span>
                          </div>
                          <div className="text-xs sm:text-sm text-[#3A3A35] leading-relaxed whitespace-pre-line bg-white p-4 rounded-xl border border-[#E7E7E3]">
                            {bm.explanation}
                          </div>
                        </div>
                      )}
                    </div>
                  )}

                  {/* Footer Toolbar */}
                  <div className="pt-3 border-t border-[#F0EFEB] flex flex-wrap items-center justify-between gap-3 text-xs font-mono">
                    <span className="text-[#8C8C85]">
                      Saved on {new Date(bm.created_at).toLocaleDateString()}
                    </span>

                    <button
                      type="button"
                      onClick={() => toggleSolution(bm.id)}
                      className="inline-flex items-center gap-1.5 font-bold text-[#141413] hover:text-[#FF4F17] transition-colors cursor-pointer"
                    >
                      <span>{isSolutionOpen ? 'Hide Solution' : 'View Verified Solution'}</span>
                      {isSolutionOpen ? (
                        <ChevronUp className="w-3.5 h-3.5" />
                      ) : (
                        <ChevronDown className="w-3.5 h-3.5" />
                      )}
                    </button>
                  </div>
                </div>
              )
            })}
          </div>
        </div>
      )}
    </div>
  )
}
