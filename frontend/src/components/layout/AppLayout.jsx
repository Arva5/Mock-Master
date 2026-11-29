import { Outlet } from 'react-router-dom'
import { TopNavbar } from './TopNavbar'
import { useBackendHealth } from '../../hooks/useBackendHealth'

export function AppLayout() {
  const backendHealth = useBackendHealth()

  return (
    <div className="min-h-screen bg-[#F9F9F8] text-[#141413] flex flex-col font-['Plus_Jakarta_Sans'] antialiased">
      {/* Editorial Top Navbar */}
      <TopNavbar backendHealth={backendHealth} />

      {/* Main Content Area */}
      <main className="flex-1 max-w-7xl w-full mx-auto px-4 sm:px-6 lg:px-8 py-8 sm:py-12">
        <Outlet context={{ backendHealth }} />
      </main>

      {/* Minimalist Editorial Footer */}
      <footer className="border-t border-[#E7E7E3] py-8 text-center text-xs text-[#8C8C85] bg-[#F9F9F8]">
        <div className="max-w-7xl mx-auto px-4 flex flex-col sm:flex-row items-center justify-between gap-4">
          <div className="font-['Space_Grotesk'] text-[#141413] font-bold text-sm">
            MockMaster<span className="text-[#FF4F17]">.</span>
          </div>
          <div>
            Competitive Examination Mock Simulation Platform • Multi-Exam Modular Architecture
          </div>
          <div className="text-[11px] font-mono text-[#A1A19A]">
            v2.1 • All Rights Reserved
          </div>
        </div>
      </footer>
    </div>
  )
}
