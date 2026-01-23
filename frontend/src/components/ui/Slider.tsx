import type React from "react"
export interface SliderProps extends Omit<React.InputHTMLAttributes<HTMLInputElement>, "type"> {
  label?: string
  value: number
  min: number
  max: number
  step?: number
  showValue?: boolean
  valueFormatter?: (value: number) => string
}
/**
 * Reusable slider component with label and value display
 */
export function Slider({
  label,
  value,
  min,
  max,
  step = 1,
  showValue = true,
  valueFormatter = (v) => v.toString(),
  className = "",
  ...props
}: SliderProps) {
  return (
    <div className="space-y-2">
      {label && (
        <div className="flex justify-between items-center">
          <label className="text-[11px] font-bold uppercase tracking-widest text-zinc-400">
            {label}
            {showValue && `: ${valueFormatter(value)}`}
          </label>
        </div>
      )}
      <input
        type="range"
        min={min}
        max={max}
        step={step}
        value={value}
        className={`w-full accent-blue-600 focus-visible:ring-2 focus-visible:ring-blue-500 focus-visible:ring-offset-2 focus-visible:ring-offset-black motion-reduce:transition-none ${className}`}
        {...props}
      />
    </div>
  )
}
