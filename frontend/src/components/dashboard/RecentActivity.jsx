import { useState } from 'react'
import { Link } from 'react-router-dom'
import { ArrowUpRight, X, Award, CheckCircle2, XCircle, Clock } from 'lucide-react'
import { useExam } from '../../context/ExamContext'

export function RecentActivity() {
  const { currentExam } = useExam()
  const recentActivity = currentExam.recentActivity || []

  const [activeResult, setActiveResult] = useState(null)

  return (
    <>
      <section className="bg-white border border-[#E7E7E3] rounded-3xl p-6 sm:p-10 shadow-xs">
        <div className="flex flex-col sm:flex-row sm:items-center justify-between pb-6 border-b border-[#EAEAE5] gap-4">
          <div>
            <span className="font-mono text-xs text-[#FF4F17] tracking-widest uppercase font-semibold">
              EVALUATION LOG //
            </span>
            <h2 className="font-['Space_Grotesk'] text-2xl font-bold tracking-tight text-[#141413] mt-0.5">
              Recent Activity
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
              {/* Title & Type & Date */}
              <div className="space-y-1">
                <div className="flex items-center gap-2">
                  <span className="text-[10px] font-mono px-2 py-0.5 rounded-full border border-[#E5E4DE] bg-[#F7F6F2] text-[#61615B] font-semibold">
                    {activity.testType}
                  </span>
                  <span className="text-xs text-[#8C8C85] font-mono">
                    Completed: {activity.date}
                  </span>
                </div>
                <h3 className="font-['Space_Grotesk'] text-base font-bold text-[#141413] group-hover:text-[#FF4F17] transition-colors">
                  {activity.testTitle}
                </h3>
              </div>

              {/* Metrics & Action */}
              <div className="flex items-center gap-6 sm:gap-10 text-xs">
                <div>
                  <span className="text-[10px] uppercase font-mono tracking-wider text-[#8C8C85] block">
                    Score
                  </span>
                  <span className="font-['Space_Grotesk'] text-base font-bold text-[#141413]">
                    {activity.score}
                    <span className="text-xs font-normal text-[#8C8C85]">
                      {' '}/ {activity.maxScore}
                    </span>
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
                    Standing
                  </span>
                  <span className="text-xs font-semibold text-[#141413]">
                    {activity.rank}
                  </span>
                </div>

                {/* View Results Action Button */}
                <button
                  type="button"
                  onClick={() => setActiveResult(activity)}
                  className="px-4 py-2 rounded-full border border-[#DCDCD5] hover:border-[#FF4F17] hover:bg-[#FF4F17] hover:text-white text-[#141413] text-xs font-bold transition-all cursor-pointer shrink-0"
                >
                  View Results
                </button>
              </div>
            </div>
          ))}
        </div>
      </section>

      {/* View Results Modal */}
      {activeResult && (
        <div className="fixed inset-0 z-50 flex items-center justify-center p-4 bg-black/40 backdrop-blur-xs">
          <div className="bg-white border border-[#E7E7E3] rounded-3xl max-w-lg w-full p-6 sm:p-8 shadow-2xl relative animate-in fade-in zoom-in-95 duration-200">
            {/* Modal Header */}
            <div className="flex items-start justify-between pb-4 border-b border-[#EAEAE5]">
              <div>
                <span className="text-[10px] font-mono uppercase tracking-wider text-[#FF4F17] font-semibold">
                  MOCK EVALUATION RESULT //
                </span>
                <h3 className="font-['Space_Grotesk'] text-lg font-bold text-[#141413] mt-0.5">
                  {activeResult.testTitle}
                </h3>
                <p className="text-xs text-[#8C8C85] font-mono mt-0.5">
                  Attempted on {activeResult.date} • {activeResult.testType}
                </p>
              </div>
              <button
                type="button"
                onClick={() => setActiveResult(null)}
                className="p-1 rounded-full text-[#8C8C85] hover:text-[#141413] hover:bg-[#F2F2ED] transition-colors cursor-pointer"
              >
                <X className="w-5 h-5" />
              </button>
            </div>

            {/* Score Summary Box */}
            <div className="py-6 space-y-4">
              <div className="grid grid-cols-2 gap-4 p-4 rounded-2xl bg-[#FAF9F6] border border-[#EAEAE5] text-center">
                <div>
                  <span className="text-[10px] font-mono uppercase text-[#8C8C85] block">Final Score</span>
                  <div className="font-['Space_Grotesk'] text-3xl font-bold text-[#141413] mt-1">
                    {activeResult.score} <span className="text-xs font-normal text-[#8C8C85]">/ {activeResult.maxScore}</span>
                  </div>
                </div>
                <div>
                  <span className="text-[10px] font-mono uppercase text-[#8C8C85] block">Net Accuracy</span>
                  <div className="font-['Space_Grotesk'] text-3xl font-bold text-[#FF4F17] mt-1">
                    {activeResult.accuracy}
                  </div>
                </div>
              </div>

              {/* Metric Breakdown */}
              <div className="grid grid-cols-3 gap-3 text-xs font-mono">
                <div className="p-3 rounded-xl border border-[#EAEAE5] bg-white">
                  <div className="flex items-center gap-1.5 text-emerald-600 font-semibold mb-1">
                    <CheckCircle2 className="w-3.5 h-3.5" />
                    Correct
                  </div>
                  <div className="font-bold text-base text-[#141413]">46 Qs</div>
                </div>

                <div className="p-3 rounded-xl border border-[#EAEAE5] bg-white">
                  <div className="flex items-center gap-1.5 text-rose-500 font-semibold mb-1">
                    <XCircle className="w-3.5 h-3.5" />
                    Incorrect
                  </div>
                  <div className="font-bold text-base text-[#141413]">10 Qs</div>
                </div>

                <div className="p-3 rounded-xl border border-[#EAEAE5] bg-white">
                  <div className="flex items-center gap-1.5 text-[#8C8C85] font-semibold mb-1">
                    <Clock className="w-3.5 h-3.5" />
                    Pacing
                  </div>
                  <div className="font-bold text-base text-[#141413]">162 Mins</div>
                </div>
              </div>

              <div className="p-3.5 rounded-xl bg-[#F5F4F0] border border-[#E5E4DE] text-xs text-[#61615B] leading-relaxed">
                <span className="font-bold text-[#141413]">Performance Insight:</span> Top percentile in Computer Architecture and Discrete Mathematics. Negative mark loss reduced by 2 marks compared to previous attempt.
              </div>
            </div>

            {/* Modal Footer Action */}
            <div className="pt-4 border-t border-[#EAEAE5] flex justify-end gap-3">
              <button
                type="button"
                onClick={() => setActiveResult(null)}
                className="px-5 py-2.5 rounded-full bg-[#141413] hover:bg-[#FF4F17] text-white text-xs font-bold transition-all cursor-pointer"
              >
                Close Summary
              </button>
            </div>
          </div>
        </div>
      )}
    </>
  )
}
