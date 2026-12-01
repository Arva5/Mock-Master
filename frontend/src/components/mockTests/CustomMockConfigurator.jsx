import { useState } from 'react'
import { Sliders, Check, Plus, Sparkles } from 'lucide-react'

export function CustomMockConfigurator({ subjects = [], examCode = 'GATE-CSE', onCustomMockCreated }) {
  const isCat = String(examCode).toUpperCase().includes('CAT')
  const [questionCount, setQuestionCount] = useState(isCat ? 30 : 35)
  const [durationMins, setDurationMins] = useState(isCat ? 60 : 90)
  const [difficulty, setDifficulty] = useState('Standard Competitive')
  const [selectedSubjects, setSelectedSubjects] = useState(
    subjects.map((s) => s.name)
  )

  const toggleSubject = (name) => {
    if (selectedSubjects.includes(name)) {
      if (selectedSubjects.length === 1) return // Keep at least one
      setSelectedSubjects(selectedSubjects.filter((s) => s !== name))
    } else {
      setSelectedSubjects([...selectedSubjects, name])
    }
  }

  const handleSelectAll = () => {
    setSelectedSubjects(subjects.map((s) => s.name))
  }

  const handleClearAll = () => {
    if (subjects.length > 0) {
      setSelectedSubjects([subjects[0].name])
    }
  }

  const handleGenerate = () => {
    const calculatedMarks = isCat
      ? Number(questionCount) * 3
      : questionCount <= 25 ? questionCount * 1.5 : questionCount <= 35 ? 50 : 100
    const prefix = isCat ? 'CAT' : 'GATE'
    const newCustomTest = {
      id: `${prefix}-CST-${String(Math.floor(Math.random() * 900) + 100)}`,
      title: `Custom ${selectedSubjects.length === subjects.length ? 'Full-Syllabus' : 'Targeted'} Mock (${questionCount} Qs)`,
      type: 'Custom',
      questions: Number(questionCount),
      total_questions: Number(questionCount),
      durationMins: Number(durationMins),
      totalMarks: calculatedMarks,
      difficulty: difficulty,
      attemptsCount: 1,
      isAttempted: false,
      subjectsSelected: selectedSubjects,
      overview: `Custom mock test configured by candidate with ${questionCount} questions across ${selectedSubjects.length} selected subjects. Timed for ${durationMins} minutes.`,
      markingScheme: isCat
        ? 'CAT official marking: +3.00 for correct MCQ (-1.00 penalty), +3.00 for correct TITA (zero penalty).'
        : 'Standard official marking scheme adapted to customized test duration (+1/+2 marks, -33% negative marking on single choice options).',
      instructions: [
        `Custom session duration is ${durationMins} minutes for ${questionCount} questions.`,
        `Question distribution reflects your selected ${selectedSubjects.length} syllabus disciplines.`,
        isCat ? 'On-screen virtual scientific calculator accessible during DILR and QA sections.' : 'TCS iON virtual scientific calculator enabled.',
        'Immediate performance analytics and answer keys accessible upon completion.',
      ],
    }

    if (onCustomMockCreated) {
      onCustomMockCreated(newCustomTest)
    }
  }

  return (
    <div className="bg-white border border-[#E7E7E3] rounded-3xl p-6 sm:p-9 shadow-xs space-y-7">
      {/* Configurator Header */}
      <div className="flex items-center justify-between pb-5 border-b border-[#EAEAE5] gap-4">
        <div className="flex items-center gap-3">
          <div className="w-10 h-10 rounded-full bg-[#141413] text-white flex items-center justify-center font-bold">
            <Sliders className="w-5 h-5 text-[#FF4F17]" />
          </div>
          <div>
            <h2 className="font-['Space_Grotesk'] text-xl font-bold text-[#141413]">
              Configure Custom Mock Test
            </h2>
            <p className="text-xs text-[#7A7A73]">
              Tailor question volume, time duration, syllabus distribution, and difficulty
            </p>
          </div>
        </div>
      </div>

      <div className="space-y-6">
        {/* 1. Number of Questions */}
        <div>
          <label className="text-xs font-mono font-bold uppercase tracking-wider text-[#141413] block mb-2.5">
            1. Number of Questions
          </label>
          <div className="grid grid-cols-2 sm:grid-cols-4 gap-2.5">
            {[15, 25, 35, 65].map((count) => (
              <button
                key={count}
                type="button"
                onClick={() => setQuestionCount(count)}
                className={`py-3 px-4 rounded-2xl text-xs font-bold font-mono transition-all cursor-pointer border ${
                  questionCount === count
                    ? 'bg-[#141413] text-white border-[#141413]'
                    : 'bg-[#FAF9F6] text-[#54544E] border-[#E5E4DE] hover:border-[#141413]'
                }`}
              >
                {count} Questions
              </button>
            ))}
          </div>
        </div>

        {/* 2. Exam Duration */}
        <div>
          <label className="text-xs font-mono font-bold uppercase tracking-wider text-[#141413] block mb-2.5">
            2. Exam Duration (Minutes)
          </label>
          <div className="grid grid-cols-2 sm:grid-cols-5 gap-2.5">
            {[30, 45, 60, 90, 180].map((mins) => (
              <button
                key={mins}
                type="button"
                onClick={() => setDurationMins(mins)}
                className={`py-3 px-3 rounded-2xl text-xs font-bold font-mono transition-all cursor-pointer border ${
                  durationMins === mins
                    ? 'bg-[#141413] text-white border-[#141413]'
                    : 'bg-[#FAF9F6] text-[#54544E] border-[#E5E4DE] hover:border-[#141413]'
                }`}
              >
                {mins} Mins
              </button>
            ))}
          </div>
        </div>

        {/* 3. Difficulty Level */}
        <div>
          <label className="text-xs font-mono font-bold uppercase tracking-wider text-[#141413] block mb-2.5">
            3. Target Difficulty Level
          </label>
          <div className="grid grid-cols-1 sm:grid-cols-3 gap-2.5">
            {[
              { id: 'Conceptual Foundation', desc: 'Core theory & basic numericals' },
              { id: 'Standard Competitive', desc: 'Standard GATE CSE mixed weightage' },
              { id: 'Hard (IISc Standard)', desc: 'High NAT & multi-step algorithms' },
            ].map((diff) => (
              <button
                key={diff.id}
                type="button"
                onClick={() => setDifficulty(diff.id)}
                className={`p-3.5 rounded-2xl text-left transition-all cursor-pointer border ${
                  difficulty === diff.id
                    ? 'bg-[#141413] text-white border-[#141413]'
                    : 'bg-[#FAF9F6] text-[#54544E] border-[#E5E4DE] hover:border-[#141413]'
                }`}
              >
                <div className="text-xs font-bold">{diff.id}</div>
                <div
                  className={`text-[11px] mt-0.5 ${
                    difficulty === diff.id ? 'text-[#C5C5BE]' : 'text-[#8C8C85]'
                  }`}
                >
                  {diff.desc}
                </div>
              </button>
            ))}
          </div>
        </div>

        {/* 4. Subject Selection for Question Distribution */}
        <div>
          <div className="flex items-center justify-between mb-2.5">
            <label className="text-xs font-mono font-bold uppercase tracking-wider text-[#141413]">
              4. Question Distribution Across Subjects ({selectedSubjects.length} of {subjects.length} Selected)
            </label>
            <div className="flex gap-3 text-xs font-semibold">
              <button
                type="button"
                onClick={handleSelectAll}
                className="text-[#FF4F17] hover:underline cursor-pointer"
              >
                Select All
              </button>
              <span className="text-[#D0CFC8]">•</span>
              <button
                type="button"
                onClick={handleClearAll}
                className="text-[#8C8C85] hover:text-[#141413] cursor-pointer"
              >
                Reset
              </button>
            </div>
          </div>

          <div className="grid grid-cols-2 sm:grid-cols-3 lg:grid-cols-5 gap-2">
            {subjects.map((subject) => {
              const isSelected = selectedSubjects.includes(subject.name)
              return (
                <button
                  key={subject.id}
                  type="button"
                  onClick={() => toggleSubject(subject.name)}
                  className={`p-2.5 rounded-xl text-left text-xs transition-all cursor-pointer border flex items-center justify-between ${
                    isSelected
                      ? 'bg-[#F2F2ED] text-[#141413] border-[#141413] font-semibold'
                      : 'bg-white text-[#787870] border-[#E5E4DE] hover:border-[#B8B8B0]'
                  }`}
                >
                  <span className="truncate">{subject.name}</span>
                  {isSelected && <Check className="w-3.5 h-3.5 text-[#FF4F17] shrink-0 ml-1" />}
                </button>
              )
            })}
          </div>
        </div>
      </div>

      {/* Action Footer */}
      <div className="pt-4 border-t border-[#EAEAE5] flex items-center justify-between">
        <span className="text-xs font-mono text-[#8C8C85]">
          Generated test will be added to your custom listing
        </span>

        <button
          type="button"
          onClick={handleGenerate}
          className="inline-flex items-center gap-2 px-6 py-3 rounded-full bg-[#FF4F17] hover:bg-[#E5420F] text-white text-xs font-bold transition-all cursor-pointer shadow-md shadow-[#FF4F17]/25"
        >
          <Sparkles className="w-4 h-4" />
          <span>Generate &amp; Review Custom Mock</span>
        </button>
      </div>
    </div>
  )
}
