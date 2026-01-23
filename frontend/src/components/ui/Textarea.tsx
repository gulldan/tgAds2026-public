import type React from "react"
export interface TextareaProps extends React.TextareaHTMLAttributes<HTMLTextAreaElement> {
  label?: string
  error?: string
  fullWidth?: boolean
  showCharCount?: boolean
}
/**
 * Reusable textarea component with label, error, and character count support
 */
export function Textarea({
  label,
  error,
  fullWidth = false,
  showCharCount = false,
  maxLength,
  value,
  className = "",
  id,
  ...props
}: TextareaProps) {
  const textareaId = id || label?.toLowerCase().replace(/\s+/g, "-")
  const currentLength = typeof value === "string" ? value.length : 0
  return (
    <div className={fullWidth ? "w-full" : ""}>
      <div className="flex justify-between items-baseline mb-2">
        {label && (
          <label
            htmlFor={textareaId}
            className="text-[11px] font-bold uppercase tracking-widest text-zinc-400"
          >
            {label}
          </label>
        )}
        {showCharCount && maxLength && (
          <span className="text-xs font-mono text-zinc-400">
            {currentLength} / {maxLength}
          </span>
        )}
      </div>
      <textarea
        id={textareaId}
        maxLength={maxLength}
        value={value}
        className={`bg-black border border-zinc-800 p-3 text-white focus:border-blue-600 focus:outline-none focus-visible:ring-2 focus-visible:ring-blue-500 focus-visible:ring-offset-2 focus-visible:ring-offset-black rounded-sm resize-none transition-colors motion-reduce:transition-none ${fullWidth ? "w-full" : ""} ${error ? "border-red-500" : ""} ${className}`}
        aria-invalid={error ? "true" : undefined}
        aria-describedby={error ? `${textareaId}-error` : undefined}
        {...props}
      />
      {error && (
        <p id={`${textareaId}-error`} className="mt-1 text-xs text-red-400" role="alert">
          {error}
        </p>
      )}
    </div>
  )
}
