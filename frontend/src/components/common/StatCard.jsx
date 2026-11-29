import {
  Layers,
  CheckCircle2,
  Trophy,
  Target,
  TrendingUp,
  TrendingDown,
} from 'lucide-react'

const iconMap = {
  Layers,
  CheckCircle2,
  Trophy,
  Target,
}

export function StatCard({
  label,
  value,
  change,
  trend = 'up',
  description,
  icon,
  color = 'indigo',
}) {
  const IconComponent = iconMap[icon] || Layers

  const colorStyles = {
    indigo: {
      bg: 'bg-indigo-50',
      text: 'text-indigo-600',
      border: 'border-indigo-100',
    },
    blue: {
      bg: 'bg-blue-50',
      text: 'text-blue-600',
      border: 'border-blue-100',
    },
    emerald: {
      bg: 'bg-emerald-50',
      text: 'text-emerald-600',
      border: 'border-emerald-100',
    },
    violet: {
      bg: 'bg-violet-50',
      text: 'text-violet-600',
      border: 'border-violet-100',
    },
  }

  const selectedColor = colorStyles[color] || colorStyles.indigo

  return (
    <div className="bg-white rounded-xl border border-slate-200/80 p-5 shadow-xs hover:shadow-md transition-all duration-200">
      <div className="flex items-center justify-between">
        <span className="text-xs font-semibold tracking-wide text-slate-500 uppercase">
          {label}
        </span>
        <div
          className={`w-10 h-10 rounded-xl ${selectedColor.bg} ${selectedColor.text} flex items-center justify-center shrink-0 border ${selectedColor.border}`}
        >
          <IconComponent className="w-5 h-5" />
        </div>
      </div>

      <div className="mt-3">
        <h4 className="text-2xl font-bold text-slate-900 tracking-tight">{value}</h4>
      </div>

      <div className="mt-3 flex items-center justify-between pt-3 border-t border-slate-100">
        <div className="flex items-center gap-1.5 text-xs font-medium text-emerald-600">
          {trend === 'up' ? (
            <TrendingUp className="w-3.5 h-3.5" />
          ) : (
            <TrendingDown className="w-3.5 h-3.5 text-rose-500" />
          )}
          <span>{change}</span>
        </div>
        <span className="text-[11px] text-slate-400">{description}</span>
      </div>
    </div>
  )
}
