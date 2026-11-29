import { useState, useEffect } from 'react'
import { Link } from 'react-router-dom'
import { ArrowUpRight } from 'lucide-react'
import { useExam } from '../context/ExamContext'
import { fetchExamSubjects } from '../services/api'

export function SubjectsPage() {
  const { currentExam } = useExam()
  const [subjects, setSubjects] = useState(currentExam.subjects || [])
  const [loading, setLoading] = useState(false)

  useEffect(() => {
    let isMounted = true
    setLoading(true)
    fetchExamSubjects(currentExam.code)
      .then((data) => {
        if (!isMounted) return
        const list = Array.isArray(data) ? data : data.results || []
        if (list.length > 0) {
          setSubjects(list)
        } else {
          setSubjects(currentExam.subjects || [])
        }
      })
      .catch(() => {
        if (isMounted) setSubjects(currentExam.subjects || [])
      })
      .finally(() => {
        if (isMounted) setLoading(false)
      })

    return () => {
      isMounted = false
    }
  }, [currentExam.code, currentExam.subjects])

  return (
    <div className="space-y-8 sm:space-y-12">
      {/* Header */}
      <div className="bg-white border border-[#E7E7E3] rounded-[2rem] p-6 sm:p-12 relative overflow-hidden">
        <div className="flex flex-col md:flex-row md:items-end justify-between gap-6">
          <div>
            <span className="font-mono text-xs text-[#FF4F17] tracking-widest uppercase font-semibold">
              SYLLABUS // {currentExam.code}
            </span>
            <h1 className="font-['Space_Grotesk'] text-4xl sm:text-6xl font-bold tracking-tight text-[#141413] mt-2">
              Subjects
            </h1>
            <p className="text-sm sm:text-base text-[#6E6E67] mt-2 max-w-xl">
              Academic disciplines forming the {currentExam.code} syllabus. Examination performance is evaluated through Full-Length and Custom Mock Tests.
            </p>
          </div>

          <Link
            to="/mock-tests"
            className="inline-flex items-center gap-2 px-5 py-3 rounded-full bg-[#141413] hover:bg-[#FF4F17] text-white text-xs font-bold transition-all cursor-pointer shrink-0 shadow-sm"
          >
            <span>Explore Mock Tests</span>
            <ArrowUpRight className="w-4 h-4" />
          </Link>
        </div>
      </div>

      {/* Clean, Minimal Subjects Grid (Displaying only subject names) */}
      <div className="grid grid-cols-1 sm:grid-cols-2 lg:grid-cols-2 gap-4 sm:gap-5">
        {subjects.map((subject, index) => {
          const formattedNumber = String(index + 1).padStart(2, '0')

          return (
            <div
              key={subject.id}
              className="group bg-white border border-[#E7E7E3] hover:border-[#141413] rounded-2xl p-6 sm:p-7 transition-all duration-200 flex items-center justify-between"
            >
              <div className="flex items-center gap-4">
                <span className="font-['Space_Grotesk'] font-bold text-lg text-[#C5C5BE] group-hover:text-[#FF4F17] transition-colors">
                  {formattedNumber}
                </span>
                <h3 className="font-['Space_Grotesk'] text-lg sm:text-xl font-bold text-[#141413]">
                  {subject.name}
                </h3>
              </div>
              <Link
                to={`/practice?subject=${encodeURIComponent(subject.name)}`}
                className="inline-flex items-center gap-1.5 px-3 py-1.5 rounded-full bg-[#FAF9F6] hover:bg-[#141413] text-[#141413] hover:text-white border border-[#E7E7E3] hover:border-[#141413] text-xs font-semibold transition-all shrink-0 cursor-pointer"
              >
                <span>Practice</span>
                <ArrowUpRight className="w-3.5 h-3.5" />
              </Link>
            </div>
          )
        })}
      </div>

      {/* Subtle Note */}
      <div className="p-5 sm:p-6 rounded-2xl bg-[#FAF9F6] border border-[#E7E7E3] text-center text-xs text-[#7A7A73]">
        Targeted question drills are available in the{' '}
        <Link to="/practice" className="font-bold text-[#FF4F17] hover:underline">
          Practice System
        </Link>
        , while formal scored evaluation is conducted through{' '}
        <span className="font-bold text-[#141413]">Full-Length Mock Tests</span>.
      </div>
    </div>
  )
}
