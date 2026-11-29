import { NavLink } from 'react-router-dom'
import {
  LayoutDashboard,
  BookOpen,
  FileQuestion,
  LineChart,
  Bookmark,
  Settings,
  GraduationCap,
  Sparkles,
  ChevronRight,
} from 'lucide-react'

const navItems = [
  { name: 'Dashboard', path: '/', icon: LayoutDashboard },
  { name: 'Subjects', path: '/subjects', icon: BookOpen, badge: '10' },
  { name: 'Mock Tests', path: '/mock-tests', icon: FileQuestion, badge: '48' },
  { name: 'Performance', path: '/performance', icon: LineChart },
  { name: 'Bookmarks', path: '/bookmarks', icon: Bookmark },
  { name: 'Settings', path: '/settings', icon: Settings },
]

export function Sidebar({ collapsed, setCollapsed, mobileOpen, setMobileOpen }) {
  return (
    <>
      {/* Mobile Backdrop */}
      {mobileOpen && (
        <div
          className="fixed inset-0 bg-slate-900/50 z-40 lg:hidden backdrop-blur-xs transition-opacity"
          onClick={() => setMobileOpen(false)}
        />
      )}

      {/* Sidebar container */}
      <aside
        className={`fixed top-0 bottom-0 left-0 z-50 flex flex-col bg-slate-900 text-slate-300 border-r border-slate-800 transition-all duration-300 ease-in-out ${
          collapsed ? 'w-20' : 'w-64'
        } ${
          mobileOpen ? 'translate-x-0' : '-translate-x-full lg:translate-x-0'
        }`}
      >
        {/* Brand Header */}
        <div className="h-16 flex items-center px-5 border-b border-slate-800 justify-between shrink-0">
          <div className="flex items-center gap-3 overflow-hidden">
            <div className="w-10 h-10 rounded-xl bg-indigo-600 flex items-center justify-center text-white shrink-0 shadow-md shadow-indigo-600/30">
              <GraduationCap className="w-5 h-5" />
            </div>
            {!collapsed && (
              <div className="flex flex-col">
                <span className="font-bold text-white text-base tracking-tight leading-none">
                  GateMaster
                </span>
                <span className="text-[10px] text-indigo-400 font-semibold tracking-wider uppercase mt-1">
                  Mock Test Platform
                </span>
              </div>
            )}
          </div>
        </div>

        {/* Current Exam Banner in Sidebar */}
        {!collapsed && (
          <div className="mx-4 mt-4 p-3 rounded-xl bg-slate-800/60 border border-slate-700/60">
            <div className="flex items-center justify-between text-xs font-medium text-slate-400">
              <span>Active Target</span>
              <span className="flex items-center gap-1 text-emerald-400 text-[10px] bg-emerald-500/10 px-1.5 py-0.5 rounded">
                <span className="w-1.5 h-1.5 rounded-full bg-emerald-400 animate-pulse" />
                Live Prep
              </span>
            </div>
            <div className="mt-1 font-semibold text-white text-sm">
              GATE CSE 2027
            </div>
            <div className="mt-1 text-[11px] text-slate-400 flex items-center gap-1">
              <span>Target: AIR &lt; 100</span>
              <span>•</span>
              <span className="text-indigo-400">102 Days Left</span>
            </div>
          </div>
        )}

        {/* Navigation Items */}
        <div className="flex-1 px-3 py-4 space-y-1 overflow-y-auto">
          {!collapsed && (
            <div className="px-3 pb-2 text-[11px] font-semibold text-slate-500 uppercase tracking-wider">
              Navigation
            </div>
          )}
          {navItems.map((item) => {
            const Icon = item.icon
            return (
              <NavLink
                key={item.path}
                to={item.path}
                onClick={() => setMobileOpen(false)}
                className={({ isActive }) =>
                  `flex items-center gap-3 px-3 py-2.5 rounded-xl font-medium text-sm transition-all duration-150 group relative ${
                    isActive
                      ? 'bg-indigo-600 text-white shadow-sm shadow-indigo-600/30'
                      : 'text-slate-400 hover:text-white hover:bg-slate-800/70'
                  } ${collapsed ? 'justify-center' : ''}`
                }
                title={collapsed ? item.name : undefined}
              >
                {({ isActive }) => (
                  <>
                    <Icon
                      className={`w-5 h-5 shrink-0 transition-colors ${
                        isActive ? 'text-white' : 'text-slate-400 group-hover:text-white'
                      }`}
                    />
                    {!collapsed && (
                      <span className="truncate flex-1">{item.name}</span>
                    )}
                    {!collapsed && item.badge && (
                      <span
                        className={`text-[11px] px-2 py-0.5 rounded-full font-semibold ${
                          isActive
                            ? 'bg-white/20 text-white'
                            : 'bg-slate-800 text-slate-400 group-hover:text-slate-200'
                        }`}
                      >
                        {item.badge}
                      </span>
                    )}
                  </>
                )}
              </NavLink>
            )
          })}
        </div>

        {/* Pro / Tip Footer card */}
        {!collapsed ? (
          <div className="p-3 mx-3 mb-3 rounded-xl bg-gradient-to-b from-slate-800/70 to-slate-800/40 border border-slate-700/60">
            <div className="flex items-center gap-2 text-indigo-400 text-xs font-semibold">
              <Sparkles className="w-4 h-4" />
              <span>Full Mock Test Ready</span>
            </div>
            <p className="text-[11px] text-slate-400 mt-1 leading-relaxed">
              Official 65-question GATE CSE pattern with virtual calculator support.
            </p>
            <NavLink
              to="/mock-tests"
              className="mt-2.5 flex items-center justify-between text-xs font-semibold text-white bg-indigo-600 hover:bg-indigo-500 py-1.5 px-2.5 rounded-lg transition-colors"
            >
              <span>Take Test</span>
              <ChevronRight className="w-3.5 h-3.5" />
            </NavLink>
          </div>
        ) : (
          <div className="p-3 mb-3 flex justify-center">
            <div className="w-8 h-8 rounded-lg bg-slate-800 text-indigo-400 flex items-center justify-center">
              <Sparkles className="w-4 h-4" />
            </div>
          </div>
        )}
      </aside>
    </>
  )
}
