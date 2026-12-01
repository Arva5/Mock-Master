import { useExam } from '../../context/ExamContext'

export function EditorialStats() {
  const { currentExam } = useExam()
  const rawStats = currentExam.stats || []

  // Ensure exact Section 2 labels
  const formattedStats = [
    {
      id: 'total-available',
      number: '01',
      label: 'Total Available Mock Tests',
      value: rawStats.find((s) => s.id === 'total-tests')?.value || '36',
      unit: '',
      change: rawStats.find((s) => s.id === 'total-tests')?.change || '+4 available',
      description: rawStats.find((s) => s.id === 'total-tests')?.description || 'Standard Full-Length & Custom sets',
    },
    {
      id: 'tests-attempted',
      number: '02',
      label: 'Tests Attempted',
      value: rawStats.find((s) => s.id === 'tests-attempted')?.value || '14',
      unit: '',
      change: rawStats.find((s) => s.id === 'tests-attempted')?.change || '38.8% evaluated',
      description: rawStats.find((s) => s.id === 'tests-attempted')?.description || 'Completed under timed conditions',
    },
    {
      id: 'average-score',
      number: '03',
      label: 'Average Score',
      value: rawStats.find((s) => s.id === 'average-score')?.value || '68.4',
      unit: rawStats.find((s) => s.id === 'average-score')?.unit ?? '/ 100',
      change: rawStats.find((s) => s.id === 'average-score')?.change || '+4.2% percentile shift',
      description: rawStats.find((s) => s.id === 'average-score')?.description || 'Calculated across all evaluations',
    },
    {
      id: 'overall-accuracy',
      number: '04',
      label: 'Overall Accuracy',
      value: rawStats.find((s) => s.id === 'overall-accuracy')?.value || '79.2%',
      unit: '',
      change: rawStats.find((s) => s.id === 'overall-accuracy')?.change || '+2.1% net accuracy',
      description: rawStats.find((s) => s.id === 'overall-accuracy')?.description || 'Negative marking penalty accounted',
    },
  ]

  return (
    <section className="bg-white border border-[#E7E7E3] rounded-3xl p-6 sm:p-10 shadow-xs">
      <div className="grid grid-cols-1 sm:grid-cols-2 lg:grid-cols-4 divide-y sm:divide-y-0 sm:divide-x divide-[#EAEAE5]">
        {formattedStats.map((stat, idx) => (
          <div
            key={stat.id}
            className={`py-5 sm:py-0 ${idx === 0 ? 'sm:pr-6 lg:pr-8' : ''} ${
              idx === 1 ? 'sm:pl-6 lg:px-8' : ''
            } ${idx === 2 ? 'sm:pr-6 lg:px-8 sm:pt-6 lg:pt-0' : ''} ${
              idx === 3 ? 'sm:pl-6 lg:pl-8 sm:pt-6 lg:pt-0' : ''
            }`}
          >
            {/* Minimal Index & Metric Label */}
            <div className="flex items-center justify-between text-[#85857E]">
              <span className="font-mono text-[11px] tracking-widest uppercase">
                {stat.number} //
              </span>
              <span className="text-[10px] font-semibold tracking-wider text-[#FF4F17]">
                {stat.change}
              </span>
            </div>

            <div className="text-xs font-semibold text-[#54544E] uppercase tracking-wider mt-2">
              {stat.label}
            </div>

            {/* Massive Minimalist Number */}
            <div className="mt-2 flex items-baseline gap-1">
              <span className="font-['Space_Grotesk'] text-4xl sm:text-5xl font-bold tracking-tight text-[#141413]">
                {stat.value}
              </span>
              {stat.unit && (
                <span className="text-sm font-medium text-[#85857E]">
                  {stat.unit}
                </span>
              )}
            </div>

            {/* Minimal Subtitle */}
            <p className="mt-2 text-[11px] text-[#8C8C85] leading-relaxed">
              {stat.description}
            </p>
          </div>
        ))}
      </div>
    </section>
  )
}
