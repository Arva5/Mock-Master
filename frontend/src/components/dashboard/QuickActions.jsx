import { Link } from 'react-router-dom'
import {
  PlayCircle,
  BookOpenCheck,
  Crosshair,
  Sliders,
  ArrowUpRight,
} from 'lucide-react'
import { quickActions } from '../../data/mockData'
import { Badge } from '../common/Badge'

const iconMap = {
  PlayCircle,
  BookOpenCheck,
  Crosshair,
  Sliders,
}

export function QuickActions() {
  return (
    <div className="space-y-4">
      <div className="flex items-center justify-between">
        <div>
          <h2 className="text-lg font-bold text-slate-900 tracking-tight">Quick Actions</h2>
          <p className="text-xs text-slate-500">Jump directly into specialized mock test formats</p>
        </div>
      </div>

      <div className="grid grid-cols-1 sm:grid-cols-2 lg:grid-cols-4 gap-4">
        {quickActions.map((action) => {
          const Icon = iconMap[action.icon] || PlayCircle

          return (
            <Link
              key={action.id}
              to={action.href}
              className="group bg-white rounded-xl border border-slate-200/80 p-5 shadow-xs hover:shadow-md hover:border-indigo-200 transition-all duration-200 flex flex-col justify-between"
            >
              <div>
                <div className="flex items-center justify-between">
                  <div className="w-10 h-10 rounded-xl bg-indigo-50 text-indigo-600 flex items-center justify-center group-hover:bg-indigo-600 group-hover:text-white transition-colors">
                    <Icon className="w-5 h-5" />
                  </div>
                  <Badge variant={action.badgeVariant} size="sm">
                    {action.badge}
                  </Badge>
                </div>

                <div className="mt-4">
                  <h3 className="font-bold text-slate-900 group-hover:text-indigo-600 transition-colors text-base flex items-center gap-1.5">
                    {action.title}
                    <ArrowUpRight className="w-4 h-4 opacity-0 group-hover:opacity-100 transition-opacity text-indigo-600" />
                  </h3>
                  <p className="text-xs text-slate-500 mt-1 line-clamp-2 leading-relaxed">
                    {action.description}
                  </p>
                </div>
              </div>

              <div className="mt-4 pt-3 border-t border-slate-100 text-xs font-semibold text-indigo-600 flex items-center gap-1">
                <span>Start Practice</span>
                <span>→</span>
              </div>
            </Link>
          )
        })}
      </div>
    </div>
  )
}
