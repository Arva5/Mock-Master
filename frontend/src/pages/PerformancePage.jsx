import { useState, useEffect } from 'react'
import { Link, useNavigate } from 'react-router-dom'
import { ArrowUpRight, History, Award, Target, Calendar, ArrowRight, BarChart2 } from 'lucide-react'
import { useExam } from '../context/ExamContext'
import { fetchAttemptHistory } from '../services/api'

export function PerformancePage() {
  const navigate = useNavigate()
  const { currentExam } = useExam()

  const [historyList, setHistoryList] = useState([])
  const [isLoading, setIsLoading] = useState(true)

  useEffect(() => {
    setIsLoading(true)
    fetchAttemptHistory(currentExam?.code || 'GATE-CSE')
      .then((data) => {
        setHistoryList(data || [])
      })
      .catch((err) => {
        console.error('Failed to load performance analytics:', err)
      })
      .finally(() => {
        setIsLoading(false)
      })
  }, [currentExam])

  // Aggregate stats from real attempts
  const stats = (() => {
    if (historyList.length === 0) {
      return {
        attemptsCount: 0,
        avgScore: '0.00',
        avgAccuracy: '0.00',
      }
    }
    const totalScore = historyList.reduce((acc, a) => acc + parseFloat(a.marks_obtained || 0), 0)
    const totalAcc = historyList.reduce((acc, a) => acc + parseFloat(a.accuracy_percentage || 0), 0)
    return {
      attemptsCount: historyList.length,
      avgScore: (totalScore / historyList.length).toFixed(2),
      avgAccuracy: (totalAcc / historyList.length).toFixed(2),
    }
  })()

  return (
    <div className="space-y-8 sm:space-y-12 font-['Plus_Jakarta_Sans']">
      {/* Header */}
      <div className="bg-white border border-[#E7E7E3] rounded-[2rem] p-6 sm:p-12 relative overflow-hidden">
        <div className="flex flex-col sm:flex-row sm:items-end justify-between gap-6 relative z-10">
          <div>
            <span className="font-mono text-xs text-[#FF4F17] tracking-widest uppercase font-semibold">
              METRICS &amp; SCORE TRAJECTORY // {currentExam?.code || 'GATE-CSE'}
            </span>
            <h1 className="font-['Space_Grotesk'] text-4xl sm:text-6xl font-bold tracking-tight text-[#141413] mt-2">
              Performance Analytics
            </h1>
            <p className="text-sm sm:text-base text-[#6E6E67] mt-2 max-w-xl">
              Granular breakdown of examination accuracy, scores, and completed mock attempts derived from actual recorded tests.
            </p>
          </div>

          <Link
            to="/mock-tests/history"
            className="inline-flex items-center gap-2 px-5 py-2.5 rounded-full border border-[#D5D5CE] hover:border-[#141413] text-[#141413] bg-white text-xs font-bold transition-all shadow-xs shrink-0"
          >
            <History className="w-4 h-4 text-[#FF4F17]" />
            <span>View Attempt History</span>
          </Link>
        </div>
      </div>

      {/* KPI Cards */}
      <div className="grid grid-cols-1 sm:grid-cols-3 gap-5">
        <div className="bg-white border border-[#E7E7E3] rounded-3xl p-6 sm:p-8">
          <div className="text-[11px] font-mono text-[#8C8C85] uppercase tracking-wider">
            Completed Examinations
          </div>
          <div className="font-['Space_Grotesk'] text-4xl font-bold text-[#141413] mt-3">
            {stats.attemptsCount} <span className="text-base font-normal text-[#8C8C85]">Tests</span>
          </div>
          <p className="text-xs text-[#FF4F17] font-semibold mt-2">
            {stats.attemptsCount > 0 ? 'Recorded in database' : 'No completed tests yet'}
          </p>
        </div>

        <div className="bg-white border border-[#E7E7E3] rounded-3xl p-6 sm:p-8">
          <div className="text-[11px] font-mono text-[#8C8C85] uppercase tracking-wider">
            Average Score
          </div>
          <div className="font-['Space_Grotesk'] text-4xl font-bold text-[#141413] mt-3">
            {stats.avgScore} <span className="text-base font-normal text-[#8C8C85]">Marks</span>
          </div>
          <p className="text-xs text-[#6E6E67] mt-2">
            Across {stats.attemptsCount} completed attempts
          </p>
        </div>

        <div className="bg-white border border-[#E7E7E3] rounded-3xl p-6 sm:p-8">
          <div className="text-[11px] font-mono text-[#8C8C85] uppercase tracking-wider">
            Overall Accuracy
          </div>
          <div className="font-['Space_Grotesk'] text-4xl font-bold text-emerald-700 mt-3">
            {stats.avgAccuracy}%
          </div>
          <p className="text-xs text-emerald-700 font-semibold mt-2">
            Average correct-to-attempted ratio
          </p>
        </div>
      </div>

      {/* Recent Attempts History Table */}
      <div className="bg-white border border-[#E7E7E3] rounded-3xl p-6 sm:p-8 space-y-6">
        <div className="pb-4 border-b border-[#EAEAE5] flex items-center justify-between">
          <div>
            <h2 className="font-['Space_Grotesk'] text-xl font-bold text-[#141413]">
              Recent Examination Attempts
            </h2>
            <p className="text-xs text-[#7A7A73] mt-0.5">
              Select an attempt to inspect detailed step-by-step solutions
            </p>
          </div>
          <Link
            to="/mock-tests/history"
            className="text-xs font-mono font-bold text-[#141413] hover:text-[#FF4F17] flex items-center gap-1"
          >
            <span>View All</span>
            <ArrowRight className="w-3.5 h-3.5" />
          </Link>
        </div>

        {historyList.length > 0 ? (
          <div className="divide-y divide-[#F2F2ED]">
            {historyList.slice(0, 5).map((att) => (
              <div
                key={att.id}
                className="py-4 flex flex-col sm:flex-row sm:items-center justify-between gap-4 hover:bg-[#FAF9F6] px-2 rounded-2xl transition-colors"
              >
                <div>
                  <div className="flex items-center gap-2">
                    <span className="font-mono text-xs font-bold text-[#FF4F17]">{att.test_id}</span>
                    <span className="text-xs font-mono text-[#8C8C85]">Attempt #{att.id}</span>
                  </div>
                  <h4 className="font-semibold text-sm text-[#141413] mt-0.5">
                    {att.test_title || 'Mock Examination'}
                  </h4>
                  <span className="text-[11px] font-mono text-[#8C8C85]">
                    {att.completed_at ? new Date(att.completed_at).toLocaleDateString() : 'Recent'}
                  </span>
                </div>

                <div className="flex items-center gap-6">
                  <div className="text-right font-mono">
                    <span className="text-sm font-bold text-[#141413] block">
                      {att.marks_obtained} / {att.total_marks_available}
                    </span>
                    <span className="text-[11px] text-emerald-700 font-bold">
                      {att.accuracy_percentage}% Accuracy
                    </span>
                  </div>

                  <Link
                    to={`/mock-tests/results/${att.id}`}
                    className="px-4 py-2 rounded-full bg-[#141413] hover:bg-[#FF4F17] text-white text-xs font-bold transition-all shadow-2xs"
                  >
                    Scorecard
                  </Link>
                </div>
              </div>
            ))}
          </div>
        ) : (
          <div className="py-8 text-center text-xs text-[#8C8C85] space-y-3">
            <p>No attempts recorded yet.</p>
            <button
              type="button"
              onClick={() => navigate('/mock-tests')}
              className="px-4 py-2 rounded-full bg-[#141413] hover:bg-[#FF4F17] text-white text-xs font-bold cursor-pointer"
            >
              Take a Mock Test
            </button>
          </div>
        )}
      </div>
    </div>
  )
}
