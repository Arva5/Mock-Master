export function ProgressBar({
  progress = 0,
  max = 100,
  size = 'md',
  color = 'indigo',
  showLabel = false,
  className = '',
}) {
  const clamped = Math.min(Math.max((progress / max) * 100, 0), 100)

  const sizeStyles = {
    sm: 'h-1.5',
    md: 'h-2.5',
    lg: 'h-3.5',
  }

  const colorStyles = {
    indigo: 'bg-indigo-600',
    blue: 'bg-blue-600',
    emerald: 'bg-emerald-500',
    amber: 'bg-amber-500',
    violet: 'bg-violet-600',
  }

  return (
    <div className={`w-full ${className}`}>
      {showLabel && (
        <div className="flex justify-between items-center text-xs mb-1.5">
          <span className="text-slate-500 font-medium">Progress</span>
          <span className="text-slate-900 font-semibold">{Math.round(clamped)}%</span>
        </div>
      )}
      <div className={`w-full bg-slate-100 rounded-full overflow-hidden ${sizeStyles[size] || sizeStyles.md}`}>
        <div
          className={`${sizeStyles[size] || sizeStyles.md} rounded-full transition-all duration-500 ${
            colorStyles[color] || colorStyles.indigo
          }`}
          style={{ width: `${clamped}%` }}
        />
      </div>
    </div>
  )
}
