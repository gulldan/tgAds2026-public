interface ProgressBarProps {
  progress: number
  showLabel?: boolean
  size?: "sm" | "md" | "lg"
}

const sizeClasses = {
  sm: "h-1",
  md: "h-2",
  lg: "h-3",
}

/**
 * Animated progress bar component with accessibility support
 */
export function ProgressBar({ progress, showLabel = false, size = "md" }: ProgressBarProps) {
  const clampedProgress = Math.min(100, Math.max(0, progress))

  return (
    <div className="w-full">
      <div
        className={`w-full bg-zinc-800 rounded-full overflow-hidden ${sizeClasses[size]}`}
        role="progressbar"
        aria-valuenow={clampedProgress}
        aria-valuemin={0}
        aria-valuemax={100}
        aria-label={`Progress: ${clampedProgress}%`}
      >
        <div
          className="h-full bg-blue-600 transition-all duration-300 ease-out"
          style={{ width: `${clampedProgress}%` }}
        />
      </div>
      {showLabel && (
        <p className="text-xs text-zinc-400 mt-2 text-right font-medium">
          {Math.round(clampedProgress)}%
        </p>
      )}
    </div>
  )
}
