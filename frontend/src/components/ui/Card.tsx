import type React from "react"
export interface CardProps {
  children: React.ReactNode
  className?: string
  padding?: "none" | "sm" | "md" | "lg"
}
/**
 * Reusable card container component
 */
export function Card({ children, className = "", padding = "md" }: CardProps) {
  const paddingStyles = {
    none: "",
    sm: "p-4",
    md: "p-6",
    lg: "p-8",
  }
  return (
    <div
      className={`bg-zinc-900 border border-white/5 rounded-sm ${paddingStyles[padding]} ${className}`}
    >
      {children}
    </div>
  )
}
