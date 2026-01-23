import { ChevronDown, ChevronUp, type LucideIcon } from "lucide-react"
import type { SectionId } from "./types"

export interface SectionHeaderProps {
  id: SectionId
  title: string
  icon: LucideIcon
  isExpanded: boolean
  onToggle: (id: SectionId) => void
}

/**
 * Collapsible section header for editor panels
 * Accessible accordion pattern with keyboard support
 */
export function SectionHeader({ id, title, icon: Icon, isExpanded, onToggle }: SectionHeaderProps) {
  const contentId = `${id}-content`

  return (
    <button
      type="button"
      onClick={() => onToggle(id)}
      onKeyDown={(e) => {
        if (e.key === "Enter" || e.key === " ") {
          e.preventDefault()
          onToggle(id)
        }
      }}
      aria-expanded={isExpanded}
      aria-controls={contentId}
      className={`w-full flex items-center justify-between p-4 bg-zinc-900 border-b border-white/5 transition-colors motion-reduce:transition-none focus:outline-none focus-visible:ring-2 focus-visible:ring-blue-500 focus-visible:ring-inset ${isExpanded ? "text-blue-500" : "text-white hover:bg-zinc-800"}`}
    >
      <div className="flex items-center gap-3">
        <Icon className="h-4 w-4" aria-hidden="true" />
        <span className="text-xs font-bold uppercase tracking-widest">{title}</span>
      </div>
      {isExpanded ? (
        <ChevronUp className="h-4 w-4" aria-hidden="true" />
      ) : (
        <ChevronDown className="h-4 w-4" aria-hidden="true" />
      )}
    </button>
  )
}
