import { useState } from 'react'
import { NavLink, Link } from 'react-router-dom'
import {
  Menu,
  X,
  ChevronDown,
  RefreshCw,
  Check,
} from 'lucide-react'
import { userProfile } from '../../data/mockData'
import { useExam } from '../../context/ExamContext'

const navLinks = [
  { name: 'Dashboard', path: '/' },
  { name: 'Subjects', path: '/subjects' },
  { name: 'Practice', path: '/practice' },
  { name: 'Mock Tests', path: '/mock-tests' },
  { name: 'Performance', path: '/performance' },
  { name: 'Bookmarks', path: '/bookmarks' },
  { name: 'Settings', path: '/settings' },
]

export function TopNavbar({ backendHealth }) {
  const [mobileMenuOpen, setMobileMenuOpen] = useState(false)
  const [examDropdownOpen, setExamDropdownOpen] = useState(false)
  const [healthModalOpen, setHealthModalOpen] = useState(false)

  const { currentExam, availableExams, switchExam } = useExam()
  const { status, data, checkHealth, apiBaseUrl } = backendHealth || {}

  return (
    <header className="sticky top-0 z-40 bg-[#F9F9F8]/90 backdrop-blur-md border-b border-[#E7E7E3] transition-colors">
      <div className="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8">
        <div className="h-20 flex items-center justify-between gap-6">
          {/* Left: Generic Branding & Dynamic Exam Selector */}
          <div className="flex items-center gap-5 sm:gap-6">
            <Link to="/" className="flex items-center gap-2 group">
              <div className="w-8 h-8 rounded-full bg-[#141413] text-white flex items-center justify-center font-bold text-sm tracking-tighter group-hover:bg-[#FF4F17] transition-colors">
                M
              </div>
              <span className="font-['Space_Grotesk'] text-xl font-bold tracking-tight text-[#141413]">
                MockMaster<span className="text-[#FF4F17]">.</span>
              </span>
            </Link>

            {/* Dynamic Exam Selector Pill */}
            <div className="relative">
              <button
                type="button"
                onClick={() => setExamDropdownOpen(!examDropdownOpen)}
                className="hidden sm:inline-flex items-center gap-2 px-3 py-1 rounded-full text-xs font-semibold bg-[#F0EFEB] hover:bg-[#EAEAE4] text-[#141413] border border-[#E2E2DC] transition-colors cursor-pointer"
              >
                <span className="w-1.5 h-1.5 rounded-full bg-[#FF4F17]" />
                <span>{currentExam.code}</span>
                <ChevronDown className="w-3 h-3 text-[#787872]" />
              </button>

              {examDropdownOpen && (
                <div className="absolute left-0 top-full mt-2 w-64 bg-white border border-[#E5E5DE] rounded-2xl shadow-xl p-2 z-50 text-xs">
                  <div className="px-3 py-1.5 text-[10px] font-mono font-semibold uppercase tracking-wider text-[#8C8C85]">
                    Select Examination
                  </div>
                  {availableExams.map((exam) => (
                    <button
                      key={exam.id}
                      onClick={() => {
                        switchExam(exam.id)
                        setExamDropdownOpen(false)
                      }}
                      className="w-full flex items-center justify-between px-3 py-2 rounded-xl text-left hover:bg-[#FAF9F6] cursor-pointer"
                    >
                      <div>
                        <div className="font-bold text-[#141413]">{exam.code}</div>
                        <div className="text-[11px] text-[#787872]">{exam.name}</div>
                      </div>
                      {(currentExam.id === exam.id || currentExam.code === exam.code) && (
                        <Check className="w-4 h-4 text-[#FF4F17]" />
                      )}
                    </button>
                  ))}
                </div>
              )}
            </div>
          </div>

          {/* Center: Minimal Navigation Links */}
          <nav className="hidden md:flex items-center gap-1 lg:gap-2">
            {navLinks.map((link) => (
              <NavLink
                key={link.path}
                to={link.path}
                className={({ isActive }) =>
                  `px-3 py-1.5 rounded-full text-xs font-medium tracking-tight transition-all ${
                    isActive
                      ? 'bg-[#141413] text-white'
                      : 'text-[#63635E] hover:text-[#141413] hover:bg-[#EFEFEA]'
                  }`
                }
              >
                {link.name}
              </NavLink>
            ))}
          </nav>

          {/* Right: Backend health indicator & Candidate Profile */}
          <div className="flex items-center gap-3">
            {/* Backend Health Check Pill */}
            <div className="relative">
              <button
                type="button"
                onClick={() => setHealthModalOpen(!healthModalOpen)}
                className="flex items-center gap-1.5 px-2.5 py-1 rounded-full text-[11px] font-medium border border-[#E5E5DE] bg-white hover:bg-[#F2F2EE] text-[#474742] transition-colors cursor-pointer"
                title="API Connectivity"
              >
                <span
                  className={`w-1.5 h-1.5 rounded-full ${
                    status === 'connected'
                      ? 'bg-emerald-500'
                      : status === 'checking'
                      ? 'bg-amber-400 animate-pulse'
                      : 'bg-rose-500'
                  }`}
                />
                <span className="hidden sm:inline">
                  {status === 'connected' ? 'API Active' : 'API Offline'}
                </span>
              </button>

              {healthModalOpen && (
                <div className="absolute right-0 top-full mt-2 w-72 bg-white border border-[#E5E5DE] rounded-2xl shadow-xl p-4 z-50 text-xs">
                  <div className="flex items-center justify-between pb-2 border-b border-[#ECECE6]">
                    <span className="font-semibold text-[#141413]">Backend Health Status</span>
                    <button
                      onClick={checkHealth}
                      className="p-1 text-[#8C8C85] hover:text-[#FF4F17] rounded cursor-pointer"
                    >
                      <RefreshCw className="w-3.5 h-3.5" />
                    </button>
                  </div>
                  <div className="mt-2.5 space-y-1.5 text-[#5C5C56]">
                    <div className="flex justify-between">
                      <span className="text-[#8C8C85]">Endpoint:</span>
                      <span className="font-mono text-[10px] text-[#141413]">{apiBaseUrl}/api/health/</span>
                    </div>
                    <div className="flex justify-between">
                      <span className="text-[#8C8C85]">Status:</span>
                      <span
                        className={`font-semibold capitalize ${
                          status === 'connected' ? 'text-emerald-600' : 'text-rose-600'
                        }`}
                      >
                        {data?.status || status}
                      </span>
                    </div>
                    <div className="flex justify-between">
                      <span className="text-[#8C8C85]">Database:</span>
                      <span className="font-mono text-[#141413]">{data?.database || 'SQLite'}</span>
                    </div>
                  </div>
                </div>
              )}
            </div>

            {/* Profile Avatar */}
            <div className="flex items-center gap-2 pl-1 sm:pl-2 border-l border-[#E2E2DC]">
              <div className="w-8 h-8 rounded-full bg-[#E5E4DE] text-[#141413] font-bold text-xs flex items-center justify-center border border-[#D5D5CE]">
                AS
              </div>
              <span className="hidden xl:inline text-xs font-semibold text-[#141413]">
                {userProfile.name}
              </span>
            </div>

            {/* Mobile Menu Trigger */}
            <button
              type="button"
              onClick={() => setMobileMenuOpen(!mobileMenuOpen)}
              className="md:hidden p-2 rounded-lg text-[#141413] hover:bg-[#EAEAE5] transition-colors"
              aria-label="Toggle navigation menu"
            >
              {mobileMenuOpen ? <X className="w-5 h-5" /> : <Menu className="w-5 h-5" />}
            </button>
          </div>
        </div>

        {/* Mobile Dropdown Nav */}
        {mobileMenuOpen && (
          <div className="md:hidden py-4 border-t border-[#E7E7E3] space-y-1 bg-[#F9F9F8]">
            {/* Mobile Exam Selector */}
            <div className="px-4 py-2.5 mb-2 bg-[#F0EFEB] rounded-xl">
              <div className="text-[10px] font-mono font-bold uppercase tracking-wider text-[#8C8C85] mb-1.5">
                Switch Examination
              </div>
              <div className="grid grid-cols-2 gap-2">
                {availableExams.map((exam) => (
                  <button
                    key={exam.id}
                    type="button"
                    onClick={() => {
                      switchExam(exam.id)
                      setMobileMenuOpen(false)
                    }}
                    className={`px-3 py-1.5 rounded-lg text-xs font-bold transition-all text-center ${
                      (currentExam.id === exam.id || currentExam.code === exam.code)
                        ? 'bg-[#141413] text-white shadow-xs'
                        : 'bg-white text-[#141413] border border-[#E2E2DC]'
                    }`}
                  >
                    {exam.code}
                  </button>
                ))}
              </div>
            </div>

            {navLinks.map((link) => (
              <NavLink
                key={link.path}
                to={link.path}
                onClick={() => setMobileMenuOpen(false)}
                className={({ isActive }) =>
                  `block px-4 py-2 rounded-xl text-sm font-semibold transition-all ${
                    isActive
                      ? 'bg-[#141413] text-white'
                      : 'text-[#5C5C56] hover:bg-[#EFEFEA] hover:text-[#141413]'
                  }`
                }
              >
                {link.name}
              </NavLink>
            ))}
          </div>
        )}
      </div>
    </header>
  )
}
