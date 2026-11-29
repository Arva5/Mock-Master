import { Link } from 'react-router-dom'
import { ArrowUpRight } from 'lucide-react'
import { useExam } from '../../context/ExamContext'

export function EditorialRecentActivity() {
  const { currentExam } = useExam()
  const recentActivity = currentExam.recentActivity || []

  return (
    <section className="bg-white border border-[#E7E7E3] rounded-3xl p-6 sm:p-10 shadow-xs">
      <div className="flex flex-col sm:flex-row sm:items-center justify-between pb-6 border-b border-[#EAEAE5] gap-4">
        <div>
          <span className="font-mono text-xs text-[#FF4F17] tracking-widest uppercase font-semibold">
            AUDIT TRAIL //
          </span>
          <h2 className="font-['Space_Grotesk'] text-2xl font-bold tracking-tight text-[#141413] mt-0.5">
            Recent Mock Test Activity
          </h2>
        </div>
        <Link
          to="/performance"
          className="inline-flex items-center gap-1.5 text-xs font-semibold text-[#141413] hover:text-[#FF4F17] transition-colors"
        >
          <span>View Performance Analytics</span>
          <ArrowUpRight className="w-4 h-4" />
        </Link>
      </div>

      <div className="divide-y divide-[#EFEFEA]">
        {recentActivity.map((activity) => (
          <div
            key={activity.id}
            className="py-4.5 sm:py-5 flex flex-col md:flex-row md:items-center justify-between gap-4 group"
          >
            {/* Title & Type */}
            <div className="space-y-1">
              <div className="flex items-center gap-2">
                <span className="text-[10px] font-mono px-2 py-0.5 rounded-full border border-[#E5E4DE] bg-[#F7F6F2] text-[#61615B] font-semibold">
                  {activity.testType}
                </span>
                <span className="text-xs text-[#8C8C85] font-mono">{activity.date}</span>
              </div>
              <h3 className="font-['Space_Grotesk'] text-base font-bold text-[#141413] group-hover:text-[#FF4F17] transition-colors">
                {activity.testTitle}
              </h3>
            </div>

            {/* Metrics */}
            <div className="flex items-center gap-6 sm:gap-10 text-xs">
              <div>
                <span className="text-[10px] uppercase font-mono tracking-wider text-[#8C8C85] block">
                  Score
                </span>
                <span className="font-['Space_Grotesk'] text-base font-bold text-[#141413]">
                  {activity.score}
                  <span className="text-xs font-normal text-[#8C8C85]"> / {activity.maxScore}</span>
                </span>
              </div>

              <div>
                <span className="text-[10px] uppercase font-mono tracking-wider text-[#8C8C85] block">
                  Accuracy
                </span>
                <span className="font-['Space_Grotesk'] text-base font-bold text-[#141413]">
                  {activity.accuracy}
                </span>
              </div>

              <div className="hidden sm:block">
                <span className="text-[10px] uppercase font-mono tracking-wider text-[#8C8C85] block">
                  Relative Standing
                </span>
                <span className="text-xs font-semibold text-[#141413]">
                  {activity.rank}
                </span>
              </div>

              <button
                type="button"
                onClick={() => alert(`Reviewing question-wise solution audit for "${activity.testTitle}".`)}
                className="px-3.5 py-1.5 rounded-full border border-[#DCDCD5] hover:border-[#141413] text-[#141413] hover:text-white hover:bg-[#141413] text-xs font-semibold transition-all cursor-pointer shrink-0"
              >
                Review
              </button>
            </div>
          </div>
        ))}
      </div>
    </section>
  )
}
