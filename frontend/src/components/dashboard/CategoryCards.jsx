import { Link } from 'react-router-dom'
import { ArrowUpRight } from 'lucide-react'
import { useExam } from '../../context/ExamContext'

export function CategoryCards() {
  const { currentExam } = useExam()
  const categories = currentExam.categories || []

  return (
    <section className="space-y-5">
      <div className="flex flex-col sm:flex-row sm:items-end justify-between gap-2">
        <div>
          <span className="font-mono text-xs text-[#FF4F17] tracking-widest uppercase font-semibold">
            TEST MODALITIES //
          </span>
          <h2 className="font-['Space_Grotesk'] text-2xl sm:text-3xl font-bold tracking-tight text-[#141413] mt-1">
            Mock Test Categories
          </h2>
        </div>
        <p className="text-xs text-[#7A7A73] max-w-md">
          Structured examination modes focused strictly on standard exam endurance, comprehensive syllabus coverage, and customizable mock sets.
        </p>
      </div>

      <div className="grid grid-cols-1 md:grid-cols-2 gap-5 sm:gap-6">
        {categories.map((category) => (
          <Link
            key={category.id}
            to={category.href}
            className="group relative bg-white border border-[#E7E7E3] hover:border-[#141413] rounded-[2rem] p-6 sm:p-8 transition-all duration-300 flex flex-col justify-between hover:-translate-y-1"
          >
            {/* Top row: Numbering & Status Badge */}
            <div>
              <div className="flex items-center justify-between pb-6 border-b border-[#F0EFEB]">
                <span className="font-['Space_Grotesk'] text-4xl sm:text-5xl font-bold text-[#E5E4DE] group-hover:text-[#141413] transition-colors">
                  {category.number}
                </span>
                <span className="text-[11px] font-mono uppercase tracking-wider px-2.5 py-1 rounded-full border border-[#E5E4DE] text-[#6E6E67] bg-[#FAF9F6]">
                  {category.badge}
                </span>
              </div>

              {/* Title & Subtitle */}
              <div className="mt-6">
                <span className="text-[11px] font-semibold text-[#8C8C85] uppercase tracking-wider">
                  {category.subtitle}
                </span>
                <h3 className="font-['Space_Grotesk'] text-xl font-bold text-[#141413] mt-1 group-hover:text-[#FF4F17] transition-colors flex items-center justify-between">
                  <span>{category.title}</span>
                  <ArrowUpRight className="w-5 h-5 text-[#B8B8B0] group-hover:text-[#FF4F17] group-hover:translate-x-0.5 group-hover:-translate-y-0.5 transition-all" />
                </h3>
                <p className="text-xs text-[#6E6E67] mt-3 leading-relaxed">
                  {category.description}
                </p>
              </div>
            </div>

            {/* Bottom Meta & Action */}
            <div className="mt-8 pt-4 border-t border-[#F0EFEB] flex items-center justify-between">
              <span className="text-xs font-mono font-medium text-[#8C8C85]">
                {category.meta}
              </span>
              <span className="text-xs font-bold text-[#141413] group-hover:text-[#FF4F17] transition-colors">
                {category.testsCount}
              </span>
            </div>
          </Link>
        ))}
      </div>
    </section>
  )
}
