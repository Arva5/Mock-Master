import { createContext, useContext, useState, useEffect } from 'react'
import { availableExams as defaultExams } from '../data/mockData'
import { fetchExams } from '../services/api'

const ExamContext = createContext(null)
const STORAGE_KEY = 'selected_exam_id'

export function ExamProvider({ children }) {
  const [examsList, setExamsList] = useState(defaultExams)
  const [loadingExams, setLoadingExams] = useState(true)

  const [selectedExamId, setSelectedExamId] = useState(() => {
    try {
      const saved = localStorage.getItem(STORAGE_KEY)
      if (saved) return saved
    } catch {
      // ignore localStorage error
    }
    return defaultExams[0]?.id || 'gate-cse'
  })

  // Fetch active exams from the backend API dynamically
  useEffect(() => {
    let isMounted = true

    fetchExams()
      .then((backendExams) => {
        if (!isMounted || !Array.isArray(backendExams) || backendExams.length === 0) return

        setExamsList((prevList) => {
          const merged = [...prevList]

          backendExams.forEach((be) => {
            const existingIdx = merged.findIndex(
              (e) =>
                e.code?.toUpperCase() === be.code?.toUpperCase() ||
                e.id?.toLowerCase() === be.code?.toLowerCase() ||
                e.id === String(be.id)
            )

            if (existingIdx >= 0) {
              const prev = merged[existingIdx]
              merged[existingIdx] = {
                ...prev,
                dbId: be.id,
                name: be.name || prev.name,
                code: be.code,
                shortDescription: be.description || prev.shortDescription,
                totalSubjects: be.total_subjects ?? prev.subjects?.length,
                totalQuestions: be.total_questions,
                // If backend provided enriched subject objects, preserve them
                subjects: (be.subjects && be.subjects.length > 0) ? be.subjects : prev.subjects,
              }
            } else {
              // Newly discovered active exam from backend
              const slugId = be.code.toLowerCase().replace(/[^a-z0-9]/g, '-')
              merged.push({
                id: slugId,
                dbId: be.id,
                code: be.code,
                name: be.name,
                fullName: be.name,
                shortDescription: be.description || `${be.name} Examination`,
                targetYear: '2026',
                specs: {
                  questionCount: `${be.total_questions || 60} Qs`,
                  duration: '120 Mins',
                  maxMarks: '100',
                  negativeRule: 'Standard',
                },
                stats: [],
                categories: [],
                subjects: be.subjects || [],
                mockTests: [],
                recentActivity: [],
              })
            }
          })

          return merged
        })
      })
      .catch((err) => {
        console.warn('Could not fetch dynamic exams from backend, using defaults:', err)
      })
      .finally(() => {
        if (isMounted) setLoadingExams(false)
      })

    return () => {
      isMounted = false
    }
  }, [])

  const currentExam =
    examsList.find(
      (e) =>
        e.id === selectedExamId ||
        e.code?.toLowerCase() === selectedExamId?.toLowerCase() ||
        String(e.dbId) === String(selectedExamId)
    ) || examsList[0]

  const switchExam = (examId) => {
    const matched = examsList.find(
      (e) =>
        e.id === examId ||
        e.code?.toLowerCase() === String(examId).toLowerCase() ||
        String(e.dbId) === String(examId) ||
        String(e.id) === String(examId)
    )
    if (matched) {
      setSelectedExamId(matched.id)
      try {
        localStorage.setItem(STORAGE_KEY, matched.id)
      } catch (err) {
        console.warn('Failed to save selected exam to localStorage', err)
      }
    }
  }

  return (
    <ExamContext.Provider
      value={{
        currentExam,
        availableExams: examsList,
        selectedExamId,
        switchExam,
        loadingExams,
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
