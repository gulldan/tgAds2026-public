import { ChevronDown } from "lucide-react"
import type React from "react"
export interface SelectProps extends React.SelectHTMLAttributes<HTMLSelectElement> {
  label?: string
  options: readonly string[] | string[]
  fullWidth?: boolean
}
/**
 * Reusable select component with label support
 */
export function Select({
  label,
  options,
  fullWidth = false,
  className = "",
  id,
  ...props
}: SelectProps) {
  const selectId = id || label?.toLowerCase().replace(/\s+/g, "-")
  return (
    <div className={fullWidth ? "w-full" : ""}>
      {label && (
        <label
          htmlFor={selectId}
          className="block text-[11px] font-bold uppercase tracking-widest text-zinc-400 mb-2"
        >
          {label}
        </label>
      )}
      <div className="relative">
        <select
          id={selectId}
          className={`appearance-none bg-black border border-zinc-800 p-2 text-white text-sm focus:border-blue-600 focus:outline-none focus-visible:ring-2 focus-visible:ring-blue-500 focus-visible:ring-offset-2 focus-visible:ring-offset-black rounded-sm cursor-pointer hover:border-zinc-700 transition-colors motion-reduce:transition-none ${fullWidth ? "w-full" : ""} ${className}`}
          {...props}
        >
          {options.map((option) => (
            <option key={option} value={option}>
              {option}
            </option>
          ))}
        </select>
        <ChevronDown
          className="pointer-events-none absolute right-4 top-1/2 -translate-y-1/2 h-4 w-4 text-zinc-400"
          aria-hidden="true"
        />
      </div>
    </div>
  )
}
