import { WelcomeSection } from '../components/dashboard/WelcomeSection'
import { EditorialStats } from '../components/dashboard/EditorialStats'
import { StartPracticing } from '../components/dashboard/StartPracticing'
import { ExamOverview } from '../components/dashboard/ExamOverview'
import { RecentActivity } from '../components/dashboard/RecentActivity'

export function DashboardPage() {
  return (
    <div className="space-y-10 sm:space-y-14">
      {/* 1. Welcome Section */}
      <WelcomeSection />

      {/* 2. Statistics */}
      <EditorialStats />

      {/* 3. Start Practicing (Full-Length & Custom Mock Tests) */}
      <StartPracticing />

      {/* 4. Exam Overview (GATE CSE Details & Progress) */}
      <ExamOverview />

      {/* 5. Recent Activity (Scores, Dates, View Results Action) */}
      <RecentActivity />
    </div>
  )
}
