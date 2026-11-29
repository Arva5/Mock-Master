import { Link } from 'react-router-dom'
import { useExam } from '../../context/ExamContext'

export function EditorialSubjects() {
  const { currentExam } = useExam()
  const subjects = currentExam.subjects || []

  return (
    <section>
      <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-5 gap-4">
        {subjects.map((subject) => {
          const completionRate = Math.round((subject.attempted / subject.totalTests) * 100)

          return (
            <Link
              key={subject.id}
              to={`/mock-tests?subject=${subject.id}`}
              className="group bg-white border border-[#E7E7E3] hover:border-[#141413] rounded-2xl p-5 transition-all duration-200 flex flex-col justify-between hover:shadow-xs"
            >
              <div>
                <div className="flex items-center justify-between text-[#8C8C85]">
                  <span className="font-mono text-[11px] font-semibold text-[#141413]">
                    {subject.code}
                  </span>
                  <span className="text-[10px] font-mono px-2 py-0.5 rounded-full bg-[#F5F4F0] text-[#61615B] border border-[#E5E4DE]">
                    {subject.weightage}
                  </span>
                </div>

                <h3 className="font-['Space_Grotesk'] font-bold text-sm text-[#141413] mt-3 group-hover:text-[#FF4F17] transition-colors leading-snug">
                  {subject.name}
                </h3>

                <div className="mt-3 flex flex-wrap gap-1">
                  {subject.topics.slice(0, 2).map((t, idx) => (
                    <span
                      key={idx}
                      className="text-[10px] text-[#787870] bg-[#FAF9F6] px-1.5 py-0.5 rounded border border-[#EDEDE8]"
                    >
                      {t}
                    </span>
                  ))}
                </div>
              </div>

              <div className="mt-5 pt-3 border-t border-[#F0EFEB]">
                <div className="flex justify-between items-center text-[11px] text-[#7A7A73] mb-1.5">
                  <span>{subject.attempted}/{subject.totalTests} Tests</span>
                  <span className="font-semibold text-[#141413]">{completionRate}%</span>
                </div>
                {/* Thin minimal progress line */}
                <div className="w-full bg-[#EAEAE5] h-1 rounded-full overflow-hidden">
                  <div
                    className="bg-[#141413] group-hover:bg-[#FF4F17] h-1 rounded-full transition-all duration-300"
                    style={{ width: `${completionRate}%` }}
                  />
                </div>
              </div>
            </Link>
          )
        })}
      </div>
    </section>
  )
}
