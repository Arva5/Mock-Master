import { Link } from 'react-router-dom'
import { ArrowUpRight } from 'lucide-react'
import { useExam } from '../../context/ExamContext'

export function HeroSection() {
  const { currentExam } = useExam()

  return (
    <section className="relative overflow-hidden bg-white border border-[#E7E7E3] rounded-[2rem] sm:rounded-[2.5rem] p-6 sm:p-12 lg:p-16">
      {/* Abstract geometric background elements inspired by minimalist editorial design */}
      <div className="absolute top-0 right-0 w-96 h-96 rounded-full border border-[#F0EFEB] -mr-24 -mt-24 pointer-events-none" />
      <div className="absolute top-0 right-0 w-64 h-64 rounded-full border border-[#EAEAE5] -mr-8 -mt-8 pointer-events-none" />
      <div className="absolute bottom-0 left-1/3 w-80 h-80 rounded-full border border-[#F2F2ED] -mb-32 pointer-events-none" />

      <div className="relative z-10 pt-2 sm:pt-4">
        {/* Large Typography: Displays Active Exam (GATE CSE) */}
        <div className="flex flex-col lg:flex-row lg:items-end justify-between gap-8 sm:gap-12">
          <div className="max-w-3xl">
            <h1 className="font-['Space_Grotesk'] text-6xl sm:text-8xl md:text-9xl lg:text-[9.5rem] font-bold tracking-tighter text-[#141413] leading-[0.85] select-none">
              {currentExam.code}
            </h1>

            <p className="mt-6 sm:mt-8 text-base sm:text-lg text-[#61615B] max-w-xl font-normal leading-relaxed">
              {currentExam.shortDescription}
            </p>
          </div>

          {/* Prominent Circular Orange CTA Button */}
          <div className="flex items-center justify-start lg:justify-end shrink-0 pt-2 lg:pt-0">
            <Link
              to="/mock-tests"
              className="relative group w-36 h-36 sm:w-44 sm:h-44 rounded-full bg-[#FF4F17] hover:bg-[#E5420F] text-white flex flex-col items-center justify-center p-4 transition-all duration-300 hover:scale-105 active:scale-95 shadow-xl shadow-[#FF4F17]/25 cursor-pointer text-center"
            >
              <div className="absolute inset-1 rounded-full border border-white/20 pointer-events-none group-hover:scale-95 transition-transform" />
              <ArrowUpRight className="w-6 h-6 sm:w-7 sm:h-7 mb-1 text-white group-hover:translate-x-0.5 group-hover:-translate-y-0.5 transition-transform" />
              <span className="font-['Space_Grotesk'] font-bold text-sm sm:text-base tracking-tight leading-tight uppercase">
                Start Mock<br />Test
              </span>
            </Link>
          </div>
        </div>
      </div>
    </section>
  )
}
