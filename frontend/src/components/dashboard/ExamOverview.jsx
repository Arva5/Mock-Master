import { Link } from 'react-router-dom'
import { ArrowUpRight, CheckCircle2, Clock, Award, HelpCircle } from 'lucide-react'
import { useExam } from '../../context/ExamContext'

export function ExamOverview() {
  const { currentExam } = useExam()
  const subjects = currentExam.subjects || []

  const totalAttempted = subjects.filter((s) => s.attempted > 0).length
  const preparationPercent = subjects.length > 0 ? Math.round((totalAttempted / subjects.length) * 100) : 0

  const specs = currentExam.specs || {
    questionCount: '65 Qs',
    questionBreakdown: '10 GA + 55 CS',
    duration: '180 Mins',
    durationNote: '3.0 Hours Timed',
    maxMarks: '100',
    maxMarksNote: 'Full Scaled Score',
    negativeRule: '1/3rd & 2/3rd',
    negativeRuleNote: 'No penalty on NAT',
  }

  return (
    <section className="space-y-6">
      {/* Section Title */}
      <div className="flex flex-col sm:flex-row sm:items-end justify-between gap-2">
        <div>
          <span className="font-mono text-xs text-[#FF4F17] tracking-widest uppercase font-semibold">
            EXAMINATION PROFILE //
          </span>
          <h2 className="font-['Space_Grotesk'] text-2xl sm:text-3xl font-bold tracking-tight text-[#141413] mt-1">
            Exam Overview
          </h2>
        </div>
        <p className="text-xs text-[#7A7A73] max-w-md">
          Curriculum specifications, official scoring pattern, and syllabus preparation progress for {currentExam.code}.
        </p>
      </div>

      <div className="grid grid-cols-1 lg:grid-cols-3 gap-6">
        {/* Left 2 Cols: Exam Specs & Progress Bar */}
        <div className="lg:col-span-2 bg-white border border-[#E7E7E3] rounded-3xl p-6 sm:p-8 space-y-6 shadow-xs flex flex-col justify-between">
          <div>
            <div className="flex flex-wrap items-center justify-between gap-3 pb-5 border-b border-[#EAEAE5]">
              <div>
                <span className="text-[11px] font-mono text-[#8C8C85] uppercase tracking-wider">
                  Target Program
                </span>
                <h3 className="font-['Space_Grotesk'] text-lg sm:text-xl font-bold text-[#141413]">
                  {currentExam.fullName}
                </h3>
              </div>
              <span className="font-mono text-xs font-semibold px-3 py-1 rounded-full bg-[#FAF9F6] border border-[#E5E4DE] text-[#141413]">
                Edition {currentExam.targetYear || '2027'}
              </span>
            </div>

            {/* Official Exam Specifications Grid */}
            <div className="grid grid-cols-2 sm:grid-cols-4 gap-4 py-6 border-b border-[#EAEAE5]">
              <div>
                <span className="text-[10px] font-mono uppercase tracking-wider text-[#8C8C85] block">
                  Question Count
                </span>
                <span className="font-['Space_Grotesk'] text-xl sm:text-2xl font-bold text-[#141413] mt-1 block">
                  {specs.questionCount}
                </span>
                <span className="text-[11px] text-[#7A7A73]">{specs.questionBreakdown}</span>
              </div>

              <div>
                <span className="text-[10px] font-mono uppercase tracking-wider text-[#8C8C85] block">
                  Total Duration
                </span>
                <span className="font-['Space_Grotesk'] text-xl sm:text-2xl font-bold text-[#141413] mt-1 block">
                  {specs.duration}
                </span>
                <span className="text-[11px] text-[#7A7A73]">{specs.durationNote}</span>
              </div>

              <div>
                <span className="text-[10px] font-mono uppercase tracking-wider text-[#8C8C85] block">
                  Maximum Marks
                </span>
                <span className="font-['Space_Grotesk'] text-xl sm:text-2xl font-bold text-[#141413] mt-1 block">
                  {specs.maxMarks}
                </span>
                <span className="text-[11px] text-[#7A7A73]">{specs.maxMarksNote}</span>
              </div>

              <div>
                <span className="text-[10px] font-mono uppercase tracking-wider text-[#8C8C85] block">
                  Negative Rule
                </span>
                <span className="font-['Space_Grotesk'] text-xl sm:text-2xl font-bold text-[#141413] mt-1 block">
                  {specs.negativeRule}
                </span>
                <span className="text-[11px] text-[#7A7A73]">{specs.negativeRuleNote}</span>
              </div>
            </div>
          </div>

          {/* Exam Preparation Progress */}
          <div className="space-y-3 pt-2">
            <div className="flex items-center justify-between text-xs font-semibold">
              <span className="text-[#141413]">Overall Exam Preparation Readiness</span>
              <span className="font-['Space_Grotesk'] text-sm font-bold text-[#FF4F17]">
                {preparationPercent}% Ready
              </span>
            </div>
            {/* Minimalist progress bar */}
            <div className="w-full bg-[#EAEAE5] h-2 rounded-full overflow-hidden">
              <div
                className="bg-[#FF4F17] h-2 rounded-full transition-all duration-500"
                style={{ width: `${preparationPercent}%` }}
              />
            </div>
            <div className="flex items-center justify-between text-[11px] text-[#8C8C85] font-mono">
              <span>{totalAttempted} of {subjects.length} Core Disciplines Covered</span>
              <span>102 Days Remaining</span>
            </div>
          </div>
        </div>

        {/* Right Col: Syllabus Disciplines Preview */}
        <div className="bg-white border border-[#E7E7E3] rounded-3xl p-6 sm:p-8 space-y-4 shadow-xs flex flex-col justify-between">
          <div>
            <div className="flex items-center justify-between pb-3 border-b border-[#EAEAE5]">
              <h4 className="font-['Space_Grotesk'] text-base font-bold text-[#141413]">
                Core Syllabus Breakdown
              </h4>
              <span className="text-xs font-mono text-[#8C8C85]">
                {subjects.length} Subjects
              </span>
            </div>

            <div className="mt-3 space-y-2.5 max-h-56 overflow-y-auto pr-1">
              {subjects.map((subject) => (
                <div
                  key={subject.id}
                  className="flex items-center justify-between text-xs py-1 border-b border-[#F5F4F0] last:border-none"
                >
                  <div className="flex items-center gap-2">
                    <span className="font-mono text-[10px] text-[#8C8C85]">
                      {subject.code}
                    </span>
                    <span className="font-medium text-[#141413] truncate max-w-[170px]">
                      {subject.name}
                    </span>
                  </div>
                  <span className="font-mono text-[10px] text-[#FF4F17] font-semibold shrink-0">
                    {subject.weightage}
                  </span>
                </div>
              ))}
            </div>
          </div>

          <Link
            to="/subjects"
            className="pt-3 border-t border-[#EAEAE5] flex items-center justify-between text-xs font-bold text-[#141413] hover:text-[#FF4F17] transition-colors"
          >
            <span>Explore All Subjects</span>
            <ArrowUpRight className="w-4 h-4" />
          </Link>
        </div>
      </div>
    </section>
  )
}
