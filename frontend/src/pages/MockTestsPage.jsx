import { useState, useMemo, useEffect } from 'react'
import { useNavigate } from 'react-router-dom'
import {
  Clock,
  HelpCircle,
  Award,
  ArrowUpRight,
  Sliders,
  CheckCircle2,
  FileText,
  Sparkles,
  History,
} from 'lucide-react'
import { useExam } from '../context/ExamContext'
import { fetchMockTests, fetchExamSubjects } from '../services/api'
import { TestCard } from '../components/mockTests/TestCard'
import { TestFilters } from '../components/mockTests/TestFilters'
import { TestDetailsModal } from '../components/mockTests/TestDetailsModal'
import { CustomMockConfigurator } from '../components/mockTests/CustomMockConfigurator'

export function MockTestsPage() {
  const navigate = useNavigate()
  const { currentExam } = useExam()
  const initialTests = currentExam.mockTests || []
  const [subjectsList, setSubjectsList] = useState(currentExam.subjects || [])

  // Dynamic test list state allowing candidates to add newly generated custom tests
  const [testsList, setTestsList] = useState(initialTests)

  // Synchronize mock tests list with live backend test specifications
  useEffect(() => {
    setTestsList(initialTests)
  }, [initialTests])

  useEffect(() => {
    let isMounted = true
    const examCode = currentExam?.code || 'GATE-CSE'

    fetchExamSubjects(examCode)
      .then((data) => {
        if (!isMounted) return
        const list = Array.isArray(data) ? data : data.results || []
        if (list.length > 0) setSubjectsList(list)
      })
      .catch(() => {})

    fetchMockTests(examCode)
      .then((backendTests) => {
        if (!isMounted || !Array.isArray(backendTests) || backendTests.length === 0) return

        setTestsList((prevList) => {
          const backendMap = new Map(backendTests.map((bt) => [bt.test_id, bt]))

          const formattedBackend = backendTests.map((bt) => {
            const existing =
              prevList.find((p) => (p.id || p.test_id) === bt.test_id) ||
              (initialTests || []).find((t) => (t.id || t.test_id) === bt.test_id)
            const actualQuestions =
              bt.total_questions ?? bt.questions ?? (bt.test_type === 'Full-Length' ? (examCode === 'CAT' ? 66 : 65) : 30)

            return {
              id: bt.test_id,
              test_id: bt.test_id,
              title: bt.title,
              type: bt.test_type || 'Full-Length',
              questions: actualQuestions,
              total_questions: actualQuestions,
              durationMins: bt.duration_mins || (examCode === 'CAT' ? 120 : 180),
              totalMarks: Number(bt.total_marks) || (examCode === 'CAT' ? 198 : 100),
              difficulty: bt.difficulty || 'Moderate to Hard',
              attemptsCount: existing?.attemptsCount || 0,
              isAttempted: existing?.isAttempted || false,
              score: existing?.score || null,
              overview: bt.overview || '',
              markingScheme: bt.marking_scheme || '',
              instructions: bt.instructions || [],
              ...existing,
              id: bt.test_id,
              test_id: bt.test_id,
              total_questions: actualQuestions,
              questions: actualQuestions,
              totalMarks: Number(bt.total_marks) || (examCode === 'CAT' ? 198 : 100),
              durationMins: bt.duration_mins || (examCode === 'CAT' ? 120 : 180),
            }
          })

          const customTests = prevList.filter((p) => p.type === 'Custom' && !backendMap.has(p.id || p.test_id))
          return [...customTests, ...formattedBackend]
        })
      })
      .catch((err) => {
        console.warn('Could not load live mock tests from server, using catalog defaults:', err)
      })

    return () => {
      isMounted = false
    }
  }, [currentExam?.code])

  const [activeFilter, setActiveFilter] = useState('all') // 'all' | 'Full-Length' | 'Custom' | 'Not Attempted' | 'Attempted'
  const [searchQuery, setSearchQuery] = useState('')
  const [selectedTestForDetails, setSelectedTestForDetails] = useState(null)
  const [showConfigurator, setShowConfigurator] = useState(false)

  // Calculate counts for filters
  const testCounts = useMemo(() => {
    return {
      all: testsList.length,
      fullLength: testsList.filter((t) => t.type === 'Full-Length').length,
      custom: testsList.filter((t) => t.type === 'Custom').length,
      notAttempted: testsList.filter((t) => !t.isAttempted).length,
      attempted: testsList.filter((t) => t.isAttempted).length,
    }
  }, [testsList])

  // Filtered tests based on active filter and search query
  const filteredTests = useMemo(() => {
    return testsList.filter((test) => {
      // 1. Category / Status filter
      if (activeFilter === 'Full-Length' && test.type !== 'Full-Length') return false
      if (activeFilter === 'Custom' && test.type !== 'Custom') return false
      if (activeFilter === 'Not Attempted' && test.isAttempted) return false
      if (activeFilter === 'Attempted' && !test.isAttempted) return false

      // 2. Search Query filter
      if (searchQuery.trim()) {
        const query = searchQuery.toLowerCase()
        const matchTitle = test.title.toLowerCase().includes(query)
        const matchId = test.id.toLowerCase().includes(query)
        const matchDifficulty = test.difficulty.toLowerCase().includes(query)
        return matchTitle || matchId || matchDifficulty
      }

      return true
    })
  }, [testsList, activeFilter, searchQuery])

  // Callback when candidate builds a custom mock test
  const handleCustomMockCreated = (newTest) => {
    setTestsList([newTest, ...testsList])
    setShowConfigurator(false)
    setActiveFilter('Custom')
    // Open test details modal immediately for candidate review
    setSelectedTestForDetails(newTest)
  }

  // Handle Start Test Action: Launch Live Examination Engine
  const handleStartTest = (test) => {
    navigate('/mock-tests/live', { state: { test } })
  }

  return (
    <div className="space-y-10 sm:space-y-14">
      {/* 1. Header Banner */}
      <div className="bg-white border border-[#E7E7E3] rounded-[2rem] p-6 sm:p-12 relative overflow-hidden">
        {/* Subtle decorative geometric background elements */}
        <div className="absolute top-0 right-0 w-80 h-80 rounded-full border border-[#F2F2ED] -mr-20 -mt-20 pointer-events-none" />

        <div className="relative z-10 flex flex-col md:flex-row md:items-end justify-between gap-6">
          <div>
            <span className="font-mono text-xs text-[#FF4F17] tracking-widest uppercase font-semibold">
              EXAMINATION CATALOG // {currentExam.code}
            </span>
            <h1 className="font-['Space_Grotesk'] text-4xl sm:text-6xl font-bold tracking-tight text-[#141413] mt-2">
              Mock Tests
            </h1>
            <p className="text-sm sm:text-base text-[#6E6E67] mt-2 max-w-xl">
              Strictly focused on Full-Length and Custom mock examinations. Standardized against official competitive scoring and duration benchmarks.
            </p>
          </div>

          <div className="flex flex-wrap items-center gap-3">
            <button
              type="button"
              onClick={() => navigate('/mock-tests/history')}
              className="inline-flex items-center gap-2 px-5 py-3 rounded-full text-xs font-bold border border-[#D5D5CE] hover:border-[#141413] text-[#141413] bg-white transition-all cursor-pointer shrink-0 shadow-xs"
            >
              <History className="w-4 h-4 text-[#FF4F17]" />
              <span>Attempt History</span>
            </button>

            <button
              type="button"
              onClick={() => setShowConfigurator(!showConfigurator)}
              className={`inline-flex items-center gap-2 px-6 py-3 rounded-full text-xs font-bold transition-all cursor-pointer shrink-0 shadow-sm ${
                showConfigurator
                  ? 'bg-[#FF4F17] text-white'
                  : 'bg-[#141413] hover:bg-[#FF4F17] text-white'
              }`}
            >
              <Sliders className="w-4 h-4" />
              <span>{showConfigurator ? 'Close Configurator' : 'Configure Custom Mock'}</span>
            </button>
          </div>
        </div>
      </div>

      {/* 2. Two Mock Test Categories Showcase */}
      <section className="space-y-4">
        <div className="flex items-center justify-between">
          <span className="text-xs font-mono font-bold uppercase tracking-wider text-[#8C8C85]">
            Available Modalities //
          </span>
          <span className="text-xs text-[#7A7A73]">
            2 Standard Test Modes
          </span>
        </div>

        <div className="grid grid-cols-1 md:grid-cols-2 gap-5 sm:gap-6">
          {/* Category A: Full-Length Mock Tests */}
          <div
            onClick={() => {
              setActiveFilter('Full-Length')
              setShowConfigurator(false)
            }}
            className="group bg-white border border-[#E7E7E3] hover:border-[#141413] rounded-[2rem] p-6 sm:p-8 transition-all cursor-pointer flex flex-col justify-between"
          >
            <div>
              <div className="flex items-center justify-between pb-5 border-b border-[#F0EFEB]">
                <span className="font-['Space_Grotesk'] text-3xl sm:text-4xl font-bold text-[#E5E4DE] group-hover:text-[#141413] transition-colors">
                  01
                </span>
                <span className="text-[11px] font-mono uppercase tracking-wider px-2.5 py-1 rounded-full border border-[#E5E4DE] text-[#6E6E67] bg-[#FAF9F6]">
                  Official Pattern
                </span>
              </div>

              <div className="mt-5">
                <h3 className="font-['Space_Grotesk'] text-xl font-bold text-[#141413] group-hover:text-[#FF4F17] transition-colors">
                  Full-Length Mock Tests
                </h3>
                <p className="text-xs text-[#6E6E67] mt-2 leading-relaxed">
                  Complete {currentExam.code} examination simulating official 3-hour exam conditions. 65 questions (10 General Aptitude + 55 Computer Science) totaling 100 marks with negative marking evaluation.
                </p>
              </div>
            </div>

            <div className="mt-6 pt-4 border-t border-[#F0EFEB] flex items-center justify-between text-xs font-mono">
              <span className="text-[#8C8C85]">65 Qs • 180 Mins • 100 Marks</span>
              <span className="font-bold text-[#141413] group-hover:text-[#FF4F17] transition-colors">
                View Full Mocks →
              </span>
            </div>
          </div>

          {/* Category B: Custom Mock Tests */}
          <div
            onClick={() => {
              setShowConfigurator(true)
            }}
            className="group bg-white border border-[#E7E7E3] hover:border-[#141413] rounded-[2rem] p-6 sm:p-8 transition-all cursor-pointer flex flex-col justify-between"
          >
            <div>
              <div className="flex items-center justify-between pb-5 border-b border-[#F0EFEB]">
                <span className="font-['Space_Grotesk'] text-3xl sm:text-4xl font-bold text-[#E5E4DE] group-hover:text-[#141413] transition-colors">
                  02
                </span>
                <span className="text-[11px] font-mono uppercase tracking-wider px-2.5 py-1 rounded-full border border-[#E5E4DE] text-[#6E6E67] bg-[#FAF9F6]">
                  Candidate Defined
                </span>
              </div>

              <div className="mt-5">
                <h3 className="font-['Space_Grotesk'] text-xl font-bold text-[#141413] group-hover:text-[#FF4F17] transition-colors">
                  Custom Mock Tests
                </h3>
                <p className="text-xs text-[#6E6E67] mt-2 leading-relaxed">
                  Configure your own test paper. Select specific question counts (15–65), custom duration (30–180 mins), question distribution across all 10 subjects, and targeted difficulty levels.
                </p>
              </div>
            </div>

            <div className="mt-6 pt-4 border-t border-[#F0EFEB] flex items-center justify-between text-xs font-mono">
              <span className="text-[#8C8C85]">Custom Questions • Flexible Timer</span>
              <span className="font-bold text-[#141413] group-hover:text-[#FF4F17] transition-colors">
                Open Configurator →
              </span>
            </div>
          </div>
        </div>
      </section>

      {/* 3. Custom Mock Configurator Panel */}
      {showConfigurator && (
        <CustomMockConfigurator
          subjects={subjectsList}
          examCode={currentExam?.code}
          onCustomMockCreated={handleCustomMockCreated}
        />
      )}

      {/* 4. Test Listings Section with Filters */}
      <section className="space-y-6">
        <div className="flex flex-col sm:flex-row sm:items-end justify-between pb-4 border-b border-[#EAEAE5] gap-3">
          <div>
            <span className="font-mono text-xs text-[#FF4F17] tracking-widest uppercase font-semibold">
              EVALUATION PAPERS //
            </span>
            <h2 className="font-['Space_Grotesk'] text-2xl font-bold tracking-tight text-[#141413] mt-0.5">
              Available Test Listings
            </h2>
          </div>
          <span className="text-xs font-mono text-[#8C8C85]">
            Showing {filteredTests.length} of {testsList.length} Tests
          </span>
        </div>

        {/* Filters Bar */}
        <TestFilters
          activeFilter={activeFilter}
          setActiveFilter={setActiveFilter}
          searchQuery={searchQuery}
          setSearchQuery={setSearchQuery}
          testCounts={testCounts}
        />

        {/* Listings Grid */}
        {filteredTests.length > 0 ? (
          <div className="grid grid-cols-1 md:grid-cols-2 gap-5 sm:gap-6">
            {filteredTests.map((test) => (
              <TestCard
                key={test.id}
                test={test}
                onSelectTest={(t) => setSelectedTestForDetails(t)}
                onStartTest={handleStartTest}
              />
            ))}
          </div>
        ) : (
          <div className="bg-white border border-[#E7E7E3] rounded-3xl p-12 text-center space-y-3">
            <div className="w-12 h-12 rounded-full bg-[#FAF9F6] border border-[#E5E4DE] text-[#8C8C85] flex items-center justify-center mx-auto font-mono">
              0
            </div>
            <h3 className="font-['Space_Grotesk'] text-lg font-bold text-[#141413]">
              No mock tests match this filter
            </h3>
            <p className="text-xs text-[#7A7A73] max-w-sm mx-auto">
              Try selecting a different filter above or clear your keyword search query.
            </p>
            <button
              type="button"
              onClick={() => {
                setActiveFilter('all')
                setSearchQuery('')
              }}
              className="px-4 py-2 rounded-full bg-[#141413] text-white text-xs font-semibold cursor-pointer"
            >
              Reset Filters
            </button>
          </div>
        )}
      </section>

      {/* 5. Test Details Modal */}
      {selectedTestForDetails && (
        <TestDetailsModal
          test={selectedTestForDetails}
          onClose={() => setSelectedTestForDetails(null)}
          onStartTest={handleStartTest}
        />
      )}
    </div>
  )
}
