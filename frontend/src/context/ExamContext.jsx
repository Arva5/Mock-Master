import { createContext, useContext, useState } from 'react'
import { availableExams } from '../data/mockData'

const ExamContext = createContext(null)

export function ExamProvider({ children }) {
  const [selectedExamId, setSelectedExamId] = useState(availableExams[0]?.id || 'gate-cse')

  const currentExam =
    availableExams.find((e) => e.id === selectedExamId) || availableExams[0]

  const switchExam = (examId) => {
    const exists = availableExams.find((e) => e.id === examId)
    if (exists) {
      setSelectedExamId(examId)
    }
  }

  return (
    <ExamContext.Provider
      value={{
        currentExam,
        availableExams,
        selectedExamId,
        switchExam,
      }}
    >
      {children}
    </ExamContext.Provider>
  )
}

export function useExam() {
  const context = useContext(ExamContext)
  if (!context) {
    throw new Error('useExam must be used within an ExamProvider')
  }
  return context
}
