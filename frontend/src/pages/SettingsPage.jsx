import { useState, useEffect } from 'react'
import {
  Sun,
  Moon,
  Clock,
  CheckCircle2,
  RotateCcw,
  AlertTriangle,
  Check,
} from 'lucide-react'
import { useExam } from '../context/ExamContext'

const STORAGE_KEY = 'mockmaster_platform_preferences'

const DEFAULT_PREFERENCES = {
  theme: 'light',
  defaultDuration: 180,
  confirmSubmit: true,
}

export function SettingsPage() {
  const { currentExam, availableExams, switchExam } = useExam()

  // Initialize state from localStorage
  const [preferences, setPreferences] = useState(() => {
    try {
      const saved = localStorage.getItem(STORAGE_KEY)
      return saved ? JSON.parse(saved) : DEFAULT_PREFERENCES
    } catch {
      return DEFAULT_PREFERENCES
    }
  })

  const [savedNotification, setSavedNotification] = useState(false)
  const [showResetConfirm, setShowResetConfirm] = useState(false)

  // Save to localStorage whenever preferences change
  useEffect(() => {
    try {
      localStorage.setItem(STORAGE_KEY, JSON.stringify(preferences))
      // Apply theme to document element
      if (preferences.theme === 'dark') {
        document.documentElement.classList.add('dark')
      } else {
        document.documentElement.classList.remove('dark')
      }
      setSavedNotification(true)
      const timer = setTimeout(() => setSavedNotification(false), 2000)
      return () => clearTimeout(timer)
    } catch (e) {
      console.error('Failed to save preferences to localStorage', e)
    }
  }, [preferences])

  const updatePreference = (key, value) => {
    setPreferences((prev) => ({
      ...prev,
      [key]: value,
    }))
  }

  const handleResetData = () => {
    try {
      localStorage.removeItem(STORAGE_KEY)
      setPreferences(DEFAULT_PREFERENCES)
      document.documentElement.classList.remove('dark')
      if (availableExams.length > 0) {
        switchExam(availableExams[0].id)
      }
      setShowResetConfirm(false)
      alert('Local application data and preferences have been successfully reset.')
    } catch (e) {
      console.error('Error clearing localStorage', e)
    }
  }

  return (
    <div className="space-y-8 sm:space-y-12">
      {/* Header */}
      <div className="bg-white border border-[#E7E7E3] rounded-[2rem] p-6 sm:p-12 relative overflow-hidden">
        <div className="flex flex-col md:flex-row md:items-end justify-between gap-6">
          <div>
            <span className="font-mono text-xs text-[#FF4F17] tracking-widest uppercase font-semibold">
              PREFERENCES //
            </span>
            <h1 className="font-['Space_Grotesk'] text-4xl sm:text-6xl font-bold tracking-tight text-[#141413] mt-2">
              Settings
            </h1>
            <p className="text-sm sm:text-base text-[#6E6E67] mt-2 max-w-xl">
              Configure your examination selection, theme preferences, and test environment presets. Preferences are saved automatically to your browser.
            </p>
          </div>

          {savedNotification && (
            <div className="inline-flex items-center gap-1.5 px-3.5 py-1.5 rounded-full bg-emerald-50 text-emerald-700 border border-emerald-200 text-xs font-mono font-medium animate-in fade-in duration-200">
              <Check className="w-3.5 h-3.5" />
              <span>Saved Locally</span>
            </div>
          )}
        </div>
      </div>

      <div className="space-y-6">
        {/* 1. Exam Selection */}
        <div className="bg-white border border-[#E7E7E3] rounded-3xl p-6 sm:p-8 space-y-4">
          <div>
            <h2 className="font-['Space_Grotesk'] text-lg font-bold text-[#141413]">
              1. Examination Selection
            </h2>
            <p className="text-xs text-[#7A7A73] mt-0.5">
              Select the active competitive exam curriculum for mock tests and syllabus mapping.
            </p>
          </div>

          <div className="grid grid-cols-1 sm:grid-cols-2 gap-3 pt-2">
            {availableExams.map((exam) => {
              const isSelected = currentExam.id === exam.id || currentExam.code === exam.code
              return (
                <button
                  key={exam.id}
                  type="button"
                  onClick={() => switchExam(exam.id)}
                  className={`p-4 rounded-2xl text-left border transition-all cursor-pointer flex items-center justify-between ${
                    isSelected
                      ? 'bg-[#141413] text-white border-[#141413]'
                      : 'bg-[#FAF9F6] text-[#141413] border-[#E5E4DE] hover:border-[#141413]'
                  }`}
                >
                  <div>
                    <div className="font-['Space_Grotesk'] font-bold text-base">
                      {exam.code}
                    </div>
                    <div
                      className={`text-xs mt-0.5 ${
                        isSelected ? 'text-[#C5C5BE]' : 'text-[#7A7A73]'
                      }`}
                    >
                      {exam.name}
                    </div>
                  </div>
                  {isSelected && (
                    <span className="w-2 h-2 rounded-full bg-[#FF4F17] shrink-0" />
                  )}
                </button>
              )
            })}
          </div>
        </div>

        {/* 2. Theme Preference */}
        <div className="bg-white border border-[#E7E7E3] rounded-3xl p-6 sm:p-8 space-y-4">
          <div>
            <h2 className="font-['Space_Grotesk'] text-lg font-bold text-[#141413]">
              2. Theme Preference
            </h2>
            <p className="text-xs text-[#7A7A73] mt-0.5">
              Choose your interface color scheme.
            </p>
          </div>

          <div className="grid grid-cols-2 gap-3 max-w-md pt-2">
            <button
              type="button"
              onClick={() => updatePreference('theme', 'light')}
              className={`p-4 rounded-2xl border transition-all cursor-pointer flex items-center justify-center gap-2.5 ${
                preferences.theme === 'light'
                  ? 'bg-[#141413] text-white border-[#141413]'
                  : 'bg-[#FAF9F6] text-[#54544E] border-[#E5E4DE] hover:border-[#141413]'
              }`}
            >
              <Sun className="w-4 h-4" />
              <span className="text-xs font-bold font-mono">Light Mode</span>
            </button>

            <button
              type="button"
              onClick={() => updatePreference('theme', 'dark')}
              className={`p-4 rounded-2xl border transition-all cursor-pointer flex items-center justify-center gap-2.5 ${
                preferences.theme === 'dark'
                  ? 'bg-[#141413] text-white border-[#141413]'
                  : 'bg-[#FAF9F6] text-[#54544E] border-[#E5E4DE] hover:border-[#141413]'
              }`}
            >
              <Moon className="w-4 h-4" />
              <span className="text-xs font-bold font-mono">Dark Mode</span>
            </button>
          </div>
        </div>

        {/* 3. Default Test Duration Preference */}
        <div className="bg-white border border-[#E7E7E3] rounded-3xl p-6 sm:p-8 space-y-4">
          <div>
            <h2 className="font-['Space_Grotesk'] text-lg font-bold text-[#141413]">
              3. Default Test Duration Preference
            </h2>
            <p className="text-xs text-[#7A7A73] mt-0.5">
              Preset time limit applied when configuring new practice test sessions.
            </p>
          </div>

          <div className="grid grid-cols-2 sm:grid-cols-4 gap-3 max-w-2xl pt-2">
            {[
              { mins: 180, label: '180 Mins', note: 'Official Standard' },
              { mins: 90, label: '90 Mins', note: 'Half-Length' },
              { mins: 60, label: '60 Mins', note: 'Speed Drill' },
              { mins: 45, label: '45 Mins', note: 'Quick Sprint' },
            ].map((d) => (
              <button
                key={d.mins}
                type="button"
                onClick={() => updatePreference('defaultDuration', d.mins)}
                className={`p-3.5 rounded-2xl border text-center transition-all cursor-pointer ${
                  preferences.defaultDuration === d.mins
                    ? 'bg-[#141413] text-white border-[#141413]'
                    : 'bg-[#FAF9F6] text-[#54544E] border-[#E5E4DE] hover:border-[#141413]'
                }`}
              >
                <div className="text-xs font-bold font-mono">{d.label}</div>
                <div
                  className={`text-[10px] mt-0.5 ${
                    preferences.defaultDuration === d.mins
                      ? 'text-[#C5C5BE]'
                      : 'text-[#8C8C85]'
                  }`}
                >
                  {d.note}
                </div>
              </button>
            ))}
          </div>
        </div>

        {/* 4. Confirmation Before Submitting a Mock Test */}
        <div className="bg-white border border-[#E7E7E3] rounded-3xl p-6 sm:p-8 space-y-4">
          <div>
            <h2 className="font-['Space_Grotesk'] text-lg font-bold text-[#141413]">
              4. Test Submission Safeguard
            </h2>
            <p className="text-xs text-[#7A7A73] mt-0.5">
              Prevent premature test submissions with an evaluation overview dialog.
            </p>
          </div>

          <div className="pt-2">
            <label className="flex items-start gap-3.5 p-4 rounded-2xl border border-[#E5E4DE] bg-[#FAF9F6] cursor-pointer hover:border-[#141413] transition-colors">
              <input
                type="checkbox"
                checked={preferences.confirmSubmit}
                onChange={(e) => updatePreference('confirmSubmit', e.target.checked)}
                className="mt-0.5 w-4 h-4 accent-[#FF4F17] rounded cursor-pointer"
              />
              <div>
                <span className="text-xs font-bold text-[#141413] block">
                  Confirmation before submitting a mock test
                </span>
                <span className="text-[11px] text-[#7A7A73] mt-0.5 block">
                  Show prompt with counts of answered questions, unanswered questions, and questions marked for review before finalizing your score.
                </span>
              </div>
            </label>
          </div>
        </div>

        {/* 5. Reset Local Application Data Option */}
        <div className="bg-white border border-[#E7E7E3] rounded-3xl p-6 sm:p-8 space-y-4">
          <div>
            <h2 className="font-['Space_Grotesk'] text-lg font-bold text-[#141413]">
              5. Reset Application Data
            </h2>
            <p className="text-xs text-[#7A7A73] mt-0.5">
              Clear saved preferences, custom mock test configurations, and cached test states stored on this device.
            </p>
          </div>

          <div className="pt-2">
            {!showResetConfirm ? (
              <button
                type="button"
                onClick={() => setShowResetConfirm(true)}
                className="inline-flex items-center gap-2 px-5 py-2.5 rounded-full border border-rose-300 text-rose-700 bg-rose-50 hover:bg-rose-100/80 text-xs font-bold transition-all cursor-pointer"
              >
                <RotateCcw className="w-3.5 h-3.5" />
                <span>Reset Local Application Data</span>
              </button>
            ) : (
              <div className="p-4 rounded-2xl bg-rose-50 border border-rose-200 space-y-3 max-w-lg">
                <div className="flex items-center gap-2 text-rose-800 text-xs font-bold">
                  <AlertTriangle className="w-4 h-4 text-rose-600 shrink-0" />
                  <span>Are you sure you want to reset all local data?</span>
                </div>
                <p className="text-[11px] text-rose-700 leading-relaxed">
                  This will remove your custom configurations and restore all settings to their default values.
                </p>
                <div className="flex gap-2.5 pt-1">
                  <button
                    type="button"
                    onClick={handleResetData}
                    className="px-4 py-2 rounded-full bg-rose-600 hover:bg-rose-700 text-white text-xs font-bold cursor-pointer transition-colors"
                  >
                    Confirm Reset
                  </button>
                  <button
                    type="button"
                    onClick={() => setShowResetConfirm(false)}
                    className="px-4 py-2 rounded-full bg-white border border-rose-200 text-rose-800 text-xs font-semibold cursor-pointer hover:bg-rose-50"
                  >
                    Cancel
                  </button>
                </div>
              </div>
            )}
          </div>
        </div>
      </div>
    </div>
  )
}
