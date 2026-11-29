import { lazy, Suspense } from 'react'
import { BrowserRouter, Routes, Route, Navigate } from 'react-router-dom'
import { ExamProvider } from './context/ExamContext'
import { AppLayout } from './components/layout/AppLayout'

// Route-level code splitting for optimized asset delivery
const DashboardPage = lazy(() => import('./pages/DashboardPage').then((m) => ({ default: m.DashboardPage })))
const SubjectsPage = lazy(() => import('./pages/SubjectsPage').then((m) => ({ default: m.SubjectsPage })))
const MockTestsPage = lazy(() => import('./pages/MockTestsPage').then((m) => ({ default: m.MockTestsPage })))
const PerformancePage = lazy(() => import('./pages/PerformancePage').then((m) => ({ default: m.PerformancePage })))
const BookmarksPage = lazy(() => import('./pages/BookmarksPage').then((m) => ({ default: m.BookmarksPage })))
const SettingsPage = lazy(() => import('./pages/SettingsPage').then((m) => ({ default: m.SettingsPage })))
const LiveExamPage = lazy(() => import('./pages/LiveExamPage').then((m) => ({ default: m.LiveExamPage })))
const TestResultPage = lazy(() => import('./pages/TestResultPage').then((m) => ({ default: m.TestResultPage })))
const AttemptHistoryPage = lazy(() => import('./pages/AttemptHistoryPage').then((m) => ({ default: m.AttemptHistoryPage })))
const PracticePage = lazy(() => import('./pages/PracticePage').then((m) => ({ default: m.PracticePage })))
const PracticeSessionPage = lazy(() => import('./pages/PracticeSessionPage').then((m) => ({ default: m.PracticeSessionPage })))

function PageLoadingFallback() {
  return (
    <div className="min-h-[50vh] flex flex-col items-center justify-center p-8 space-y-3 text-center">
      <div className="w-8 h-8 border-3 border-[#141413] border-t-[#FF4F17] rounded-full animate-spin" />
      <span className="font-mono text-xs text-[#8C8C85] uppercase tracking-wider block">
        Loading view...
      </span>
    </div>
  )
}

function App() {
  return (
    <ExamProvider>
      <BrowserRouter>
        <Suspense fallback={<PageLoadingFallback />}>
          <Routes>
            {/* Fullscreen Examination Interface without distracting navigation */}
            <Route path="/mock-tests/live" element={<LiveExamPage />} />

            {/* Standard Platform Application Layout */}
            <Route element={<AppLayout />}>
              <Route path="/" element={<DashboardPage />} />
              <Route path="/subjects" element={<SubjectsPage />} />
              <Route path="/practice" element={<PracticePage />} />
              <Route path="/practice/session" element={<PracticeSessionPage />} />
              <Route path="/mock-tests" element={<MockTestsPage />} />
              <Route path="/mock-tests/history" element={<AttemptHistoryPage />} />
              <Route path="/history" element={<AttemptHistoryPage />} />
              <Route path="/mock-tests/results/:attemptId" element={<TestResultPage />} />
              <Route path="/results/:attemptId" element={<TestResultPage />} />
              <Route path="/performance" element={<PerformancePage />} />
              <Route path="/bookmarks" element={<BookmarksPage />} />
              <Route path="/settings" element={<SettingsPage />} />
              <Route path="*" element={<Navigate to="/" replace />} />
            </Route>
          </Routes>
        </Suspense>
      </BrowserRouter>
    </ExamProvider>
  )
}

export default App

