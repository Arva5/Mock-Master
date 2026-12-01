import { useState, useEffect } from 'react'
import { useNavigate, useSearchParams, Link } from 'react-router-dom'
import {
  Sparkles,
  Layers,
  Sliders,
  Play,
  CheckCircle2,
  Clock,
  ArrowUpRight,
  AlertCircle,
  HelpCircle,
  Target,
  BarChart3,
  RefreshCw,
  X,
  ArrowRight,
} from 'lucide-react'
import { useExam } from '../context/ExamContext'
import {
  fetchExamSubjects,
  fetchSubjectTopics,
  fetchPracticePreview,
  startPracticeSession,
  fetchPracticeHistory,
  fetchPracticeSessionResult,
} from '../services/api'

export function PracticePage() {
  const navigate = useNavigate()
  const [searchParams] = useSearchParams()
  const { currentExam } = useExam()
  const isCat = String(currentExam?.code || '').toUpperCase().includes('CAT')
  const availableQuestionTypes = isCat
    ? [
        { label: 'All Types', val: 'ALL' },
        { label: 'MCQ Only', val: 'MCQ' },
        { label: 'TITA (Non-MCQ)', val: 'TITA' },
      ]
    : [
        { label: 'All Types', val: 'ALL' },
        { label: 'MCQ Only', val: 'MCQ' },
        { label: 'MSQ Only', val: 'MSQ' },
        { label: 'NAT Only', val: 'NAT' },
      ]

  const [activeTab, setActiveTab] = useState('subject') // 'subject' | 'custom' | 'history'

  // Subjects and Topics state
  const [subjectsList, setSubjectsList] = useState([])
  const [loadingSubjects, setLoadingSubjects] = useState(true)
  const [topicsList, setTopicsList] = useState([])
  const [loadingTopics, setLoadingTopics] = useState(false)

  // Subject Practice Form
  const [selectedSubject, setSelectedSubject] = useState(null)
  const [selectedTopic, setSelectedTopic] = useState('ALL')
  const [subjectDifficulty, setSubjectDifficulty] = useState('Mixed')
  const [subjectType, setSubjectType] = useState('ALL')
  const [subjectCount, setSubjectCount] = useState(10)

  // Custom Practice Form
  const [customSubjects, setCustomSubjects] = useState([])
  const [customDifficulty, setCustomDifficulty] = useState('Mixed')
  const [customType, setCustomType] = useState('ALL')
  const [customCount, setCustomCount] = useState(15)
  const [customTimeLimit, setCustomTimeLimit] = useState(0) // 0 = untimed

  // Live Previews
  const [preview, setPreview] = useState(null)
  const [loadingPreview, setLoadingPreview] = useState(false)

  // Recent History
  const [history, setHistory] = useState([])
  const [loadingHistory, setLoadingHistory] = useState(false)
  const [activeReviewModal, setActiveReviewModal] = useState(null)
  const [loadingReviewModal, setLoadingReviewModal] = useState(false)

  // Error & Submit state
  const [starting, setStarting] = useState(false)
  const [errorMessage, setErrorMessage] = useState(null)

  // Load subjects for current exam
  useEffect(() => {
    let isMounted = true
    setLoadingSubjects(true)
    fetchExamSubjects(currentExam.code)
      .then((data) => {
        if (!isMounted) return
        const list = Array.isArray(data) ? data : data.results || []
        setSubjectsList(list)

        // Check if query param specified a subject
        const paramSub = searchParams.get('subject')
        if (paramSub) {
          const match = list.find(
            (s) =>
              s.name.toLowerCase() === paramSub.toLowerCase() ||
              s.code.toLowerCase() === paramSub.toLowerCase()
          )
          if (match) {
            setSelectedSubject(match)
            return
          }
        }
        if (list.length > 0 && !selectedSubject) {
          setSelectedSubject(list[0])
        }
      })
      .catch((err) => {
        console.error('Failed to load subjects:', err)
        // Fallback to currentExam.subjects
        if (currentExam.subjects && currentExam.subjects.length > 0) {
          setSubjectsList(currentExam.subjects)
          setSelectedSubject(currentExam.subjects[0])
        }
      })
      .finally(() => {
        if (isMounted) setLoadingSubjects(false)
      })

    return () => {
      isMounted = false
    }
  }, [currentExam.code, searchParams])

  // Load topics when selected subject changes
  useEffect(() => {
    if (!selectedSubject?.id) {
      setTopicsList([])
      return
    }
    let isMounted = true
    setLoadingTopics(true)
    fetchSubjectTopics(selectedSubject.id)
      .then((data) => {
        if (!isMounted) return
        const list = Array.isArray(data) ? data : data.results || []
        setTopicsList(list)
      })
      .catch((err) => {
        console.error('Failed to load topics:', err)
        setTopicsList([])
      })
      .finally(() => {
        if (isMounted) setLoadingTopics(false)
      })

    setSelectedTopic('ALL')
    return () => {
      isMounted = false
    }
  }, [selectedSubject?.id])

  // Fetch Live Preview when filters change
  useEffect(() => {
    let isMounted = true
    setLoadingPreview(true)
    setErrorMessage(null)

    const params = {
      exam: currentExam.code,
      count: activeTab === 'subject' ? subjectCount : customCount,
      difficulty: activeTab === 'subject' ? subjectDifficulty : customDifficulty,
      questionType: activeTab === 'subject' ? subjectType : customType,
    }

    if (activeTab === 'subject') {
      if (selectedSubject) {
        params.subjects = selectedSubject.id
        if (selectedTopic && selectedTopic !== 'ALL') {
          params.topics = selectedTopic
        }
      } else {
        setPreview(null)
        setLoadingPreview(false)
        return
      }
    } else if (activeTab === 'custom') {
      if (customSubjects.length > 0) {
        params.subjects = customSubjects
      }
    }

    const timer = setTimeout(() => {
      fetchPracticePreview(params)
        .then((res) => {
          if (isMounted) setPreview(res)
        })
        .catch((err) => {
          console.error('Failed to fetch preview:', err)
          if (isMounted) setPreview(null)
        })
        .finally(() => {
          if (isMounted) setLoadingPreview(false)
        })
    }, 200)

    return () => {
      isMounted = false
      clearTimeout(timer)
    }
  }, [
    activeTab,
    selectedSubject,
    selectedTopic,
    subjectDifficulty,
    subjectType,
    subjectCount,
    customSubjects,
    customDifficulty,
    customType,
    customCount,
    currentExam.code,
  ])

  // Load History
  const loadHistory = () => {
    setLoadingHistory(true)
    fetchPracticeHistory(currentExam.code)
      .then((data) => {
        const list = Array.isArray(data) ? data : data.results || []
        setHistory(list)
      })
      .catch((err) => console.error('Failed to load history:', err))
      .finally(() => setLoadingHistory(false))
  }

  useEffect(() => {
    if (activeTab === 'history') {
      loadHistory()
    }
  }, [activeTab, currentExam.code])

  const handleOpenReview = async (sessionId) => {
    try {
      setLoadingReviewModal(true)
      const res = await fetchPracticeSessionResult(sessionId)
      setActiveReviewModal(res)
    } catch (err) {
      console.error('Failed to load practice result:', err)
      alert('Could not load solutions for this session.')
    } finally {
      setLoadingReviewModal(false)
    }
  }

  // Handle Starting a Session
  const handleStartSession = async () => {
    try {
      setStarting(true)
      setErrorMessage(null)

      let payload = {
        exam: currentExam.code,
      }

      if (activeTab === 'subject') {
        if (!selectedSubject) {
          setErrorMessage('Please select a subject to practice.')
          setStarting(false)
          return
        }
        payload = {
          ...payload,
          sessionType: 'Subject Practice',
          title: `${selectedSubject.name} Practice`,
          subjects: [selectedSubject.id],
          topics: selectedTopic && selectedTopic !== 'ALL' ? [selectedTopic] : null,
          difficulty: subjectDifficulty,
          questionType: subjectType,
          count: subjectCount,
          timeLimitMins: 0,
        }
      } else {
        payload = {
          ...payload,
          sessionType: 'Custom Practice',
          title: customSubjects.length > 0
            ? `Multi-Subject Drill (${customDifficulty})`
            : `Comprehensive Drill (${customDifficulty})`,
          subjects: customSubjects.length > 0 ? customSubjects : null,
          difficulty: customDifficulty,
          questionType: customType,
          count: customCount,
          timeLimitMins: customTimeLimit,
        }
      }

      const res = await startPracticeSession(payload)

      if (!res.questions || res.questions.length === 0) {
        setErrorMessage(res.message || 'No questions available for the selected filters.')
        setStarting(false)
        return
      }

      // Navigate to interactive runner with session data
      navigate('/practice/session', {
        state: {
          sessionData: res,
        },
      })
    } catch (err) {
      console.error('Failed to start practice:', err)
      setErrorMessage(err.message || 'Could not start practice session.')
      setStarting(false)
    }
  }

  const toggleCustomSubject = (subId) => {
    setCustomSubjects((prev) =>
      prev.includes(subId) ? prev.filter((id) => id !== subId) : [...prev, subId]
    )
  }

  const selectAllSubjects = () => {
    if (customSubjects.length === subjectsList.length) {
      setCustomSubjects([])
    } else {
      setCustomSubjects(subjectsList.map((s) => s.id))
    }
  }

  return (
    <div className="space-y-8 sm:space-y-12">
      {/* Header Banner */}
      <div className="bg-white border border-[#E7E7E3] rounded-[2rem] p-6 sm:p-12 relative overflow-hidden shadow-sm">
        <div className="flex flex-col md:flex-row md:items-end justify-between gap-6">
          <div>
            <div className="flex items-center gap-2">
              <span className="font-mono text-xs text-[#FF4F17] tracking-widest uppercase font-semibold">
                PRACTICE SUITE // {currentExam.code}
              </span>
              <span className="inline-flex items-center gap-1 px-2.5 py-0.5 rounded-full text-[10px] font-bold bg-[#FAF9F6] text-[#141413] border border-[#E7E7E3]">
                <Sparkles className="w-3 h-3 text-[#FF4F17]" />
                Immediate Feedback
              </span>
            </div>
            <h1 className="font-['Space_Grotesk'] text-4xl sm:text-6xl font-bold tracking-tight text-[#141413] mt-2">
              Practice System
            </h1>
            <p className="text-sm sm:text-base text-[#6E6E67] mt-2 max-w-2xl leading-relaxed">
              Drill verified GATE CSE questions by subject, topic, or custom criteria with instantaneous answer verification, marking breakdown, and in-depth explanations.
            </p>
          </div>

          <div className="flex items-center gap-2">
            <Link
              to="/mock-tests"
              className="inline-flex items-center gap-2 px-4 py-2.5 rounded-full bg-[#FAF9F6] hover:bg-[#EAEAE5] text-[#141413] text-xs font-semibold border border-[#E7E7E3] transition-all cursor-pointer"
            >
              <span>Mock Tests Catalog</span>
              <ArrowUpRight className="w-3.5 h-3.5" />
            </Link>
          </div>
        </div>

        {/* Tab Navigation */}
        <div className="flex items-center gap-2 mt-8 pt-6 border-t border-[#E7E7E3]">
          <button
            onClick={() => setActiveTab('subject')}
            className={`flex items-center gap-2 px-4 py-2 rounded-full text-xs font-bold transition-all cursor-pointer ${
              activeTab === 'subject'
                ? 'bg-[#141413] text-white shadow-sm'
                : 'text-[#6E6E67] hover:text-[#141413] hover:bg-[#F0EFEB]'
            }`}
          >
            <Layers className="w-3.5 h-3.5" />
            <span>Subject-Wise Practice</span>
          </button>

          <button
            onClick={() => setActiveTab('custom')}
            className={`flex items-center gap-2 px-4 py-2 rounded-full text-xs font-bold transition-all cursor-pointer ${
              activeTab === 'custom'
                ? 'bg-[#141413] text-white shadow-sm'
                : 'text-[#6E6E67] hover:text-[#141413] hover:bg-[#F0EFEB]'
            }`}
          >
            <Sliders className="w-3.5 h-3.5" />
            <span>Custom Practice Test</span>
          </button>

          <button
            onClick={() => setActiveTab('history')}
            className={`flex items-center gap-2 px-4 py-2 rounded-full text-xs font-bold transition-all cursor-pointer ${
              activeTab === 'history'
                ? 'bg-[#141413] text-white shadow-sm'
                : 'text-[#6E6E67] hover:text-[#141413] hover:bg-[#F0EFEB]'
            }`}
          >
            <Clock className="w-3.5 h-3.5" />
            <span>Practice History</span>
          </button>
        </div>
      </div>

      {errorMessage && (
        <div className="p-4 rounded-2xl bg-rose-50 border border-rose-200 text-rose-700 text-xs flex items-center gap-2.5">
          <AlertCircle className="w-4 h-4 shrink-0 text-rose-600" />
          <span>{errorMessage}</span>
        </div>
      )}

      {/* Main Content Area */}
      {activeTab === 'subject' && (
        <div className="grid grid-cols-1 lg:grid-cols-3 gap-8">
          {/* Left 2 Cols: Form Controls */}
          <div className="lg:col-span-2 space-y-6">
            {/* Subject Selector */}
            <div className="bg-white border border-[#E7E7E3] rounded-2xl p-6 space-y-4">
              <label className="block text-xs font-bold text-[#141413] uppercase tracking-wider">
                1. Select Subject
              </label>

              {loadingSubjects ? (
                <div className="text-xs text-[#6E6E67] py-4">Loading syllabus subjects...</div>
              ) : (
                <div className="grid grid-cols-1 sm:grid-cols-2 gap-2.5">
                  {subjectsList.map((sub) => {
                    const isSelected = selectedSubject?.id === sub.id
                    return (
                      <button
                        key={sub.id}
                        type="button"
                        onClick={() => setSelectedSubject(sub)}
                        className={`p-3.5 rounded-xl border text-left transition-all cursor-pointer flex items-center justify-between ${
                          isSelected
                            ? 'bg-[#141413] border-[#141413] text-white shadow-sm'
                            : 'bg-white border-[#E7E7E3] text-[#141413] hover:border-[#141413]'
                        }`}
                      >
                        <span className="text-xs font-semibold leading-snug">{sub.name}</span>
                        {isSelected && <CheckCircle2 className="w-4 h-4 text-[#FF4F17] shrink-0" />}
                      </button>
                    )
                  })}
                </div>
              )}
            </div>

            {/* Topic Filter */}
            <div className="bg-white border border-[#E7E7E3] rounded-2xl p-6 space-y-4">
              <div className="flex items-center justify-between">
                <label className="block text-xs font-bold text-[#141413] uppercase tracking-wider">
                  2. Select Topic Filter (Optional)
                </label>
                <span className="text-[11px] text-[#6E6E67]">
                  {topicsList.length} topic(s) available
                </span>
              </div>

              {loadingTopics ? (
                <div className="text-xs text-[#6E6E67] py-2">Loading subject topics...</div>
              ) : (
                <div className="flex flex-wrap gap-2">
                  <button
                    type="button"
                    onClick={() => setSelectedTopic('ALL')}
                    className={`px-3 py-1.5 rounded-full text-xs font-semibold transition-all cursor-pointer ${
                      selectedTopic === 'ALL'
                        ? 'bg-[#141413] text-white'
                        : 'bg-[#FAF9F6] border border-[#E7E7E3] text-[#6E6E67] hover:text-[#141413]'
                    }`}
                  >
                    All Topics
                  </button>
                  {topicsList.map((top) => (
                    <button
                      key={top.id}
                      type="button"
                      onClick={() => setSelectedTopic(top.id)}
                      className={`px-3 py-1.5 rounded-full text-xs font-semibold transition-all cursor-pointer ${
                        selectedTopic === top.id
                          ? 'bg-[#141413] text-white'
                          : 'bg-[#FAF9F6] border border-[#E7E7E3] text-[#6E6E67] hover:text-[#141413]'
                      }`}
                    >
                      {top.name}
                    </button>
                  ))}
                </div>
              )}
            </div>

            {/* Criteria: Difficulty, Question Type & Count */}
            <div className="bg-white border border-[#E7E7E3] rounded-2xl p-6 space-y-6">
              {/* Difficulty */}
              <div className="space-y-3">
                <label className="block text-xs font-bold text-[#141413] uppercase tracking-wider">
                  3. Difficulty Level
                </label>
                <div className="grid grid-cols-4 gap-2">
                  {['Mixed', 'Easy', 'Medium', 'Hard'].map((diff) => (
                    <button
                      key={diff}
                      type="button"
                      onClick={() => setSubjectDifficulty(diff)}
                      className={`py-2 text-xs font-semibold rounded-xl border text-center transition-all cursor-pointer ${
                        subjectDifficulty.toLowerCase() === diff.toLowerCase()
                          ? 'bg-[#141413] border-[#141413] text-white'
                          : 'bg-white border-[#E7E7E3] text-[#6E6E67] hover:text-[#141413]'
                      }`}
                    >
                      {diff}
                    </button>
                  ))}
                </div>
              </div>

              {/* Question Type */}
              <div className="space-y-3">
                <label className="block text-xs font-bold text-[#141413] uppercase tracking-wider">
                  4. Question Type
                </label>
                <div className={`grid ${isCat ? 'grid-cols-3' : 'grid-cols-4'} gap-2`}>
                  {availableQuestionTypes.map((item) => (
                    <button
                      key={item.val}
                      type="button"
                      onClick={() => setSubjectType(item.val)}
                      className={`py-2 text-xs font-semibold rounded-xl border text-center transition-all cursor-pointer ${
                        subjectType === item.val
                          ? 'bg-[#141413] border-[#141413] text-white'
                          : 'bg-white border-[#E7E7E3] text-[#6E6E67] hover:text-[#141413]'
                      }`}
                    >
                      {item.label}
                    </button>
                  ))}
                </div>
              </div>

              {/* Number of Questions */}
              <div className="space-y-3">
                <label className="block text-xs font-bold text-[#141413] uppercase tracking-wider">
                  5. Number of Questions
                </label>
                <div className="flex items-center gap-2">
                  {[5, 10, 15, 20, 25, 30].map((num) => (
                    <button
                      key={num}
                      type="button"
                      onClick={() => setSubjectCount(num)}
                      className={`flex-1 py-2 text-xs font-mono font-bold rounded-xl border text-center transition-all cursor-pointer ${
                        subjectCount === num
                          ? 'bg-[#141413] border-[#141413] text-white'
                          : 'bg-white border-[#E7E7E3] text-[#6E6E67] hover:text-[#141413]'
                      }`}
                    >
                      {num}
                    </button>
                  ))}
                </div>
              </div>
            </div>
          </div>

          {/* Right Col: Live Preview & Launch Card */}
          <div className="space-y-6">
            <div className="sticky top-28 bg-[#FAF9F6] border border-[#E7E7E3] rounded-2xl p-6 space-y-6">
              <div>
                <span className="font-mono text-[10px] uppercase tracking-wider text-[#FF4F17] font-semibold">
                  LIVE SESSION PREVIEW
                </span>
                <h3 className="font-['Space_Grotesk'] text-xl font-bold text-[#141413] mt-1">
                  {selectedSubject ? `${selectedSubject.name} Drill` : 'Configure Session'}
                </h3>
              </div>

              {loadingPreview ? (
                <div className="py-8 text-center text-xs text-[#6E6E67] flex items-center justify-center gap-2">
                  <RefreshCw className="w-4 h-4 animate-spin text-[#FF4F17]" />
                  <span>Calculating question bank match...</span>
                </div>
              ) : preview ? (
                <div className="space-y-4">
                  <div className="p-4 bg-white border border-[#E7E7E3] rounded-xl space-y-3">
                    <div className="flex items-center justify-between text-xs">
                      <span className="text-[#6E6E67]">Available in Bank:</span>
                      <span className="font-mono font-bold text-[#141413]">
                        {preview.matching_count} questions
                      </span>
                    </div>

                    <div className="flex items-center justify-between text-xs">
                      <span className="text-[#6E6E67]">Session Size:</span>
                      <span className="font-mono font-bold text-[#FF4F17]">
                        {Math.min(preview.matching_count, preview.requested_count)} questions
                      </span>
                    </div>

                    <div className="flex items-center justify-between text-xs">
                      <span className="text-[#6E6E67]">Feedback Mode:</span>
                      <span className="font-semibold text-emerald-600">Immediate</span>
                    </div>

                    {preview.insufficient && preview.matching_count > 0 && (
                      <div className="p-2.5 bg-amber-50 border border-amber-200 rounded-lg text-[11px] text-amber-800 flex items-start gap-2">
                        <AlertCircle className="w-3.5 h-3.5 shrink-0 mt-0.5 text-amber-600" />
                        <span>
                          Requested {preview.requested_count} questions, but only {preview.matching_count} match this filter. The test will run with {preview.matching_count} questions.
                        </span>
                      </div>
                    )}

                    {preview.matching_count === 0 && (
                      <div className="p-2.5 bg-rose-50 border border-rose-200 rounded-lg text-[11px] text-rose-800 flex items-start gap-2">
                        <AlertCircle className="w-3.5 h-3.5 shrink-0 mt-0.5 text-rose-600" />
                        <span>
                          No verified questions match this combination yet. Please select All Topics or adjust filters.
                        </span>
                      </div>
                    )}
                  </div>

                  {/* Distribution breakdown */}
                  {preview.breakdown && (
                    <div className="p-4 bg-white border border-[#E7E7E3] rounded-xl space-y-2.5">
                      <div className="text-[11px] font-bold text-[#141413] uppercase tracking-wider">
                        Available Distribution
                      </div>
                      <div className={`grid ${isCat ? 'grid-cols-2' : 'grid-cols-3'} gap-2 text-center text-xs`}>
                        <div className="p-2 bg-[#FAF9F6] rounded-lg border border-[#ECECE6]">
                          <div className="text-[10px] text-[#6E6E67]">MCQ</div>
                          <div className="font-mono font-bold text-[#141413] mt-0.5">
                            {preview.breakdown.types.MCQ || 0}
                          </div>
                        </div>
                        {isCat ? (
                          <div className="p-2 bg-[#FAF9F6] rounded-lg border border-[#ECECE6]">
                            <div className="text-[10px] text-[#6E6E67]">TITA</div>
                            <div className="font-mono font-bold text-[#141413] mt-0.5">
                              {preview.breakdown.types.TITA || 0}
                            </div>
                          </div>
                        ) : (
                          <>
                            <div className="p-2 bg-[#FAF9F6] rounded-lg border border-[#ECECE6]">
                              <div className="text-[10px] text-[#6E6E67]">MSQ</div>
                              <div className="font-mono font-bold text-[#141413] mt-0.5">
                                {preview.breakdown.types.MSQ || 0}
                              </div>
                            </div>
                            <div className="p-2 bg-[#FAF9F6] rounded-lg border border-[#ECECE6]">
                              <div className="text-[10px] text-[#6E6E67]">NAT</div>
                              <div className="font-mono font-bold text-[#141413] mt-0.5">
                                {preview.breakdown.types.NAT || 0}
                              </div>
                            </div>
                          </>
                        )}
                      </div>
                    </div>
                  )}

                  <button
                    type="button"
                    disabled={starting || preview.matching_count === 0}
                    onClick={handleStartSession}
                    className="w-full py-3.5 px-4 rounded-xl bg-[#141413] hover:bg-[#FF4F17] disabled:opacity-40 disabled:cursor-not-allowed text-white text-xs font-bold transition-all shadow-sm flex items-center justify-center gap-2 cursor-pointer"
                  >
                    {starting ? (
                      <>
                        <RefreshCw className="w-4 h-4 animate-spin" />
                        <span>Preparing Drill...</span>
                      </>
                    ) : (
                      <>
                        <Play className="w-4 h-4" />
                        <span>Start Practice Drill</span>
                      </>
                    )}
                  </button>
                </div>
              ) : null}

              <div className="text-[11px] text-[#6E6E67] leading-relaxed">
                Practice drills are unrecorded from your formal mock test rankings, allowing pressure-free learning and repeated attempts.
              </div>
            </div>
          </div>
        </div>
      )}

      {/* Custom Practice Tab */}
      {activeTab === 'custom' && (
        <div className="grid grid-cols-1 lg:grid-cols-3 gap-8">
          <div className="lg:col-span-2 space-y-6">
            {/* Multi-subject picker */}
            <div className="bg-white border border-[#E7E7E3] rounded-2xl p-6 space-y-4">
              <div className="flex items-center justify-between">
                <label className="block text-xs font-bold text-[#141413] uppercase tracking-wider">
                  1. Pick Subjects (Multi-Select)
                </label>
                <button
                  type="button"
                  onClick={selectAllSubjects}
                  className="text-xs font-semibold text-[#FF4F17] hover:underline cursor-pointer"
                >
                  {customSubjects.length === subjectsList.length ? 'Clear All' : 'Select All Subjects'}
                </button>
              </div>

              <div className="grid grid-cols-1 sm:grid-cols-2 gap-2.5">
                {subjectsList.map((sub) => {
                  const isChecked = customSubjects.includes(sub.id)
                  return (
                    <button
                      key={sub.id}
                      type="button"
                      onClick={() => toggleCustomSubject(sub.id)}
                      className={`p-3 rounded-xl border text-left transition-all cursor-pointer flex items-center justify-between ${
                        isChecked
                          ? 'bg-[#FAF9F6] border-[#141413] text-[#141413] font-semibold'
                          : 'bg-white border-[#E7E7E3] text-[#6E6E67] hover:border-[#141413]'
                      }`}
                    >
                      <span className="text-xs">{sub.name}</span>
                      <div
                        className={`w-4 h-4 rounded border flex items-center justify-center ${
                          isChecked ? 'bg-[#141413] border-[#141413] text-white' : 'border-[#C5C5BE]'
                        }`}
                      >
                        {isChecked && <CheckCircle2 className="w-3.5 h-3.5 text-[#FF4F17]" />}
                      </div>
                    </button>
                  )
                })}
              </div>
              <div className="text-[11px] text-[#6E6E67]">
                {customSubjects.length === 0
                  ? 'All subjects are currently included by default.'
                  : `${customSubjects.length} of ${subjectsList.length} subjects selected.`}
              </div>
            </div>

            {/* Custom Filters: Difficulty, Types, Count, Timer */}
            <div className="bg-white border border-[#E7E7E3] rounded-2xl p-6 space-y-6">
              {/* Difficulty */}
              <div className="space-y-3">
                <label className="block text-xs font-bold text-[#141413] uppercase tracking-wider">
                  2. Difficulty Level
                </label>
                <div className="grid grid-cols-4 gap-2">
                  {['Mixed', 'Easy', 'Medium', 'Hard'].map((diff) => (
                    <button
                      key={diff}
                      type="button"
                      onClick={() => setCustomDifficulty(diff)}
                      className={`py-2 text-xs font-semibold rounded-xl border text-center transition-all cursor-pointer ${
                        customDifficulty.toLowerCase() === diff.toLowerCase()
                          ? 'bg-[#141413] border-[#141413] text-white'
                          : 'bg-white border-[#E7E7E3] text-[#6E6E67] hover:text-[#141413]'
                      }`}
                    >
                      {diff}
                    </button>
                  ))}
                </div>
              </div>

              {/* Question Types */}
              <div className="space-y-3">
                <label className="block text-xs font-bold text-[#141413] uppercase tracking-wider">
                  3. Question Types
                </label>
                <div className={`grid ${isCat ? 'grid-cols-3' : 'grid-cols-4'} gap-2`}>
                  {availableQuestionTypes.map((item) => (
                    <button
                      key={item.val}
                      type="button"
                      onClick={() => setCustomType(item.val)}
                      className={`py-2 text-xs font-semibold rounded-xl border text-center transition-all cursor-pointer ${
                        customType === item.val
                          ? 'bg-[#141413] border-[#141413] text-white'
                          : 'bg-white border-[#E7E7E3] text-[#6E6E67] hover:text-[#141413]'
                      }`}
                    >
                      {item.label}
                    </button>
                  ))}
                </div>
              </div>

              {/* Number of Questions */}
              <div className="space-y-3">
                <label className="block text-xs font-bold text-[#141413] uppercase tracking-wider">
                  4. Number of Questions
                </label>
                <div className="flex items-center gap-2">
                  {[10, 15, 20, 30, 45, 65].map((num) => (
                    <button
                      key={num}
                      type="button"
                      onClick={() => setCustomCount(num)}
                      className={`flex-1 py-2 text-xs font-mono font-bold rounded-xl border text-center transition-all cursor-pointer ${
                        customCount === num
                          ? 'bg-[#141413] border-[#141413] text-white'
                          : 'bg-white border-[#E7E7E3] text-[#6E6E67] hover:text-[#141413]'
                      }`}
                    >
                      {num}
                    </button>
                  ))}
                </div>
              </div>

              {/* Time Limit */}
              <div className="space-y-3">
                <label className="block text-xs font-bold text-[#141413] uppercase tracking-wider">
                  5. Time Limit (Optional)
                </label>
                <div className="grid grid-cols-5 gap-2">
                  {[
                    { label: 'Untimed', val: 0 },
                    { label: '15 Mins', val: 15 },
                    { label: '30 Mins', val: 30 },
                    { label: '45 Mins', val: 45 },
                    { label: '60 Mins', val: 60 },
                  ].map((item) => (
                    <button
                      key={item.val}
                      type="button"
                      onClick={() => setCustomTimeLimit(item.val)}
                      className={`py-2 text-xs font-semibold rounded-xl border text-center transition-all cursor-pointer ${
                        customTimeLimit === item.val
                          ? 'bg-[#141413] border-[#141413] text-white'
                          : 'bg-white border-[#E7E7E3] text-[#6E6E67] hover:text-[#141413]'
                      }`}
                    >
                      {item.label}
                    </button>
                  ))}
                </div>
              </div>
            </div>
          </div>

          {/* Right Col: Custom Preview */}
          <div className="space-y-6">
            <div className="sticky top-28 bg-[#FAF9F6] border border-[#E7E7E3] rounded-2xl p-6 space-y-6">
              <div>
                <span className="font-mono text-[10px] uppercase tracking-wider text-[#FF4F17] font-semibold">
                  CUSTOM TEST PREVIEW
                </span>
                <h3 className="font-['Space_Grotesk'] text-xl font-bold text-[#141413] mt-1">
                  Custom Practice Test
                </h3>
              </div>

              {loadingPreview ? (
                <div className="py-8 text-center text-xs text-[#6E6E67] flex items-center justify-center gap-2">
                  <RefreshCw className="w-4 h-4 animate-spin text-[#FF4F17]" />
                  <span>Calculating question bank match...</span>
                </div>
              ) : preview ? (
                <div className="space-y-4">
                  <div className="p-4 bg-white border border-[#E7E7E3] rounded-xl space-y-3">
                    <div className="flex items-center justify-between text-xs">
                      <span className="text-[#6E6E67]">Subjects Selected:</span>
                      <span className="font-semibold text-[#141413]">
                        {customSubjects.length === 0 ? 'All CSE Subjects' : `${customSubjects.length} Subjects`}
                      </span>
                    </div>

                    <div className="flex items-center justify-between text-xs">
                      <span className="text-[#6E6E67]">Matching in Bank:</span>
                      <span className="font-mono font-bold text-[#141413]">
                        {preview.matching_count} questions
                      </span>
                    </div>

                    <div className="flex items-center justify-between text-xs">
                      <span className="text-[#6E6E67]">Session Question Count:</span>
                      <span className="font-mono font-bold text-[#FF4F17]">
                        {Math.min(preview.matching_count, preview.requested_count)} questions
                      </span>
                    </div>

                    <div className="flex items-center justify-between text-xs">
                      <span className="text-[#6E6E67]">Timer:</span>
                      <span className="font-semibold text-[#141413]">
                        {customTimeLimit === 0 ? 'No limit' : `${customTimeLimit} mins`}
                      </span>
                    </div>

                    {preview.insufficient && preview.matching_count > 0 && (
                      <div className="p-2.5 bg-amber-50 border border-amber-200 rounded-lg text-[11px] text-amber-800 flex items-start gap-2">
                        <AlertCircle className="w-3.5 h-3.5 shrink-0 mt-0.5 text-amber-600" />
                        <span>
                          Bank has {preview.matching_count} questions matching this filter. Test will launch with {preview.matching_count} questions.
                        </span>
                      </div>
                    )}
                  </div>

                  <button
                    type="button"
                    disabled={starting || preview.matching_count === 0}
                    onClick={handleStartSession}
                    className="w-full py-3.5 px-4 rounded-xl bg-[#141413] hover:bg-[#FF4F17] disabled:opacity-40 disabled:cursor-not-allowed text-white text-xs font-bold transition-all shadow-sm flex items-center justify-center gap-2 cursor-pointer"
                  >
                    {starting ? (
                      <>
                        <RefreshCw className="w-4 h-4 animate-spin" />
                        <span>Generating Custom Test...</span>
                      </>
                    ) : (
                      <>
                        <Play className="w-4 h-4" />
                        <span>Launch Custom Practice</span>
                      </>
                    )}
                  </button>
                </div>
              ) : null}
            </div>
          </div>
        </div>
      )}

      {/* History Tab */}
      {activeTab === 'history' && (
        <div className="bg-white border border-[#E7E7E3] rounded-2xl p-6 sm:p-8 space-y-6">
          <div className="flex items-center justify-between">
            <div>
              <h2 className="font-['Space_Grotesk'] text-xl font-bold text-[#141413]">
                Practice History & Scorecards
              </h2>
              <p className="text-xs text-[#6E6E67] mt-1">
                Completed practice drills and un-evaluated exercises.
              </p>
            </div>
            <button
              onClick={loadHistory}
              className="p-2 rounded-lg border border-[#E7E7E3] hover:bg-[#FAF9F6] text-[#6E6E67] hover:text-[#141413] transition-colors cursor-pointer"
              title="Refresh History"
            >
              <RefreshCw className={`w-4 h-4 ${loadingHistory ? 'animate-spin' : ''}`} />
            </button>
          </div>

          {loadingHistory ? (
            <div className="py-12 text-center text-xs text-[#6E6E67]">Loading practice history...</div>
          ) : history.length === 0 ? (
            <div className="py-12 text-center text-xs text-[#6E6E67] border border-dashed border-[#E7E7E3] rounded-xl">
              No practice sessions recorded yet. Start a Subject or Custom drill to build your practice stats!
            </div>
          ) : (
            <div className="divide-y divide-[#E7E7E3]">
              {history.map((item) => (
                <div
                  key={item.id}
                  className="py-4 flex flex-col sm:flex-row sm:items-center justify-between gap-4 hover:bg-[#FAF9F6]/50 px-2 rounded-xl transition-colors"
                >
                  <div className="space-y-1">
                    <div className="flex items-center gap-2">
                      <span className="font-['Space_Grotesk'] font-bold text-sm text-[#141413]">
                        {item.title}
                      </span>
                      <span className="px-2 py-0.5 rounded text-[10px] font-mono uppercase bg-[#FAF9F6] border border-[#E7E7E3] text-[#6E6E67]">
                        {item.session_type}
                      </span>
                      <span className="px-2 py-0.5 rounded text-[10px] font-mono font-semibold bg-emerald-50 text-emerald-700 border border-emerald-200">
                        {item.accuracy_percentage}% Accuracy
                      </span>
                    </div>
                    <div className="text-[11px] text-[#6E6E67] flex items-center gap-3">
                      <span>{new Date(item.created_at).toLocaleString()}</span>
                      <span>•</span>
                      <span>
                        Score: <strong className="text-[#141413]">{item.marks_obtained}</strong> / {item.total_marks_available}
                      </span>
                      <span>•</span>
                      <span>
                        {item.correct_count} Correct, {item.incorrect_count} Incorrect
                      </span>
                    </div>
                  </div>

                  <div className="flex items-center gap-3">
                    <span className="font-mono text-xs text-[#6E6E67]">
                      {item.total_questions} Questions
                    </span>
                    <button
                      type="button"
                      onClick={() => handleOpenReview(item.id)}
                      className="px-3 py-1.5 rounded-full bg-[#141413] hover:bg-[#FF4F17] text-white text-xs font-semibold transition-all cursor-pointer shadow-xs inline-flex items-center gap-1"
                    >
                      <span>Review</span>
                      <ArrowRight className="w-3 h-3" />
                    </button>
                  </div>
                </div>
              ))}
            </div>
          )}
        </div>
      )}

      {/* Practice Solution Review Modal */}
      {activeReviewModal && (
        <div className="fixed inset-0 z-50 bg-[#141413]/60 backdrop-blur-xs flex items-center justify-center p-4 overflow-y-auto">
          <div className="bg-white border border-[#E7E7E3] rounded-3xl max-w-3xl w-full max-h-[90vh] overflow-y-auto p-6 sm:p-8 space-y-6 shadow-2xl relative">
            <div className="flex items-center justify-between pb-4 border-b border-[#E7E7E3]">
              <div>
                <span className="font-mono text-[10px] text-[#FF4F17] uppercase tracking-wider font-semibold">
                  PRACTICE SOLUTION REVIEW
                </span>
                <h2 className="font-['Space_Grotesk'] text-xl sm:text-2xl font-bold text-[#141413]">
                  {activeReviewModal.title}
                </h2>
              </div>
              <button
                type="button"
                onClick={() => setActiveReviewModal(null)}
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
                  {activeReviewModal.summary?.marks_obtained} / {activeReviewModal.summary?.total_marks_available}
                </div>
              </div>
              <div className="p-3 rounded-xl bg-emerald-50 border border-emerald-200">
                <div className="text-[10px] font-mono uppercase text-emerald-700">Accuracy</div>
                <div className="font-mono text-lg font-bold text-emerald-800">
                  {activeReviewModal.summary?.accuracy_percentage}%
                </div>
              </div>
              <div className="p-3 rounded-xl bg-[#FAF9F6] border border-[#ECECE6]">
                <div className="text-[10px] font-mono uppercase text-[#6E6E67]">Correct</div>
                <div className="font-mono text-lg font-bold text-[#141413]">
                  {activeReviewModal.summary?.correct_count} of {activeReviewModal.summary?.total_questions}
                </div>
              </div>
              <div className="p-3 rounded-xl bg-rose-50 border border-rose-200">
                <div className="text-[10px] font-mono uppercase text-rose-700">Incorrect</div>
                <div className="font-mono text-lg font-bold text-rose-800">
                  {activeReviewModal.summary?.incorrect_count}
                </div>
              </div>
            </div>

            {/* Questions List */}
            <div className="space-y-6 divide-y divide-[#E7E7E3]">
              {activeReviewModal.questions?.map((q, idx) => (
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

                  <p className="text-sm text-[#141413] leading-relaxed font-serif whitespace-pre-line">
                    {q.question_text}
                  </p>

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
                onClick={() => setActiveReviewModal(null)}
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

